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

## Last completed task — D6C-1b

Implemented on 11 December 2026. **Engineering/build complete; founder browser visual approval pending.**

D6C-1 received a focused proportion correction after founder review.

Founder-approved D6C-1 groups are frozen at their accepted values:

- upper central + lateral incisors → `0.84`;
- upper canine → `0.82`;
- upper + lower premolars → `0.76`;
- upper + lower molar tubes → `0.86`.

Only the rejected lower groups were changed:

- lower central + lateral incisors → increased from `0.84` to `0.94`;
- lower canine → increased from `0.82` to `1.02`.

The calibration is now arch-specific and still scales around the actual slot/lumen point, so the approved wire anchors do not move. No bracket geometry, wire, lighting, tooth model, premolar/molar sizing, upper anterior sizing, or long-axis/orientation logic was changed.

Code commit:

- `3a6d9a563116b6c4eddb7b9e0c4fb81c19457c16`

Verification:

- GitHub Actions run `48709010085` — **SUCCESS** for viewer V1 validation/TypeScript and public-research geometry regression;
- protected Vercel deployment `dpl_6YivJ3z7gbh3TWv6ToJohimgrfZm` — **READY** from the exact code commit;
- `/appliance-preview` returns HTTP 200;
- review URL: `https://bracketmotion-preview-68qh9xypo-amarsaaliomer-6121.vercel.app/appliance-preview`.

The validator now protects the arch-specific D6C-1b scale map and slot-anchored scaling.

### D6C-1 partial founder approval retained

From the first D6C-1 browser review, the founder approved and froze:

- buccal tubes;
- premolars;
- upper central incisors;
- upper lateral incisors;
- upper canine proportion.

The founder rejected only lower incisor and lower canine proportions, which D6C-1b addresses.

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

- D6C-1b lower incisor + lower canine proportion correction requires founder visual approval in the real browser;
- some brackets still appear not to respect the crown long axis; that is intentionally reserved for D6C-2;
- the public research crown reconstruction is visibly faceted; this is a source-model limitation and must not trigger unnecessary bracket redesign;
- natural tooth color/material presentation remains a separate later presentation task.

## Next allowed task

### Founder visual review — D6C-1b

Review:

`https://bracketmotion-preview-68qh9xypo-amarsaaliomer-6121.vercel.app/appliance-preview`

Judge only the corrected lower incisor and lower canine proportions. All previously approved D6C-1 groups are frozen.

If approved:

**D6C-2 — long-axis / bracket orientation correction only.**

After D6C-2:

**D6C-3 — whole-arch final visual calibration review.**

## Remaining planned gates after D6C-1b

After this current review is approved, **10 planned gates remain** to finish the currently defined V1 appliance/mechanics path:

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

**D6C-1b founder visual review. Engineering/build are complete. If the corrected lower incisors and lower canine are approved, close D6C-1 and continue to D6C-2 long-axis / bracket orientation correction only.**
