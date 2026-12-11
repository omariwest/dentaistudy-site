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

**D6C-2 — long-axis / bracket orientation correction — ENGINEERING COMPLETE; FOUNDER BROWSER VISUAL APPROVAL PENDING.**

D6C-1 is **PASSED**. The founder approved the D6C-1b lower anterior proportion correction on 11 December 2026, which closes the complete proportion-calibration gate.

D6B remains **PASSED**. The founder accepted the stainless appliances and mirror-polished NiTi wire in the real browser viewer on 11 December 2026.

D6C remains intentionally split into small visual gates so scale, orientation and whole-arch review are not mixed together.

## Last completed task — D6C-2

Implemented on 11 December 2026. **Engineering/build complete; founder browser visual approval pending.**

D6C-2 corrects appliance long-axis orientation without reopening any accepted D6C-1 proportion work.

What changed:

- each non-proof appliance now derives a visible crown long axis from gingival and occlusal/incisal crown-vertex bands;
- that long axis is projected into the facial tangent plane before the appliance basis is built;
- the appliance therefore rotates with the crown instead of remaining upright to the scene's global Y axis.

What was deliberately preserved:

- the D6C-1b arch-specific visual scale map;
- the previous horizontal mesiodistal measurement axis;
- left/right family selection / handedness;
- the real bracket slot / molar lumen anchor;
- frozen bracket and molar geometry;
- NiTi wire routing, material and presentation;
- tooth meshes, tooth positions, lighting and materials.

This separation makes D6C-2 an orientation-only correction: it cannot silently rescale the founder-approved appliance proportions.

Code commit:

- `21f90d806d050ca2fb43d5b0bb189e3f37dc6fcd`

Verification:

- Vercel project build command ran `validate:v1`, TypeScript and Vite successfully;
- GitHub Actions run `48798733188` — **SUCCESS**;
- Vercel deployment `dpl_J8LqxunCcYxTCmTG9KKXSg7GVskT` — **READY** from the exact code commit;
- review URL: `https://bracketmotion-preview-64ici1da0-amarsaaliomer-6121.vercel.app/appliance-preview`.

The validator now protects the D6C-2 crown-axis orientation contract and explicitly prevents the orientation correction from changing D6C-1b width scaling.

### D6C-1 passed

Founder-approved and frozen values:

- upper central + lateral incisors → `0.84`;
- upper canine → `0.82`;
- upper + lower premolars → `0.76`;
- upper + lower molar tubes → `0.86`;
- lower central + lateral incisors → `0.94`;
- lower canine → `1.02`.

D6C-1 scaling remains centered on the actual slot/lumen point, so the approved wire anchors do not move.

### D6B passed

Stainless appliances and the mirror-polished round NiTi wire are founder-approved and protected from unrelated D6C changes.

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

- D6C-2 crown long-axis / bracket orientation correction requires founder visual approval in the real browser;
- D6C-1 appliance proportions are frozen and should not be judged/reopened during this orientation review;
- the public research crown reconstruction is visibly faceted; this is a source-model limitation and must not trigger unnecessary bracket redesign;
- natural tooth color/material presentation remains a separate later presentation task.

## Next allowed task

### Founder visual review — D6C-2

Review:

`https://bracketmotion-preview-64ici1da0-amarsaaliomer-6121.vercel.app/appliance-preview`

Judge **orientation / crown long-axis alignment only**. D6C-1 proportions, frozen geometry, wire and materials are not part of this review.

If approved:

**D6C-3 — whole-arch final visual calibration review only.**

## Remaining planned gates

**10 gates remain including the current D6C-2 founder approval gate. Once D6C-2 is approved, 9 planned gates remain:**

1. D6C-3 whole-arch final visual calibration review.
2. Natural tooth material/color presentation.
3. Archwire material/size/cross-section controls.
4. O-ties.
5. Steel ligatures.
6. Power chains.
7. Coil springs.
8. Interarch elastics.
9. Final mechanics integration/regression.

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

**D6C-2 founder visual review. Engineering/build and regression verification are complete. If the crown long-axis / bracket orientation correction is approved, close D6C-2 and continue to D6C-3 whole-arch final visual calibration review only.**
