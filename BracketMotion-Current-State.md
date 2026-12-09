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

**D6B — real-viewer appliance integration and visual correction — OPEN.**

D6B is not passed until the founder visually accepts the complete appliance presentation in the actual browser viewer.

The engineering work through **D6B-2** is complete and verified. The current remaining D6B work is intentionally split into small visual gates.

## Last completed task — D6B-2

Completed on 10 December 2026.

The existing `ClinicalViewer.tsx` provisional full-arch appliance placement was corrected in place:

- crown width now comes from actual 3D crown vertex projection onto the local mesiodistal axis instead of rotated world AABB width/depth;
- facial direction comes from the local neighbor-to-neighbor arch tangent rather than whole-arch centroid direction;
- enamel seating uses the frozen asset's actual central bonding-pad depth rather than the remote backmost rim;
- proportional illustration ratios were recalibrated from the accepted case-1 reference placements;
- tooth-relative transforms, handedness, real slot/lumen wire anchors, absent-tooth handling, FDI ordering, existing UI and existing viewer architecture were preserved.

Frozen Blender appliance meshes were not modified.

Important commits:

- `36745087bb9bc70f4a0ed765b4c5be1d2d4c9656` — D6B-2 placement correction
- `588bec65be67090ca254e64391d6dac18c7a2641` — regression validator
- `58f767ca4539054afbd6099e5ed98fc1f21b17f4` — verified corrected build record
- `62b13e8a12faca6a8b6c193dc3777e60ce67c02d` — final historical v135 record before documentation cleanup

CI and protected Vercel preview passed. That proves the build, not final visual quality.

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

The founder has not accepted the complete D6B browser appearance.

Known remaining issues visible in the actual viewer:

- appliance metal renders too dark / nearly black under the existing material-lighting setup;
- lighting does not yet present the frozen geometry with professional clinical-metal readability;
- the current archwire is still a simple round illustrative spline and does not yet read as a finished NiTi wire;
- the public research crown reconstruction is visibly faceted; this is a source-model limitation and must not trigger unnecessary bracket redesign;
- final whole-viewer scale/presentation still requires founder visual judgment.

## Next allowed task

### D6B-3 — metallic rendering and lighting only

Correct the existing appliance material/lighting presentation so the already-approved bracket/tube geometry reads as professional stainless orthodontic hardware.

Scope boundary:

- work in the existing renderer/material/light path;
- no bracket geometry redesign;
- no wire redesign in the same gate;
- no new renderer or styling system;
- stop for real browser visual review.

### After D6B-3 founder approval

**D6B-4 — NiTi archwire appearance only.**

Improve the current wire presentation in the existing path while preserving real slot/lumen anchoring and tooth-relative updates.

Stop again for founder review.

## Blocked until complete D6B approval

Do not advance to these yet:

- D6C full-arch visual calibration / correction;
- archwire material/size controls beyond the bounded D6B wire presentation gate;
- O-ties;
- steel ligatures;
- power chains;
- coil springs;
- interarch elastics;
- final mechanics integration/regression.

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

**D6B-3 — metallic bracket/tube rendering and lighting in the existing real browser viewer.**
