import fs from "node:fs";

const read = (path) => fs.readFileSync(new URL(path, import.meta.url), "utf8");
const app = read("../src/App.tsx");
const css = read("../src/styles.css");
const scan = read("../src/ScanWorkflow.tsx");
const ceph = read("../src/CephAnalysis.tsx");
const photoMatch = read("../src/photoMatch.ts");
const photoWorkspace = read("../src/PhotoMatchWorkspace.tsx");
const genericViewer = read("../src/ClinicalViewer.tsx");

const cephWorker = read("../src/cephInference.worker.ts");
const cephGeometry = read("../src/cephGeometry.ts");
const clinicalAI = read("../supabase/functions/bracketmotion-clinical-reasoning/index.ts");
const index = read("../index.html");
const manifest = JSON.parse(read("../public/manifest.webmanifest"));
const serviceWorker = read("../public/sw.js");
const finalBrandMark = read("../public/icons/bracketmotion-icon.svg");

function requireText(source, token, label) {
  if (!source.includes(token)) {
    throw new Error(`V1 validation failed: ${label} is missing (${token}).`);
  }
}

const clinicalRecordInputs = [
  "Patient label / case ID",
  "Patient and clinical history",
  "Chief complaint / treatment goal",
  "Medical history",
  "Dental / orthodontic history",
  "Allergies / habits / clinical notes",
  "Five intraoral photographs",
  "Facial photographs",
  "Radiographic records",
];
clinicalRecordInputs.forEach((token) => requireText(app, token, "clinical records input"));
if (app.includes("Additional clinical records") || app.includes("RecordStatus") || app.includes('"Local Case"')) {
  throw new Error("V1 validation failed: obsolete clinical record checklist or demo label remains.");
}
[
  'chiefComplaint: "Improve my smile."',
  'medicalHistory: "Not provided"',
  'dentalHistory: "Not provided"',
  'notes: "Not provided"',
  'placeholder="Patient name or case ID"',
].forEach((token) => requireText(app, token, "neutral new-case defaults"));

const recordPage = app.split("function CaseRecordsView(")[1]?.split("function FindingsView(")[0] || "";
const diagnosisPage = app.split("function FindingsView(")[1]?.split("type TreatmentPlanState")[0] || "";
const recordCards = ["case-details-title", "intraoral-photos-title", "facial-photos-title", "radiographs-title"];
const cardPositions = recordCards.map((id) => recordPage.indexOf(`aria-labelledby="${id}"`));
if (cardPositions.some((position) => position < 0) ||
    cardPositions.some((position, index) => index > 0 && position <= cardPositions[index - 1]) ||
    recordPage.includes('className="case-content-column"')) {
  throw new Error("V1 validation failed: Clinical Records grid must preserve natural mobile reading order.");
}
const rightColumn = diagnosisPage.lastIndexOf('className="case-content-column"');
const facial = diagnosisPage.indexOf('aria-labelledby="facial-title"');
const cephSection = diagnosisPage.indexOf('aria-labelledby="ceph-title"');
if (rightColumn < 0 || facial <= rightColumn || cephSection <= facial) {
  throw new Error("V1 validation failed: Diagnosis facial and cephalometry sections must keep their layout order.");
}
for (const removed of [
  'aria-labelledby="scope-screen-title"',
  'onScopeIssue',
  'ceph-tracing__clinical-fields',
  'Primary unsupported treatment need',
]) {
  if (diagnosisPage.includes(removed)) {
    throw new Error(`V1 validation failed: removed clinical UI returned (${removed}).`);
  }
}
for (const selector of [
  ".case-workflow-page__header {", ".readiness-card {", ".case-section {",
  ".ai-review-card {", ".plan-blocked-card {", ".plan-strategy-grid {",
  ".plan-approval-panel {",
]) {
  const start = css.indexOf(selector);
  const end = css.indexOf("}", start);
  if (start < 0 || end < 0 || !css.slice(start, end).includes("width: min(1280px, 100%);")) {
    throw new Error(`V1 validation failed: workflow width is inconsistent (${selector}).`);
  }
}
if (!css.includes(".ceph-tracing__viewer {\n  display: grid;\n  grid-template-rows: minmax(0, 1fr);") ||
    !css.includes(".ceph-tracing__svg {\n  display: block;\n  width: 100%;\n  min-width: 0;\n  height: 100%;\n  min-height: 0;")) {
  throw new Error("V1 validation failed: cephalogram SVG must fit the bounded viewer without clipping.");
}
if (!css.includes("height: clamp(340px, calc(100dvh - 210px), 730px);") ||
    css.includes(".ceph-tracing__progress") ||
    ceph.includes('className="ceph-tracing__progress"') ||
    !ceph.includes('sessionActive ? () => void run() : onSignIn') ||
    !ceph.includes('busy ? progress || "Checking image…"') ||
    !ceph.includes('<span aria-live="polite">') || ceph.includes('<span role="status" aria-live="polite">') ||
    !ceph.includes('preserveAspectRatio="xMidYMid meet"') ||
    !cephWorker.includes('text: "Preparing analysis…"') ||
    !cephWorker.includes('text: "Finding landmarks…"') ||
    !cephWorker.includes('text: "Finishing tracing…"')) {
  throw new Error("V1 validation failed: cephalometric viewer size or inline progress has regressed.");
}
// R3: Only a high-confidence lateral-view classification may unlock local CephViT.
if (!app.includes('mode: "ceph_modality_check"') ||
    !app.includes("cephTrace.modalityVerified === true") ||
    !ceph.includes('const view = await onCheckModality(photo.file);') ||
    !ceph.includes('if (view !== "lateral_cephalogram")') ||
    !ceph.includes("modalityVerified: true") ||
    !ceph.includes("sessionActive ? () => void run() : onSignIn") ||
    !cephGeometry.includes("modalityVerified: boolean;") ||
    !clinicalAI.includes('body?.mode === "ceph_modality_check"') ||
    !clinicalAI.includes('responseJsonSchema: cephModalitySchema') ||
    !clinicalAI.includes('generated?.confidence !== "high"') ||
    !clinicalAI.includes('if (input.mode === "ceph_modality_check") {') ||
    ceph.indexOf('if (view !== "lateral_cephalogram")') >= ceph.indexOf('const worker = new Worker(') ||
    clinicalAI.indexOf("console.info(\"BM_STAGE auth_ok\");") >= clinicalAI.indexOf("const rawBody = await req.text();")) {
  throw new Error("V1 validation failed: panoramic/unknown radiographs must be rejected before CephViT.");
}

// R4: AI may flag image-grounded key-point concerns but cannot mutate geometry.
if (!app.includes('mode: "ceph_landmark_review"') ||
    !app.includes('ctx.strokeText(landmark') ||
    !app.includes('onReviewLandmarks={reviewCephLandmarks}') ||
    !ceph.includes('aiReview = await onReviewLandmarks(photo.file, points, width, height);') ||
    !ceph.includes('if (request !== runRef.current) return;') ||
    !ceph.includes('aiReview: { assessment: "stale", flags: [] }') ||
    !ceph.includes('ceph-tracing__quality-flags') ||
    !ceph.includes('Clinician approved') ||
    !ceph.includes('onClick={() => void recheckLandmarks()}') ||
    !cephGeometry.includes('export type CephQualityReview = {') ||
    !css.includes('.ceph-tracing__results-heading {') ||
    !css.includes('.ceph-tracing__quality {') ||
    !clinicalAI.includes('responseJsonSchema: cephLandmarkReviewSchema') ||
    !clinicalAI.includes('geometry_write_access: false') ||
    !clinicalAI.includes('if (input.mode === "ceph_landmark_review") {') ||
    !clinicalAI.includes('const assessment = flags.length > 0 ? "review_required"')) {
  throw new Error("V1 validation failed: R4 non-mutating image-based landmark review is incomplete.");
}
const cephResultHandler = ceph.split('worker.onmessage = async')[1]?.split('worker.onerror =')[0] || "";
if (!cephResultHandler.includes('setProgress("Reviewing landmark positions…");') ||
    cephResultHandler.indexOf('setProgress("Reviewing landmark positions…");') >= cephResultHandler.indexOf('onTraceChange({') ||
    cephResultHandler.includes('points: aiReview') ||
    !ceph.includes('if (!current || busy) return;')) {
  throw new Error("V1 validation failed: R4 landmark review must complete before display and cannot replace model points.");
}

// Founder review follow-up: full-box loading shimmer, explicit keyboard point focus,
// contextual empty plan state, and no raw Proffit source tokens in AI prose.
if (!ceph.includes('ceph-tracing__empty-result${busy ? " is-loading" : ""}') ||
    !ceph.includes('aria-busy={busy}') ||
    !ceph.includes('event.currentTarget.focus();') ||
    !ceph.includes('keyboard arrow keys for fine adjustment') ||
    !css.includes('.ceph-tracing__empty-result.is-loading {') ||
    !css.includes('animation: clinical-action-shimmer 1.5s ease-in-out infinite;') ||
    !app.includes('case-section plan-options-empty') ||
    !app.includes('cleanAiSourceMarkers(item.mechanics)') ||
    !css.includes('.plan-options-empty strong {') ||
    !clinicalAI.includes('function cleanClinicalProse(value: unknown') ||
    !clinicalAI.includes('mechanics: cleanClinicalProse(item?.mechanics') ||
    !clinicalAI.includes('source_ids: cleanSourceIds(item?.source_ids)') ||
    !clinicalAI.includes('NEVER put an ID such as [PROFFIT_2025_CH15_ALIGNMENT]')) {
  throw new Error("V1 validation failed: founder ceph/loading/plan typography or source-ID review regressions.");
}

const diagnosisSource = app.split("function FindingsView(")[1]?.split("function TreatmentPlanView(")[0] || "";
const planSource = app.split("function TreatmentPlanView(")[1]?.split("function AuthDialog(")[0] || "";
for (const [label, source, busy] of [
  ["Diagnosis", diagnosisSource, "diagnosisLoading"],
  ["Treatment", planSource, "suggestionsLoading"],
]) {
  if (!source.includes(`className="ai-review-gate" aria-busy={${busy}}`) ||
      !source.includes(`aria-busy={${busy}}`)) {
    throw new Error(`V1 validation failed: ${label} working button must expose progress state.`);
  }
}
if (!ceph.includes('aria-busy={busy} onClick={sessionActive ? () => void run() : onSignIn}') ||
    !css.includes('.ai-review-button[aria-busy="true"],') ||
    !css.includes('.ceph-tracing__actions > .app-quiet-button[aria-busy="true"]') ||
    !css.includes('animation: clinical-action-shimmer 1.45s linear infinite;') ||
    !css.includes('@keyframes clinical-action-shimmer')) {
  throw new Error("V1 validation failed: meaningful clinical action shimmer is missing.");
}
for (const id of ["diagnosis-draft-title", "occlusion-title", "oral-title", "facial-title"]) {
  requireText(diagnosisPage, `aria-labelledby="${id}" aria-busy={diagnosisLoading}`, "draft heading shimmer state");
}
if (!css.includes('.case-section[aria-busy="true"] .case-section__heading h2 {') ||
    !css.includes('background-clip: text;') ||
    !css.includes('animation: clinical-action-shimmer 1.45s linear infinite;') ||
    !css.includes('@media (prefers-reduced-motion: reduce)') ||
    css.includes(".scope-select") || css.includes(".scope-warning") ||
    css.includes(".ceph-tracing__clinical-fields") ||
    !ceph.includes('<section className="ceph-tracing__empty-result" aria-label="Measurements">') ||
    ceph.includes("ReactNode") || ceph.includes("{children}") ||
    !app.includes('Clinician-verified numeric measurements:')) {
  throw new Error("V1 validation failed: diagnosis shimmer and uncluttered measured cephalometry have regressed.");
}

if (css.includes(".case-workflow-page--split") || app.includes("case-workflow-page--split")) {
  throw new Error("V1 validation failed: obsolete split-layout overrides remain.");
}

const photoFirstGate = [
  'const missingCount = intraoralPhotoSlots.filter((slot) => !photos[slot.key]).length;',
  'const planningReady = missingCount === 0 && !scopeIssue;',
  'cephTrace.modalityVerified === true &&',
  'const canOpenTreatment = planningReady && diagnosis.approved && cephVerified;',
  'activeSection === "Case" ? "Findings" : activeSection === "Findings" ? "Plan" : "Setup"',
  '(activeSection === "Findings" ? canOpenTreatment : planApproved)',
  'if ((section === "Plan" || section === "Setup" || section === "Stages") && !canOpenTreatment)',
  'if ((section === "Setup" || section === "Stages") && !planApproved)',
  'if (section === "Stages" && !setupApproved)',
  'photos: photoInputs,',
  'onApproveDiagnosis',
  'canOpenTreatment={canOpenTreatment}',
  'disabled={!canOpenTreatment}',
  'if (!canOpenTreatment || !plan.problemList.trim() || !plan.goals.trim()) return;',
  'if (!canOpenTreatment) {',
  'planningReady={canOpenTreatment}',
  'onApprove={approveTreatmentPlan}',
  'onOptionChange={updateTreatmentOption}',
];
photoFirstGate.forEach((token) => requireText(app, token, "photo-first clinical gate"));
const cephChanges = app.split('onCephTraceChange={(next) => {')[1]?.split('onOpenRecords={() =>', 1)[0] || "";
const cephReapproval = cephChanges.split('onApproveCeph={(next) => {')[1] || "";
const cephEdits = cephChanges.split('onApproveCeph={(next) => {')[0] || "";
if (!cephEdits.includes('if (cephTrace?.approved) {') ||
    !cephEdits.includes('setDiagnosis((current) => ({ ...current, approved: false }));') ||
    !cephEdits.includes('setPlanApproved(false);') ||
    !cephReapproval.includes('setCephTrace(next);') ||
    cephReapproval.includes('setDiagnosis((current) => ({ ...current, approved: false }));') ||
    !ceph.includes('corrected: true, approved: false') ||
    !ceph.includes('if (trace) onTraceChange(null);') ||
    !app.includes('if (key !== "ceph" || photos.ceph) {')) {
  throw new Error("V1 validation failed: cephalometric approval and edited-landmark invalidation must preserve the review flow.");
}

["frontal", "upperOcclusal", "lowerOcclusal", "rightBuccal", "leftBuccal"].forEach((slot) => {
  requireText(app, `{ key: "${slot}",`, "five-photo input");
});
["Skeletal analysis", "Dental analysis", "Soft tissue analysis"].forEach((title) => {
  requireText(ceph, title, "cephalometric analysis group");
});
["SN_MP", "SN_PP", "PP_MP", "IMPA", "INTERINCISAL"].forEach((name) => {
  requireText(cephGeometry, name, "additional cephalometric measurement");
});
["sanitizePhotos", "inlineData", "diagnosisSchema", "gates.diagnosis_approved"].forEach((token) => {
  requireText(clinicalAI, token, "single Gemini clinical review");
});
if (ceph.includes("Initial model download") || ceph.includes("Source and attribution")) {
  throw new Error("V1 validation failed: clinical workspace contains developer metadata.");
}

// R5: the routine five-photo path is first and uses clinician-correctable
// reference anatomy. Legacy STL/PLY remains available but is no longer required.
for (const [source, token, label] of [
  [app, 'Five-photo model', 'photo-first 3D tab'],
  [app, 'Advanced STL/PLY', 'optional legacy scan tab'],
  [app, 'mode: "photo_3d_match"', 'five-photo AI request'],
  [app, 'setPhotoFit(normalizePhotoMatch(result.match))', 'photo draft hydration'],
  [app, 'photoMatchRequestRef.current += 1;', 'invalidation of stale draft'],
  [app, 'onPhotoFitChange={updatePhotoFit}', 'clinician edit state'],
  [app, 'photos={references}', 'single five-photo source'],
  [photoWorkspace, 'Prepare 3D match', 'explicit AI trigger'],
  [photoWorkspace, 'confirmReplacement && !isStages', 'protected AI regeneration'],
  [photoWorkspace, 'readOnly={isStages}', 'view-only approved stage'],
  [app, 'if (planApproved) return;', 'upstream fit approval invalidation'],
  [genericViewer, 'readOnly={readOnly}', 'disabled controls for approved stage'],
  [genericViewer, 'f2cfe96f19dba7ec3982f2b06e6a34a1f6670450', 'pinned external reference asset'],
  [css, '.photo-match__replace {', 'regeneration confirmation UI'],
  [photoWorkspace, 'Approve 3D fit', 'explicit clinician approval'],
  [photoWorkspace, 'Mark tooth absent', 'clinician-only missing tooth edit'],
  [photoWorkspace, 'onPhotoToothEdit={isStages ? undefined : changeTooth}', 'interactive tooth correction'],
  [photoWorkspace, 'Reference photographs', 'collapsible five-view reference'],
  [photoMatch, 'fdiForToothId', 'valid tooth identification'],
  [photoMatch, 'Illustrative, deliberately small labiolingual hints only', 'non-exact photo hint acknowledgement'],
  [genericViewer, 'onToothEdit={photoFit && !readOnly ? onPhotoToothEdit : undefined}', 'shared generic tooth viewer'],
  [genericViewer, 'CC BY-SA 2.1 JP', 'model source license'],
  [scan, 'Scan and segmentation', 'retained advanced STL/PLY engine'],
  [clinicalAI, 'body?.mode === "photo_3d_match"', 'server mode'],
  [clinicalAI, 'clinical_plan_approved || !Array.isArray(input.photos)', 'server clinical approval gate'],
  [clinicalAI, 'automatic_tooth_removal: false', 'no AI-driven tooth deletion'],
  [clinicalAI, 'normalizePhotoMatch(generated)', 'server result validation'],
  [css, '.photo-match__main {', 'bounded correction panel'],
  [css, '@media (max-width: 1000px)', 'tablet layout'],
]) requireText(source, token, label);

const representativeFamilies = [
  {
    name: "Class I crowding — non-extraction",
    checks: [
      [app, "maxillaryCrowding"],
      [app, "mandibularCrowding"],
      [scan, 'title: "Alignment + leveling"'],
    ],
  },
  {
    name: "Class I spacing",
    checks: [
      [app, "maxillaryCrowding"],
      [scan, 'title: "Space closure"'],
      [scan, "powerChain"],
      [scan, "coilSpring"],
    ],
  },
  {
    name: "Symmetric first-premolar extraction",
    checks: [
      [scan, "firstPremolarPair"],
      [scan, 'title: "Planned extractions + space preparation"'],
      [scan, "plannedExtractions"],
      [scan, "closingLoop"],
    ],
  },
  {
    name: "Selected Class II Division 1",
    checks: [
      [app, '"Class II"'],
      [app, "overjet"],
      [scan, 'title: "Interarch correction"'],
      [scan, "elastics"],
    ],
  },
  {
    name: "Selected deep bite",
    checks: [
      [app, "curveOfSpee"],
      [app, "overbite"],
      [scan, '["X", "Y", "Z"]'],
      [scan, 'title: "Alignment + leveling"'],
    ],
  },
  {
    name: "Selected anterior open bite",
    checks: [
      [app, "overbite"],
      [scan, "vertical components, tooth extrusion"],
      [scan, "elasticUpper"],
      [scan, "elasticLower"],
    ],
  },
];

representativeFamilies.forEach((family) => {
  family.checks.forEach(([source, token]) =>
    requireText(source, token, `representative family: ${family.name}`),
  );
});

[
  "Clinical Plan Approval",
  "3D Setup Approval",
  "plannedExtractionIds",
  "Potential collision",
  "Overjet",
  "Overbite",
  "Midline",
].forEach((token) => {
  const source = token === "Clinical Plan Approval" ? app : scan;
  requireText(source, token, "end-to-end clinical gate");
});

if (manifest.start_url !== "/app" || manifest.display !== "standalone") {
  throw new Error("V1 validation failed: PWA manifest start/display mode regressed.");
}
if (manifest.id !== "/app") {
  throw new Error("V1 validation failed: PWA manifest ID regressed.");
}
if (manifest.theme_color !== "#000000") {
  throw new Error("V1 validation failed: final BracketMotion PWA theme color regressed.");
}
const approvedIconVersion = "?v=black-20261128";
const approvedFiles = [
  ["../public/favicon.ico", "../assets/BracketMotion-Icon-Kit/black/favicon.ico"],
  ["../public/icons/bracketmotion-icon.svg", "../assets/BracketMotion-Icon-Kit/black/bracketmotion-black.svg"],
  ["../public/icons/favicon-16.png", "../assets/BracketMotion-Icon-Kit/black/favicon-16x16.png"],
  ["../public/icons/favicon-32.png", "../assets/BracketMotion-Icon-Kit/black/favicon-32x32.png"],
  ["../public/icons/favicon-48.png", "../assets/BracketMotion-Icon-Kit/black/favicon-48x48.png"],
  ["../public/icons/icon-180.png", "../assets/BracketMotion-Icon-Kit/black/app-icon-180x180.png"],
  ["../public/icons/icon-192.png", "../assets/BracketMotion-Icon-Kit/black/app-icon-192x192.png"],
  ["../public/icons/icon-512.png", "../assets/BracketMotion-Icon-Kit/black/app-icon-512x512.png"],
];
for (const [served, approved] of approvedFiles) {
  const actual = fs.readFileSync(new URL(served, import.meta.url));
  const source = fs.readFileSync(new URL(approved, import.meta.url));
  if (!actual.equals(source)) {
    throw new Error(`V1 validation failed: published icon does not match approved black kit (${served}).`);
  }
}
for (const iconPath of [
  "/manifest.webmanifest", "/favicon.ico", "/icons/bracketmotion-icon.svg",
  "/icons/favicon-16.png", "/icons/favicon-32.png", "/icons/icon-180.png",
]) {
  requireText(index, `href="${iconPath}${approvedIconVersion}"`, "current favicon/manifest link");
}
if (serviceWorker.includes('bracketmotion-shell-v3') ||
    !serviceWorker.includes('const CACHE_NAME = "bracketmotion-shell-v4";')) {
  throw new Error("V1 validation failed: stale icon service worker cache.");
}
for (const iconPath of [
  "/manifest.webmanifest", "/favicon.ico", "/icons/bracketmotion-icon.svg",
  "/icons/favicon-16.png", "/icons/favicon-32.png", "/icons/favicon-48.png",
  "/icons/icon-180.png", "/icons/icon-192.png", "/icons/icon-512.png",
]) {
  requireText(serviceWorker, `"${iconPath}${approvedIconVersion}"`, "versioned cached icon");
}
for (const icon of manifest.icons) {
  if (!icon.src.endsWith(approvedIconVersion)) {
    throw new Error(`V1 validation failed: stale manifest icon URL (${icon.src}).`);
  }
}
requireText(finalBrandMark, "BracketMotion black standalone mark", "final BracketMotion brand mark");
if (finalBrandMark.includes("#6d4cf5")) {
  throw new Error("V1 validation failed: temporary purple favicon artwork is still active.");
}
requireText(app, "NavigatorWithInstall", "modern browser install API");
requireText(app, "beforeinstallprompt", "legacy browser install fallback");
requireText(app, "installAvailable", "live install readiness state");
requireText(app, "Preparing install…", "install dialog pending action");
requireText(app, "Install BracketMotion", "install dialog primary action");
if (app.includes('<img src="/icons/bracketmotion-icon.svg"')) {
  throw new Error("V1 validation failed: favicon artwork must not be inserted into visible BracketMotion wordmarks.");
}
if (app.includes("Open web app")) {
  throw new Error("V1 validation failed: install fallback must not imitate installation by navigating to the web app.");
}
if (!manifest.icons?.some((icon) => icon.sizes === "192x192")) {
  throw new Error("V1 validation failed: 192x192 PWA icon missing.");
}
if (!manifest.icons?.some((icon) => icon.sizes === "512x512")) {
  throw new Error("V1 validation failed: 512x512 PWA icon missing.");
}
requireText(serviceWorker, 'fetch("/app"', "first-install app-shell cache");
requireText(serviceWorker, 'url.pathname.startsWith("/assets/")', "static asset cache");
if (serviceWorker.includes("supabase.co")) {
  throw new Error("V1 validation failed: service worker must not cache Supabase patient traffic.");
}

console.log(
  `BracketMotion V1 validation passed: ${representativeFamilies.length}/6 representative family profiles, ${clinicalRecordInputs.length} clinical record inputs, balanced workflow cards, five-photo Diagnosis gate, approved icon assets, approval gates, AI photo contract, ceph groups, and PWA invariants.`,
);
