import { useState } from "react";
import ClinicalViewer from "./ClinicalViewer";
import UiSelect from "./UiSelect";
import {
  permanentFdi, type PhotoMatchState, type PhotoToothOffset,
} from "./photoMatch";

type PhotoReference = { key: string; title: string; previewUrl: string };

export default function PhotoMatchWorkspace({
  fit,
  photos,
  loading,
  error,
  mode,
  onPrepare,
  onStartReference,
  onFitChange,
  onApprovalChange,
}: {
  fit: PhotoMatchState | null;
  photos: PhotoReference[];
  loading: boolean;
  error: string;
  mode: "setup" | "stages";
  onPrepare: () => void;
  onStartReference: () => void;
  onFitChange: (next: PhotoMatchState) => void;
  onApprovalChange: (approved: boolean) => void;
}) {
  const [selectedFdi, setSelectedFdi] = useState<string | null>(null);
  const [reviewConfirmed, setReviewConfirmed] = useState(false);
  const [confirmReplacement, setConfirmReplacement] = useState(false);
  const isStages = mode === "stages";
  const selectedObservation = fit?.observations.find((item) => item.fdi === selectedFdi);
  const isAbsent = selectedFdi ? fit?.absent.includes(selectedFdi) : false;
  const hasManualFit = Boolean(fit && (Object.keys(fit.offsets).length || fit.absent.length));
  const canApprove = Boolean(fit && (fit.source === "five_intraoral_photos" || hasManualFit));

  const changeFit = (next: PhotoMatchState) => {
    onFitChange({ ...next, approved: false });
    setReviewConfirmed(false);
  };

  const changeTooth = (fdi: string, edit: PhotoToothOffset) => {
    if (!fit || isStages || fit.absent.includes(fdi)) return;
    changeFit({
      ...fit,
      offsets: { ...fit.offsets, [fdi]: edit },
    });
  };

  const changeAbsence = () => {
    if (!fit || !selectedFdi || isStages) return;
    changeFit({
      ...fit,
      absent: fit.absent.includes(selectedFdi)
        ? fit.absent.filter((fdi) => fdi !== selectedFdi)
        : [...fit.absent, selectedFdi],
    });
  };

  return (
    <div className="photo-match">
      <header className="photo-match__header">
        <div>
          <h2>{isStages ? "Illustrative model" : "Photo-guided 3D match"}</h2>
          <p>Generic dental reference · approximate arrangement · clinician review required</p>
        </div>
        <div className="photo-match__header-actions">
          {!isStages && (
            <button type="button" className="app-primary-action" disabled={loading}
              aria-busy={loading} onClick={fit ? () => setConfirmReplacement(true) : onPrepare}>
              {loading ? "Matching photographs…" : fit ? "Regenerate 3D match" : "Prepare 3D match"}
            </button>
          )}
          {fit && <span className={fit.approved ? "photo-match__state is-approved" : "photo-match__state"}>
            {fit.approved ? "Fit approved" : "Draft fit"}
          </span>}
        </div>
      </header>
      {confirmReplacement && !isStages && fit && (
        <div className="photo-match__replace" role="group" aria-label="Regenerate photo match">
          <div>
            <strong>Replace the current 3D fit?</strong>
            <p>Generating a new draft replaces tooth adjustments and withdraws the existing fit approval.</p>
          </div>
          <button type="button" className="app-quiet-button"
            onClick={() => setConfirmReplacement(false)}>Cancel</button>
          <button type="button" className="app-primary-action" disabled={loading}
            onClick={() => { setConfirmReplacement(false); setReviewConfirmed(false); onPrepare(); }}>
            Replace fit
          </button>
        </div>
      )}
      {error && !isStages && <div className="case-photo-error" role="alert">{error}</div>}
      {!fit ? (
        <div className="photo-match__initial">
          <strong>Five views ready for 3D matching</strong>
          <p>Prepare an illustrative arrangement using the existing clinical photographs. You will be able to correct each visible tooth before approval.</p>
          <button className="app-quiet-button" type="button" disabled={loading}
            onClick={onStartReference}>Start from unmodified reference</button>
        </div>
      ) : (
        <div className="photo-match__main">
          <div className="photo-match__model">
            <ClinicalViewer photoFit={fit}
              selectedFdi={selectedFdi}
              onSelectFdi={setSelectedFdi}
              readOnly={isStages}
              onPhotoToothEdit={isStages ? undefined : changeTooth} />
          </div>
          <aside className="photo-match__panel" aria-label="3D fit review">
            <div className="photo-match__panel-heading">
              <strong>Tooth fit</strong>
              <span>FDI</span>
            </div>
            <label className="photo-match__field">
              <span>Tooth</span>
              <UiSelect ariaLabel="Choose a tooth for model correction"
                options={["Choose tooth", ...permanentFdi]}
                value={selectedFdi || "Choose tooth"}
                onChange={(value) => setSelectedFdi(value === "Choose tooth" ? null : value)} />
            </label>
            {selectedFdi && (
              <div className="photo-match__selected">
                <strong>FDI {selectedFdi}</strong>
                <p>{selectedObservation
                  ? `${selectedObservation.appearance.replaceAll("_", " ")} · ${selectedObservation.note}`
                  : "No individual photo observation. Check this tooth against the reference views."}</p>
                {!isStages && (
                  <button className="app-quiet-button" type="button" onClick={changeAbsence}>
                    {isAbsent ? "Restore tooth" : "Mark tooth absent"}
                  </button>
                )}
              </div>
            )}
            <div className="photo-match__arch">
              <div><span>Upper arch</span><strong>{fit.upperArch}</strong></div>
              <div><span>Lower arch</span><strong>{fit.lowerArch}</strong></div>
            </div>
            <div className="photo-match__observations">
              <strong>Photographic observations</strong>
              {fit.source === "unmodified_reference" && (
                <p>Unmodified reference only. No photographic observations were generated.</p>
              )}
              {fit.observations.length ? (
                <ul>
                  {fit.observations.map((item) => (
                    <li key={item.fdi}>
                      <button type="button" onClick={() => setSelectedFdi(item.fdi)}
                        className={selectedFdi === item.fdi ? "is-selected" : ""}>
                        {item.fdi}
                      </button>
                      <span>{item.appearance.replaceAll("_", " ")} {item.confidence !== "clear" ? "· uncertain" : ""}</span>
                    </li>
                  ))}
                </ul>
              ) : <p>No individual differences identified reliably. Check the reference anatomy manually.</p>}
            </div>
            {!isStages && (
              <div className="photo-match__approval">
                <label>
                  <input type="checkbox" checked={reviewConfirmed}
                    onChange={(event) => setReviewConfirmed(event.target.checked)} />
                  <span>I reviewed the illustrative fit against the five photographs.</span>
                </label>
                <button className="app-primary-action" type="button"
                  disabled={!canApprove || !reviewConfirmed || fit.approved || loading}
                  onClick={() => { onApprovalChange(true); setReviewConfirmed(false); }}>
                  {fit.approved ? "Fit approved" : "Approve 3D fit"}
                </button>
              </div>
            )}
            {isStages && <p className="photo-match__notice">
              Photo-fit geometry is illustrative. Predictive mechanics are not available for this model.
            </p>}
          </aside>
        </div>
      )}
      <details className="photo-match__photos">
        <summary>Reference photographs · {photos.length} of 5 views</summary>
        <div className="photo-match__photo-grid">
          {photos.map((photo) => (
            <figure key={photo.key}>
              <img src={photo.previewUrl} alt={photo.title} />
              <figcaption>{photo.title}</figcaption>
            </figure>
          ))}
        </div>
      </details>
      <p className="photo-match__disclosure">
        Photo-guided approximation only. This is not an intraoral scan, digital impression, exact tooth geometry, root representation or treatment prediction.
        {" "}Reference anatomy: BodyParts3D / DBCLS · CC BY-SA 2.1 JP · adapted by OrganUI.
      </p>
    </div>
  );
}
