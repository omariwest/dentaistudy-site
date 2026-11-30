"""Independent, research-only verification of both upstream saved 3D demo outputs.

Does not run five-photo inference or process patient photographs. This verifies
the mesh conversion, 28 separate FDI nodes, bounds, geometry, and produces a
3D-geometry-only montage for human review. No screenshots of patient photos.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from source_contract import FDI_ORDER, LOWER_FDI, tooth_structure_id


def inspect_case(h5_path: Path, glb_path: Path, manifest_path: Path, report_path: Path, preview_path: Path, research_stage: str = "18B"):
    import numpy as np
    import trimesh

    from export_emopt import load_saved_reconstruction

    upper, lower = load_saved_reconstruction(h5_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected_nodes = {tooth_structure_id(fdi) for fdi in FDI_ORDER}
    assert manifest["format"] == "glb"
    assert manifest["clinical_approval"] is False
    assert manifest["units"] == "unverified"
    if research_stage not in ("18B", "18C3C"):
        raise ValueError("Unexpected research stage")
    expected_source = "new_five_photo_fit" if research_stage == "18C3C" else "upstream_saved_demo"
    assert manifest.get("h5_source_kind") == expected_source
    assert manifest.get("lower_relative_pose_applied") == (research_stage == "18C3C")
    assert {tooth["node"] for tooth in manifest["teeth"]} == expected_nodes

    scene = trimesh.load(str(glb_path), force="scene", process=False)
    nodes = list(scene.graph.nodes_geometry)
    if len(nodes) != 28 or set(nodes) != expected_nodes:
        raise ValueError(f"GLB must have 28 independently named FDI nodes, got {len(nodes)}")
    if len(scene.geometry) != 28:
        raise ValueError(f"Expected 28 separate geometries, got {len(scene.geometry)}")
    if research_stage == "18C3C":
        import h5py
        with h5py.File(h5_path, "r") as fitted:
            rotation_row = np.asarray(fitted["EMOPT"]["RELA_R"])
            translation = np.asarray(fitted["EMOPT"]["RELA_T"])
        lower_pose = np.eye(4)
        lower_pose[:3, :3] = rotation_row.T
        lower_pose[:3, 3] = translation
        for fdi in FDI_ORDER:
            transform, _geometry = scene.graph[tooth_structure_id(fdi)]
            expected = lower_pose if fdi in LOWER_FDI else np.eye(4)
            if not np.allclose(transform, expected, atol=1e-5):
                raise ValueError(f"FDI {fdi}: wrong fitted lower-arch pose in GLB")


    geom_records = []
    points_for_preview = []
    min_extent = float("inf")
    max_extent = 0.0
    for fdi in FDI_ORDER:
        node = tooth_structure_id(fdi)
        transform, geometry_name = scene.graph[node]
        tooth = scene.geometry[geometry_name]
        vertices = np.asarray(tooth.vertices)
        triangles = np.asarray(tooth.faces)
        if len(vertices) < 4 or len(triangles) < 4:
            raise ValueError(f"{node}: empty mesh")
        if not np.isfinite(vertices).all() or not np.isfinite(transform).all():
            raise ValueError(f"{node}: nonfinite geometry or transform")
        world_vertices = trimesh.transform_points(vertices, transform)
        extents = np.ptp(world_vertices, axis=0)
        if np.min(extents) <= 0:
            raise ValueError(f"{node}: zero 3D extent")
        min_extent = min(min_extent, float(np.max(extents)))
        max_extent = max(max_extent, float(np.max(extents)))
        geom_records.append({
            "fdi": fdi, "node": node,
            "vertices": int(len(vertices)), "triangles": int(len(triangles)),
            "bbox_extent_native_units": [round(float(v), 5) for v in extents],
            "watertight": bool(tooth.is_watertight),
        })
        points_for_preview.append(world_vertices[::max(1, len(world_vertices) // 220)])

    if len(points_for_preview) != 28:
        raise ValueError("Some individual tooth nodes were lost")
    all_points = np.concatenate(points_for_preview)
    if not np.isfinite(all_points).all():
        raise ValueError("Nonfinite coordinates in geometry preview")
    if np.max(np.ptp(all_points, axis=0)) <= 0:
        raise ValueError("Collapsed dental arrangement")

    report = {
        "stage": research_stage,
        "source_kind": ("newly_optimized_H5_from_public_five_photos" if research_stage == "18C3C" else "upstream_saved_demo_H5_not_photo_inference"),
        "h5_file": h5_path.name,
        "h5_upper_shape": list(upper.shape),
        "h5_lower_shape": list(lower.shape),
        "mesh_file": glb_path.name,
        "glb_size_bytes": glb_path.stat().st_size,
        "independent_fdi_nodes": len(nodes),
        "triangles_total": sum(record["triangles"] for record in geom_records),
        "watertight_tooth_meshes": sum(record["watertight"] for record in geom_records),
        "fitted_lower_relative_pose_verified": research_stage == "18C3C",
        "bbox_span_native_units": [round(float(v), 5) for v in np.ptp(all_points, axis=0)],
        "units": "unverified",
        "accuracy": "not_measured",
        "clinical_approval": False,
        "mesh_by_fdi": geom_records,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    # Mesh-only images: native source axes intentionally NOT labelled clinical
    # front/upper/right until orientation is independently established.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(15, 5))
    for index, (elev, azim, name) in enumerate(
        [(90, -90, "+Z view"), (0, -90, "+X view"), (0, 0, "+Y view")], start=1
    ):
        ax = fig.add_subplot(1, 3, index, projection="3d")
        for j, vertices in enumerate(points_for_preview):
            ax.scatter(
                vertices[:, 0], vertices[:, 1], vertices[:, 2],
                s=0.13, alpha=0.65,
                color="#4882a0" if j < 14 else "#ad857b",
                rasterized=True,
            )
        ax.set_title(f"Native coordinates: {name}")
        ax.view_init(elev=elev, azim=azim)
        ax.set_box_aspect([1, 1, 1], zoom=0.90)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z")
    fig.suptitle(f"Task {research_stage}: {h5_path.name} (research geometry, not clinical validation)")
    fig.tight_layout()
    fig.savefig(preview_path, dpi=140)
    plt.close(fig)
    print(
        f"{h5_path.name}: PASS {len(nodes)} teeth, "
        f"{report['triangles_total']} triangles, "
        f"{report['watertight_tooth_meshes']}/28 watertight, "
        f"{report['glb_size_bytes']} bytes GLB"
    )
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--h5", type=Path, required=True)
    parser.add_argument("--glb", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--preview", type=Path, required=True)
    parser.add_argument("--research-stage", choices=("18B", "18C3C"), default="18B")
    args = parser.parse_args()
    inspect_case(args.h5, args.glb, args.manifest, args.report, args.preview, research_stage=args.research_stage)


if __name__ == "__main__":
    main()
