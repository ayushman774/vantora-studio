import { useState, type FormEvent } from "react";
import type { KeyframeInput, KeyframeScope } from "./animationKeyframesApi";
import { proposeAnimationPlan, type AnimationPlan, type VisualLayer } from "./visualLayersApi";

const transformFields = [
  { key: "position_x", label: "X position (px)", min: -10000, max: 10000 },
  { key: "position_y", label: "Y position (px)", min: -10000, max: 10000 },
  { key: "scale", label: "Scale", max: 10 },
  { key: "rotation", label: "Rotation (degrees)", min: -3600, max: 3600 },
  { key: "opacity", label: "Opacity (0–1)", min: 0, max: 1 },
] as const;

type Props = {
  scope: KeyframeScope;
  layer: VisualLayer;
  holdFrames: number;
  playhead: number;
  busy: boolean;
};

export default function AnimationPlanner({ scope, layer, holdFrames, playhead, busy }: Props) {
  const [instruction, setInstruction] = useState("");
  const [start, setStart] = useState<string | null>(null);
  const [plan, setPlan] = useState<AnimationPlan | null>(null);
  const [pending, setPending] = useState(false);
  const [approved, setApproved] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const latestStart = Math.max(0, holdFrames - 2);
  const startValue = start ?? String(Math.min(playhead, latestStart));

  function resetReview() {
    setPlan(null);
    setApproved(false);
    setError("");
    setStatus("");
  }

  async function generate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending || busy || holdFrames < 2 || !instruction.trim()) return;
    resetReview();
    setPending(true);
    const offset = Number(startValue);
    setStart(String(offset));
    try {
      setPlan(await proposeAnimationPlan(scope, layer.id, instruction.trim(), offset));
      setStatus("Proposal ready for review.");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not generate a proposal.");
    } finally {
      setPending(false);
    }
  }

  function review(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!plan || busy || approved) return;
    const data = new FormData(event.currentTarget);
    const points = plan.keyframes.map((point, index) => {
      const edited = { ...point };
      for (const { key } of transformFields) edited[key] = Number(data.get(index + "-" + key));
      edited.frame_offset = Number(data.get(index + "-frame"));
      edited.easing = data.get(index + "-easing") as KeyframeInput["easing"];
      return edited;
    });
    if (points.some((point, index) => point.scale <= 0 ||
      (index > 0 && point.frame_offset <= points[index - 1].frame_offset))) {
      setError("Scale must be greater than zero and frame offsets must increase.");
      setStatus("");
      return;
    }
    setPlan({ ...plan, keyframes: points });
    setApproved(true);
    setError("");
    setStatus("Proposal approved. Saved keyframes are unchanged.");
  }

  return <section className="ak-panel vl-motion-presets vl-animation-planner" aria-label="Animation planner">
    <div className="ak-section-head"><h3>Animation planner</h3></div>
    <p className="vl-note">Plan fades and holds for <strong>{layer.name}</strong> with the deterministic planner.</p>
    {holdFrames < 2 && <p className="vl-note">This storyboard frame needs at least two frames to plan animation.</p>}
    <form className="vl-planner-form" onSubmit={event => void generate(event)}>
      <label>Instruction
        <textarea required maxLength={1000} rows={3} value={instruction} disabled={pending || busy}
          placeholder="Fade out for 8 frames, then hold for 4 frames"
          onChange={event => { setInstruction(event.target.value); resetReview(); }} />
      </label>
      <label>Start frame
        <input required type="number" min={0} max={latestStart} step={1}
          value={startValue} disabled={pending || busy}
          onChange={event => { setStart(event.target.value); resetReview(); }} />
      </label>
      <button className="primary-action" disabled={pending || busy || holdFrames < 2 || !instruction.trim()}>
        {pending ? "Generating…" : "Generate proposal"}
      </button>
    </form>
    {error && <div className="project-error" role="alert">{error}</div>}
    <div className="vl-note" role="status">{status || (pending ? "Generating proposal…" : "")}</div>
    {plan && <form className="vl-planner-form" onSubmit={review}>
      <h4>Proposed keyframes</h4>
      <p className="vl-note">Review the frame offsets, transforms, and interpolation before approving.</p>
      {plan.keyframes.map((point, index) =>
        <fieldset key={index} disabled={approved || busy} className="vl-planner-fields">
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
        {approved
          ? <button type="button" className="secondary-action" disabled={busy}
              onClick={() => { setApproved(false); setStatus("Proposal reopened for editing."); }}>Edit proposal</button>
          : <button type="submit" className="primary-action" disabled={busy}>Approve proposal</button>}
        <button type="button" className="secondary-action" disabled={busy}
          onClick={() => { resetReview(); setStatus("Proposal discarded."); }}>Reject proposal</button>
      </div>
    </form>}
  </section>;
}
