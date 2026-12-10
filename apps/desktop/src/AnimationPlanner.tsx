import { useEffect, useRef, useState, type FormEvent } from "react";
import type { KeyframeInput, KeyframeScope } from "./animationKeyframesApi";
import { interpolateKeyframes } from "./animationInterpolation";
import { assetImageUrl } from "./assetsApi";
import { listLayerKeyframes } from "./layerKeyframesApi";
import { proposeAnimationPlan, type AnimationPlan, type PlanRange, type SavedPlanPoint, type VisualLayer } from "./visualLayersApi";

const PREVIEW_FPS = 24;

const transformFields = [
  { key: "position_x", label: "X position (px)", min: -10000, max: 10000 },
  { key: "position_y", label: "Y position (px)", min: -10000, max: 10000 },
  { key: "scale", label: "Scale", max: 10 },
  { key: "rotation", label: "Rotation (degrees)", min: -3600, max: 3600 },
  { key: "opacity", label: "Opacity (0–1)", min: 0, max: 1 },
] as const;

type Props = {
  id: string;
  scope: KeyframeScope;
  layer: VisualLayer;
  holdFrames: number;
  playhead: number;
  busy: boolean;
  onApply: (range: PlanRange, expected: SavedPlanPoint[], proposal: KeyframeInput[]) => Promise<void>;
};

export default function AnimationPlanner({ id, scope, layer, holdFrames, playhead, busy, onApply }: Props) {
  const [instruction, setInstruction] = useState("");
  const [start, setStart] = useState<string | null>(null);
  const [plan, setPlan] = useState<AnimationPlan | null>(null);
  const [pending, setPending] = useState(false);
  const [approved, setApproved] = useState(false);
  const [applying, setApplying] = useState(false);
  const [conflicts, setConflicts] = useState<SavedPlanPoint[]>([]);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [previewPoints, setPreviewPoints] = useState<KeyframeInput[] | null>(null);
  const [previewFrame, setPreviewFrame] = useState<number | null>(null);
  const [playFrom, setPlayFrom] = useState<number | null>(null);
  const latestStart = Math.max(0, holdFrames - 2);
  const startValue = start ?? String(Math.min(playhead, latestStart));
  const reviewHeading = useRef<HTMLHeadingElement>(null);
  const feedback = useRef<HTMLDivElement>(null);
  const hasProposal = plan !== null;
  const locked = pending || applying || busy;
  const conflictHeading = useRef<HTMLHeadingElement>(null);
  const previewStart = previewPoints?.[0].frame_offset ?? 0;
  const previewEnd = previewPoints?.[previewPoints.length - 1].frame_offset ?? 0;
  const frame = Math.min(previewEnd, Math.max(previewStart, previewFrame ?? previewStart));
  const motion = previewPoints ? interpolateKeyframes(previewPoints, frame) : null;

  useEffect(() => {
    if (playFrom === null) return;
    const started = performance.now();
    let request: number;
    const advance = (now: number) => {
      const elapsedFrames = Math.floor(Math.max(0, now - started) * PREVIEW_FPS / 1000);
      const next = Math.min(previewEnd, playFrom + elapsedFrames);
      setPreviewFrame(next);
      if (next === previewEnd) setPlayFrom(null);
      else request = requestAnimationFrame(advance);
    };
    request = requestAnimationFrame(advance);
    return () => cancelAnimationFrame(request);
  }, [playFrom, previewEnd]);

  useEffect(() => {
    if (hasProposal) reviewHeading.current?.focus();
  }, [hasProposal]);

  useEffect(() => {
    if (conflicts.length) conflictHeading.current?.focus();
  }, [conflicts]);

  useEffect(() => {
    if (error) feedback.current?.focus();
  }, [error]);

  function resetReview() {
    setPlan(null);
    setPreviewPoints(null);
    setPreviewFrame(null);
    setPlayFrom(null);
    setApproved(false);
    setConflicts([]);
    setError("");
    setStatus("");
  }

  async function generate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (locked || holdFrames < 2 || !instruction.trim()) return;
    resetReview();
    setPending(true);
    const offset = Number(startValue);
    setStart(String(offset));
    try {
      const proposal = await proposeAnimationPlan(scope, layer.id, instruction.trim(), offset);
      setPlan(proposal);
      setPreviewPoints(proposal.keyframes);
      setStatus("Proposal ready for review.");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not generate a proposal.");
    } finally {
      setPending(false);
    }
  }

  function readEdits(form: HTMLFormElement, proposal: AnimationPlan) {
    const data = new FormData(form);
    return proposal.keyframes.map((point, index) => {
      const edited = { ...point };
      for (const { key } of transformFields) edited[key] = Number(data.get(index + "-" + key));
      edited.frame_offset = Number(data.get(index + "-frame"));
      edited.easing = data.get(index + "-easing") as KeyframeInput["easing"];
      return edited;
    });
  }

  function validOrder(points: KeyframeInput[]) {
    return points.every((point, index) => point.scale > 0 &&
      (index === 0 || point.frame_offset > points[index - 1].frame_offset));
  }

  function updatePreview(event: FormEvent<HTMLFormElement>) {
    if (!plan || approved) return;
    const form = event.currentTarget;
    setPlayFrom(null);
    const points = readEdits(form, plan);
    setPreviewPoints(!form.querySelector(":invalid") && validOrder(points) ? points : null);
  }

  function review(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!plan || busy || approved) return;
    const points = readEdits(event.currentTarget, plan);
    if (!validOrder(points)) {
      setError("Scale must be greater than zero and frame offsets must increase.");
      setStatus("");
      return;
    }
    setPlan({ ...plan, keyframes: points });
    setPreviewPoints(points);
    setApproved(true);
    setError("");
    setStatus("Proposal approved. Saved keyframes are unchanged.");
  }

  function useExample() {
    const offset = Math.min(playhead, latestStart);
    const duration = Math.min(8, holdFrames - 1 - offset);
    setStart(String(offset));
    setInstruction(`Fade out for ${duration} ${duration === 1 ? "frame" : "frames"}`);
    resetReview();
  }

  async function apply(confirmReplacement: boolean) {
    if (!plan || !approved || locked) return;
    setPlayFrom(null);
    setApplying(true);
    setError("");
    setStatus("");
    const range = {
      start_frame: plan.keyframes[0].frame_offset,
      end_frame: plan.keyframes[plan.keyframes.length - 1].frame_offset,
    };
    try {
      if (!confirmReplacement) {
        const existing = (await listLayerKeyframes(scope, layer.id))
          .filter(point => point.frame_offset >= range.start_frame && point.frame_offset <= range.end_frame)
          .map(({ visual_layer_id, created_at, updated_at, ...point }) => point);
        if (existing.length) {
          setConflicts(existing);
          return;
        }
      }
      await onApply(range, confirmReplacement ? conflicts : [], plan.keyframes);
      resetReview();
      setStatus(`Saved ${plan.keyframes.length} proposed keyframes.`);
    } catch (cause) {
      setConflicts([]);
      setError(cause instanceof Error ? cause.message : "Could not apply the proposal.");
    } finally {
      setApplying(false);
    }
  }

  function togglePreview() {
    if (playFrom !== null) {
      setPlayFrom(null);
      return;
    }
    const startFrame = frame === previewEnd ? previewStart : frame;
    setPreviewFrame(startFrame);
    setPlayFrom(startFrame);
  }

  return <section id={id} tabIndex={-1} className="ak-panel vl-motion-presets vl-animation-planner" aria-label="Animation planner">
    <div className="ak-section-head"><h3>Animation planner</h3></div>
    <p className="vl-note">Generate an animation proposal for <strong>{layer.name}</strong>.</p>
    {holdFrames < 2 && <p className="vl-note">This storyboard frame needs at least two frames to plan animation.</p>}
    <form className="vl-planner-form" onSubmit={event => void generate(event)}>
      <label>Instruction
        <textarea required maxLength={1000} rows={3} value={instruction} disabled={locked}
          aria-describedby={id + "-syntax"}
          onChange={event => { setInstruction(event.target.value); resetReview(); }} />
      </label>
      <p id={id + "-syntax"} className="vl-note">Try “move right by 120 pixels for 12 frames, then hold for 0.5 seconds.”</p>
      <div className="vl-planner-controls">
        <label>Start frame
          <input required type="number" min={0} max={latestStart} step={1}
            value={startValue} disabled={locked}
            onChange={event => { setStart(event.target.value); resetReview(); }} />
        </label>
        <button type="button" className="secondary-action" disabled={locked || holdFrames < 2}
          onClick={useExample}>Use example</button>
        <button className="primary-action" disabled={locked || holdFrames < 2 || !instruction.trim()}>
          {pending ? "Generating…" : "Generate proposal"}
        </button>
      </div>
    </form>
    {error && <div ref={feedback} tabIndex={-1} className="project-error" role="alert">{error}</div>}
    <div className="vl-note" role="status">{status || (pending ? "Generating proposal…" : applying ? "Checking and saving keyframes…" : "")}</div>
    {plan && <form className="vl-planner-form" onSubmit={review} onChange={updatePreview}>
      <h4 ref={reviewHeading} tabIndex={-1}>Proposed keyframes</h4>
      <p className="vl-note">{plan.source === "model" ? "Generated by the configured model." : "Generated by the built-in rules."}</p>
      <section className="vl-proposal-preview" aria-label="Proposal preview">
        <h4>Preview selected layer</h4>
        {motion ? <>
          <div className="vl-proposal-canvas">
            {layer.visible ? <img alt={layer.name} src={assetImageUrl(scope.projectId, layer.asset_id)}
              draggable={false} style={{
                transform: `translate(${motion.position_x / 19.2}%, ${motion.position_y / 10.8}%) rotate(${motion.rotation}deg) scale(${motion.scale})`,
                opacity: motion.opacity,
              }} /> : <span>Layer hidden</span>}
          </div>
          <div className="vl-proposal-transport">
            <button type="button" className="secondary-action" onClick={togglePreview} disabled={applying}>
              {playFrom === null ? "Play preview" : "Pause preview"}
            </button>
            <label>
              <span>Preview frame <strong>{frame} / {previewEnd}</strong></span>
              <input type="range" min={previewStart} max={previewEnd} step={1} value={frame}
                aria-valuetext={`Frame ${frame} of ${previewEnd}`}
                onChange={event => {
                  event.stopPropagation();
                  setPlayFrom(null);
                  setPreviewFrame(event.target.valueAsNumber);
                }} />
            </label>
          </div>
        </> : <p className="vl-note">Enter valid keyframe values in increasing frame order to preview the edits.</p>}
      </section>
      <p className="vl-note">Review the frame offsets, transforms, and interpolation before approving.</p>
      {plan.keyframes.map((point, index) =>
        <fieldset key={index} disabled={approved || locked} className="vl-planner-fields">
          <legend>Keyframe {index + 1}</legend>
          <label>Frame
            <input name={index + "-frame"} type="number" min={index === 0 ? plan.context.initial.frame_offset : 0}
              max={index === 0 ? plan.context.initial.frame_offset : plan.context.hold_frames - 1}
              step={1} required defaultValue={point.frame_offset} readOnly={index === 0} />
          </label>
          {transformFields.map(({ key, label, ...bounds }) =>
            <label key={key}>{label}
              <input name={index + "-" + key} type="number" step="any" required {...bounds}
                defaultValue={point[key]} />
            </label>)}
          <label>Interpolation
            <select name={index + "-easing"} defaultValue={point.easing}>
              <option value="linear">Linear</option>
              <option value="ease-in">Ease in</option>
              <option value="ease-out">Ease out</option>
              <option value="ease-in-out">Ease in / out</option>
            </select>
          </label>
        </fieldset>)}
      <div className="vl-actions">
        {approved && !conflicts.length && <button type="button" className="primary-action" disabled={locked}
          onClick={() => void apply(false)}>Apply proposal</button>}
        {approved
          ? <button type="button" className="secondary-action" disabled={locked}
              onClick={() => { setApproved(false); setConflicts([]); setStatus("Proposal reopened for editing."); }}>Edit proposal</button>
          : <button type="submit" className="primary-action" disabled={locked}>Approve proposal</button>}
        <button type="button" className="secondary-action" disabled={locked}
          onClick={() => { resetReview(); setStatus("Proposal discarded."); }}>Reject proposal</button>
      </div>
      {conflicts.length > 0 && <section className="vl-planner-conflict" aria-labelledby={id + "-conflicts"}>
        <h4 id={id + "-conflicts"} ref={conflictHeading} tabIndex={-1}>Replace saved keyframes?</h4>
        <p className="vl-note">Applying this proposal will replace {conflicts.length} saved {conflicts.length === 1 ? "keyframe" : "keyframes"} between frames {plan.keyframes[0].frame_offset} and {plan.keyframes[plan.keyframes.length - 1].frame_offset}.</p>
        <div className="vl-actions">
          <button type="button" className="danger-action" disabled={locked}
            onClick={() => void apply(true)}>Replace and apply</button>
          <button type="button" className="secondary-action" disabled={locked}
            onClick={() => { setConflicts([]); setStatus("Saved keyframes kept. Edit the proposal or choose another start frame."); }}>Keep saved keyframes</button>
        </div>
      </section>}
    </form>}
  </section>;
}
