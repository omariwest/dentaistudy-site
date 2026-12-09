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

## Last completed task — D6B-3

Implemented on 10 December 2026. **Engineering/build complete; founder browser visual approval pending.**

The existing real viewer was corrected in place for appliance metal presentation only:

- the frozen bracket/tube meshes now use one shared neutral stainless `MeshStandardMaterial` instead of the too-dark authored GLB web materials;
- material is light neutral gray with restrained metallic response (`metalness 0.68`, `roughness 0.24`);
- the existing scene lighting was rebalanced into neutral ambient/hemisphere light plus key, fill and rear-rim directional lights so tie wings, slots, hooks and molar tubes remain readable rather than collapsing to black;
- frozen mesh geometry, appliance placement, scale, handedness, slot/lumen anchors, tooth-relative transforms, wire geometry/material and UI were not changed;
- the existing validator now guards the shared stainless material and lighting contract.

Code commit:

- `f9ea346649ffd70d3446801ffb02afef5998b2e4`

Verification:

- GitHub Actions run `48423438441` — **SUCCESS** for viewer V1 validation/TypeScript and the public-research geometry regression;
- protected Vercel deployment `dpl_CdQuJZvfBcdaDmpRXVTf5AyffbT7` — **READY** from the exact code commit;
- `/appliance-preview` returns HTTP 200;
- review URL: `https://bracketmotion-preview-5gu1h0dh1-amarsaaliomer-6121.vercel.app/appliance-preview`.

This closes the engineering part of D6B-3 only. Do not call the visual result accepted until the founder reviews the actual browser rendering.

### Previous D6B-2 state retained

Full-arch provisional sizing, neighbor-derived facial direction and central bonding-pad enamel seating were already corrected and verified before D6B-3. Frozen Blender geometry remained untouched.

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

Known remaining issues / review boundaries:

- D6B-3 stainless rendering and lighting are implemented but still require founder visual acceptance in the real browser;
- the current archwire is still a simple round illustrative spline and does not yet read as a finished NiTi wire;
- the public research crown reconstruction is visibly faceted; this is a source-model limitation and must not trigger unnecessary bracket redesign;
- final whole-viewer scale/presentation still requires founder visual judgment.

## Next allowed task

### Founder visual review — D6B-3

Review the protected real-browser appliance viewer at:

`https://bracketmotion-preview-5gu1h0dh1-amarsaaliomer-6121.vercel.app/appliance-preview`

Judge only the metallic bracket/tube rendering and lighting in this gate. Do not mix NiTi-wire redesign into the same approval decision.

If the stainless appearance is rejected, correct only the verified material/lighting defect and review again.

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

**D6B-3 founder visual review. Engineering/build are complete; do not begin D6B-4 until the founder accepts the stainless bracket/tube rendering and lighting.**
