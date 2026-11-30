"""Task 18C2: execute the ORIGINAL SJTU five-view optimizer's initial fit step.

This research-only probe consumes edge masks independently inferred from the
public SJTU photos. It loads statistical teeth priors and attempts the actual
EMOpt5Views initialization + initial expectation step. NO saved demo H5
is read, and no fake reconstructed result is produced on failure.

This is an optimizer feasibility check, not a complete patient reconstruction.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from source_contract import FDI_ORDER, POINTS_PER_TOOTH, UPSTREAM_COMMIT, UPSTREAM_PHOTO_SLOTS


def load_research_shape_priors(upstream: Path):
    """Load EXACT original mean/eigen pose priors with validated FDI ordering."""
    import numpy as np

    shape_root = upstream / "ssm" / "eigValVec"
    means = []
    std_eig = []
    principal = []
    for fdi in FDI_ORDER:
        meanfile = shape_root / f"meanAlignedPG_{fdi}.npy"
        eigfile = shape_root / f"eigVal_{fdi}.npy"
        vecfile = shape_root / f"eigVec_{fdi}.npy"
        for target in (meanfile, eigfile, vecfile):
            if not target.is_file():
                raise FileNotFoundError(f"Missing published research shape prior: {target.name}")
        means.append(np.load(meanfile))
        std_eig.append(np.sqrt(np.load(eigfile)))
        principal.append(np.load(vecfile))
    means = np.asarray(means, dtype=np.float32)
    std_eig = np.asarray(std_eig, dtype=np.float32)[:, np.newaxis, :10]
    principal = np.asarray(principal, dtype=np.float32)[..., :10]
    pose = np.load(upstream / "ssm" / "cpdGpParams" / "PoseCovMats.npy")
    scale = np.load(upstream / "ssm" / "cpdGpParams" / "ScaleCovMat.npy")
    if means.shape != (28, POINTS_PER_TOOTH, 3):
        raise ValueError(f"Invalid 28-tooth means shape {means.shape}")
    if std_eig.shape != (28, 1, 10) or principal.shape != (28, POINTS_PER_TOOTH * 3, 10):
        raise ValueError(f"Invalid SSM eigen-parameter dimensions: {std_eig.shape}, {principal.shape}")
    if pose.shape != (28, 6, 6) or scale.shape != (28, 28):
        raise ValueError(f"Invalid pose/scale prior dimensions: {pose.shape}, {scale.shape}")
    if not all(np.isfinite(x).all() for x in (means, std_eig, principal, pose, scale)):
        raise ValueError("Shape model contains invalid coordinates or parameters")
    return means, std_eig, principal, pose, scale


def read_inferred_masks(directory: Path, case: int):
    import numpy as np
    from PIL import Image

    masks = []
    pixel_counts = []
    for expected_index, (_slot, index) in enumerate(UPSTREAM_PHOTO_SLOTS):
        if index != expected_index:
            raise AssertionError("Upstream research view indices are no longer ordered")
        target = directory / f"edge-{case}-{index}.png"
        if not target.is_file():
            raise FileNotFoundError(f"Missing learned public-photo mask {target.name}")
        with Image.open(target) as image:
            if image.mode != "L":
                raise ValueError(f"Expected actual uint8 single-channel predicted mask: {target.name}")
            mask = np.asarray(image, dtype=np.uint8).copy()
        pixels = int(np.count_nonzero(mask))
        if mask.ndim != 2 or mask.shape[1] != 800 or pixels < 100:
            raise ValueError(f"Invalid inferred edge mask: {target.name}")
        masks.append(mask)
        pixel_counts.append(pixels)
    return masks, pixel_counts


def main():
    ap = argparse.ArgumentParser(description="Probe real optimizer initialization on five inferred public-photo masks")
    ap.add_argument("--upstream", required=True, type=Path)
    ap.add_argument("--masks", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--case", type=int, choices=(0, 1), default=0)
    ap.add_argument("--stage0-maxiter", type=int, default=0, help="Bounded stage-0 camera M-step; 0 retains the original E-step-only preflight")
    args = ap.parse_args()
    if args.stage0_maxiter not in (0, 2, 3, 4, 5):
        ap.error("--stage0-maxiter must be 0 (original preflight), or 2-5")

    upstream = args.upstream.resolve()
    if not (upstream / "emopt5views.py").is_file():
        ap.error("Pinned public source checkout with emopt5views.py is required")
    # The original project's const.py uses source-relative paths on import.
    os.chdir(upstream)
    sys.path.insert(0, str(upstream))

    import numpy as np
    import scipy
    import open3d as o3d
    from const import PHOTO_TYPES, TOOTH_EXIST_MASK, VISIBLE_MASKS
    from emopt5views import EMOpt5Views

    t0 = time.perf_counter()
    masks, counts = read_inferred_masks(args.masks.resolve(), args.case)
    means, std_eig, principal, pose, scale = load_research_shape_priors(upstream)
    np.random.seed(0)
    normals = EMOpt5Views.computePointNormals(means)
    if normals.shape != means.shape or not np.isfinite(normals).all():
        raise ValueError("SSM tooth normals invalid")

    case_mask = TOOTH_EXIST_MASK[str(args.case)]
    if len(case_mask) != 28 or not bool(np.all(case_mask)):
        raise ValueError("The published case must have the default 28-tooth presence mask")
    # Original class, original five-camera geometry and original edge observations.
    em = EMOpt5Views(
        masks, PHOTO_TYPES, VISIBLE_MASKS, case_mask,
        means, normals, std_eig, principal, pose, scale,
        1.1463183505325343, 0.13909168140778128,
    )
    if len(em.P_true) != 5 or any(len(x) < 100 for x in em.P_true):
        raise ValueError("Original optimizer did not import all five learned edges")
    em.expectation_step_5Views(-1, verbose=False)
    losses = [float(x) for x in em.loss_expectation_step]
    total = float(em.get_e_loss())
    if len(losses) != 5 or not np.isfinite(losses).all() or not np.isfinite(total) or total <= 0:
        raise ValueError(f"Initial five-view optimizer loss was not finite: {losses}")

    stage0 = None
    if args.stage0_maxiter:
        # The original research sequence begins with stage 0: camera/arch-pose fitting.
        # This intentionally CANNOT be described as a newly fitted tooth shape/mesh.
        before = {key: value.copy() for key, value in em.get_current_e_step_result().items()}
        teeth_before = em.X_trans.copy()
        em.maximization_step_5Views(stage=0, step=-1, maxiter=args.stage0_maxiter, verbose=False)
        m_loss = float(em.loss_maximization_step)
        em.expectation_step_5Views(stage=0, verbose=False)
        post_e_loss = float(em.get_e_loss())
        changes = {
            key: float(np.max(np.abs(value - before[key])))
            for key, value in em.get_current_e_step_result().items()
        }
        camera_keys = ("np_ex_rxyz", "np_ex_txyz", "np_focLth", "np_dpix", "np_u0", "np_v0", "np_rela_rxyz", "np_rela_txyz")
        camera_change = max(changes[key] for key in camera_keys)
        tooth_change = float(np.max(np.abs(em.X_trans - teeth_before)))
        if not np.isfinite([m_loss, post_e_loss, *changes.values(), tooth_change]).all() or post_e_loss <= 0:
            raise ValueError("Stage-0 M-step returned nonfinite optimization results")
        if camera_change <= 1e-8:
            raise ValueError("Stage-0 M-step did not update any camera/relative-arch parameter")
        if tooth_change > 1e-7:
            raise ValueError("Stage-0 camera-only probe unexpectedly changed tooth geometry")
        stage0 = {
            "maxiter": args.stage0_maxiter,
            "maximization_loss": m_loss,
            "expectation_loss_after": post_e_loss,
            "expectation_loss_delta": post_e_loss - total,
            "parameter_max_abs_changes": changes,
            "camera_or_relative_arch_parameters_updated": True,
            "tooth_geometry_changed": False,
            "tooth_optimization": "not_run",
            "shape_optimization": "not_run",
        }

    report = {
        "stage": "18C2_original_optimizer_initial_expectation_only",
        "source_commit": UPSTREAM_COMMIT,
        "source_images": "public_original_case_images",
        "edge_input": "actual_pretrained_network_predictions_from_18C1",
        "case": str(args.case),
        "input_edge_pixels": counts,
        "modeled_teeth": em.numTooth,
        "shape_model": [int(v) for v in means.shape],
        "initial_loss_by_view": losses,
        "initial_total_loss": total,
        "elapsed_seconds": round(time.perf_counter() - t0, 3),
        "full_parametric_optimization": "not_run",
        "3d_output": "not_generated",
        "clinical_accuracy": "not_established",
    }
    if stage0 is not None:
        report["stage"] = "18C3A_original_bounded_stage0_camera_optimization"
        report["stage0_probe"] = stage0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "initial_five_view_loss": total,
        "modeled_teeth": em.numTooth,
        "elapsed_seconds": report["elapsed_seconds"],
        "FULL_3D_RECONSTRUCTION": "NOT_YET_RUN",
        "stage0_camera_optimization": "PASSED" if stage0 is not None else "NOT_RUN",
    }))


if __name__ == "__main__":
    main()
