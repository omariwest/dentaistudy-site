# BracketMotion — Current State

> **Authoritative execution state.**
>
> **Repository:** `omariwest/dentaistudy-site`
>
> **Branch:** `bracketmotion`
>
> **DentAIstudy `main`: untouched by BracketMotion work.**
>
> **Historical snapshot:** `bracketmotion-archive-v135`

## Current gate

**D6C — full-arch visual calibration/correction — OPEN.**

D6B is **PASSED**. The founder accepted the stainless appliances and mirror-polished NiTi wire in the real browser viewer on 11 December 2026.

D6C is intentionally split into small visual gates so scale, orientation and whole-arch review are not mixed together.

## Last completed task — D6C-1

Implemented on 11 December 2026. **Engineering/build complete; founder browser visual approval pending.**

Bracket-to-crown proportions were recalibrated without reopening frozen appliance geometry or moving the wire anchors.

The existing family placement is preserved, then the visible appliance body is scaled around its actual slot/lumen point:

- standard twin → `0.84` visual factor;
- canine → `0.82`;
- premolar → `0.76` (strongest correction because the small crowns were being visually swallowed);
- molar tube → `0.86`.

This keeps the already-approved slot/lumen point fixed while reducing crown coverage. NiTi routing/thickness/material, D6B-3 lighting, tooth geometry and long-axis/orientation logic were not changed.

Code commit:

- `c120dbedac2852376373d59d4d09234165b587d7`

Verification:

- GitHub Actions run `48690476647` — **SUCCESS** for viewer V1 validation/TypeScript and public-research geometry regression;
- protected Vercel deployment `dpl_DGRGC5yw7PEzPhhdWPFb18r6Ug1b` — **READY** from the exact code commit;
- `/appliance-preview` returns HTTP 200;
- review URL: `https://bracketmotion-preview-i3x493imt-amarsaaliomer-6121.vercel.app/appliance-preview`.

The validator now protects the slot-anchored proportion calibration so a later scale edit cannot silently move the wire anchor.

### D6B-4b founder approval

The founder visually approved the mirror-polished NiTi wire on 11 December 2026 and confirmed the project now has an acceptable round NiTi wire basis. Future rectangular stainless-steel wire can use a different cross-section later without reopening this visual gate.

D6B is therefore **PASSED**.

### D6B-3 founder approval

The founder visually reviewed the D6B-3 protected browser preview on 10 December 2026 and approved the stainless bracket/tube rendering and lighting.

D6B-3 is **PASSED** and protected from unrelated changes.

## Frozen appliance geometry — do not casually reopen

The appliance-geometry phase is complete.

### Standard twin
**D2R2 — FROZEN**

Used for incisors.

### Canine
**D2R3A-R7 — FROZEN**

Dedicated rhomboidal canine body with handed variants and approved hook language.

### Premolar
**D2R3B-R1 — FROZEN**

Common first/second premolar family, straight rather than rhomboidal, with handed variants.

### Molar
**D4B — FROZEN**

Handed generic direct-bond molar buccal-tube family for first and second molars.

Do not change these meshes merely to compensate for bad lighting, material response, provisional viewer placement, or wire presentation.

## Canonical family mapping

- incisors → D2R2 standard twin
- canines → D2R3A-R7
- first + second premolars → D2R3B-R1
- first + second molars → D4B

The current viewer uses the frozen local GLB assets and actual slot/lumen landmarks.

## Current visible problems

Known remaining issues / review boundaries:

- D6C-1 bracket-to-crown proportion calibration requires founder visual approval in the real browser;
- some brackets still appear not to respect the crown long axis; that is intentionally reserved for D6C-2;
- the public research crown reconstruction is visibly faceted; this is a source-model limitation and must not trigger unnecessary bracket redesign;
- natural tooth color/material presentation remains a separate later presentation task.

## Next allowed task

### Founder visual review — D6C-1

Review:

`https://bracketmotion-preview-i3x493imt-amarsaaliomer-6121.vercel.app/appliance-preview`

Judge only bracket/tube proportion relative to the visible crowns. Long-axis orientation is deliberately not corrected in this gate.

If approved:

**D6C-2 — long-axis / bracket orientation correction only.**

After D6C-2:

**D6C-3 — whole-arch final visual calibration review.**

## Remaining planned gates after D6C-1

After this current review, **10 planned gates remain** to finish the currently defined V1 appliance/mechanics path:

1. D6C-2 long-axis / bracket orientation correction.
2. D6C-3 whole-arch final visual calibration review.
3. Natural tooth material/color presentation.
4. Archwire material/size/cross-section controls.
5. O-ties.
6. Steel ligatures.
7. Power chains.
8. Coil springs.
9. Interarch elastics.
10. Final mechanics integration/regression.

## Blocked until D6C calibration approval

Do not advance to auxiliaries or final mechanics integration until D6C-1 through D6C-3 are accepted.

## Active repository layout

The active branch has been cleaned so takeover does not require reading historical debris.

- `BRACKETMOTION-START-HERE.md` — first takeover file.
- `BracketMotion-Product-Identity.md` — stable identity and permanent boundaries.
- `BracketMotion-Current-State.md` — this living execution state.
- `BracketMotion-Decision-History.md` — concise reasoned history.
- `bracketmotion-site/frozen-assets/` — canonical final appliance sources only.
- `bracketmotion-site/public/appliances/` — served viewer copies.
- `bracketmotion-archive-v135` — exact pre-cleanup historical snapshot.

Repository cleanup completed on 10 December 2026:

- 129 legacy master trackers and obsolete handoff/report documents were removed from the active branch;
- the old `bracketmotion-site/folder/` research tree was removed from the active branch;
- only canonical final appliance inputs remain under `bracketmotion-site/frozen-assets/`;
- the real viewer and validator paths were updated in place;
- GitHub Actions run `48364776335` passed the active viewer V1 validation + TypeScript job on the cleaned layout.

Old v7–v135 trackers, obsolete handoffs, rejected Blender iterations, proof screenshots and diagnostics are intentionally absent from the active branch.

## Existing viewer architecture that should be preserved

`bracketmotion-site/src/ClinicalViewer.tsx` remains the real viewer foundation.

Preserve:

- React Three Fiber / Three.js architecture;
- existing tooth traversal;
- selectable/movable individual teeth;
- corrected tooth-relative appliance transforms;
- absent-tooth filtering;
- upper/lower arch grouping;
- FDI anatomical wire ordering;
- real bracket slot / molar lumen wire anchors;
- existing five camera views;
- existing clinical controls and responsive layout.

Do not resurrect old procedural box-style appliance geometry.

## Clinical/product truth

BracketMotion is currently a **photo-first, clinician-reviewed visual orthodontic planning and communication tool**.

The five-photo reconstruction is an approximation, not a scan or digital impression.

Current appliance placement and mechanics are illustrative and clinician-reviewed. Do not claim:

- manufacturing accuracy;
- bracket prescription accuracy;
- exact mm placement;
- exact force/torque/stress/strain;
- biologic movement prediction;
- treatment-time prediction;
- autonomous treatment planning.

The visible product label/boundary remains:

**Photo-guided approximation · clinician review required.**

## Immediate handoff sentence

If this file is current, the next assistant should continue from:

**D6C-1 founder visual review. Engineering/build are complete and D6B is passed. If proportions are approved, continue to D6C-2 long-axis / bracket orientation correction only.**
