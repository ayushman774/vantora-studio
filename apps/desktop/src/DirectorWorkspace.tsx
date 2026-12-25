import { useEffect, useRef, useState, type FormEvent } from "react";
import { ArrowLeft, Clapperboard } from "lucide-react";
import { generateDirectorProposal, type DirectorProposal, type DirectorScope } from "./directorApi";
import type { Scene } from "./sceneTypes";

type Props = {
  scope: DirectorScope;
  episodeTitle: string;
  scenes: Scene[];
  selectedSceneId: string | null;
  onBack: () => void;
};

const shotDetails = [
  ["description", "Description"], ["framing", "Framing"], ["camera_movement", "Camera movement"],
  ["character_placement", "Character placement"], ["action", "Action"],
  ["dialogue", "Dialogue"], ["emotion", "Emotional direction"],
] as const;

export default function DirectorWorkspace({ scope, episodeTitle, scenes, selectedSceneId, onBack }: Props) {
  const [brief, setBrief] = useState("");
  const [sceneId, setSceneId] = useState(selectedSceneId ?? "");
  const [proposal, setProposal] = useState<DirectorProposal | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState("");
  const pending = useRef<AbortController | null>(null);
  const briefField = useRef<HTMLTextAreaElement>(null);
  const resultHeading = useRef<HTMLHeadingElement>(null);

  useEffect(() => () => pending.current?.abort(), []);
  useEffect(() => { if (proposal) resultHeading.current?.focus(); }, [proposal]);

  async function generate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending.current) return;
    setError("");
    setNotice("");
    if (!brief.trim()) {
      setError("Enter a story or scene brief.");
      briefField.current?.focus();
      return;
    }
    const controller = new AbortController();
    pending.current = controller;
    setProposal(null);
    setLoading(true);
    try {
      const destination = sceneId ? { mode: "append_shots", scene_id: sceneId } as const : { mode: "new_scene" } as const;
      const result = await generateDirectorProposal(scope, destination, brief.trim(), controller.signal);
      if (!controller.signal.aborted) setProposal(result);
    } catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof Error ? failure.message : "Could not generate a proposal.");
    } finally {
      if (pending.current === controller) {
        pending.current = null;
        setLoading(false);
      }
    }
  }

  function cancelGeneration() {
    pending.current?.abort();
    pending.current = null;
    setLoading(false);
    setNotice("Generation cancelled. Your brief is still here.");
    briefField.current?.focus();
  }

  const destination = proposal?.destination;
  const destinationTitle = destination?.mode === "append_shots"
    ? scenes.find(scene => scene.id === destination.scene_id)?.title
    : proposal?.content.scene?.title;

  return <section className="director-workspace" aria-labelledby="director-heading">
    <div className="project-toolbar">
      <div>
        <button type="button" className="secondary-action" onClick={onBack}><ArrowLeft size={15} /> Scenes &amp; Shots</button>
        <p className="director-episode">{episodeTitle}</p>
        <h2 id="director-heading">Director</h2>
      </div>
    </div>
    <div className="director-layout">
      <form className="project-form director-form" onSubmit={event => void generate(event)}>
        <label>Destination
          <select value={sceneId} disabled={loading} onChange={event => {
            setSceneId(event.target.value);
            setProposal(null);
            setError("");
            setNotice("");
          }}>
            <option value="">Propose a new scene</option>
            {scenes.map(scene => <option key={scene.id} value={scene.id}>Append to Scene {scene.number} · {scene.title}</option>)}
          </select>
        </label>
        <label>Story or scene brief
          <textarea ref={briefField} rows={8} maxLength={10000} readOnly={loading} value={brief}
            placeholder="Describe what happens and how you want the shot to feel."
            onChange={event => { setBrief(event.target.value); setError(""); setNotice(""); }} />
        </label>
        {error && <div className="project-error" role="alert">{error}</div>}
        <div className="projects-actions">
          <button className="primary-action" type="submit" disabled={loading}>Generate proposal</button>
          {loading && <button className="secondary-action" type="button" onClick={cancelGeneration}>Cancel generation</button>}
        </div>
        <div role="status" className="director-status">{loading ? "Generating proposal…" : notice}</div>
      </form>
      <section className="director-review" aria-label="Proposal review" aria-busy={loading}>
        {proposal ? <>
          <div className="director-review-header">
            <div>
              <h3 ref={resultHeading} tabIndex={-1}>Shot proposal</h3>
              <p>{proposal.source === "model" ? "Model draft" : "Local draft"} · {proposal.content.shots.length} {proposal.content.shots.length === 1 ? "shot" : "shots"}</p>
            </div>
            <button className="secondary-action" type="button" onClick={() => {
              setProposal(null);
              setNotice("Proposal discarded.");
              briefField.current?.focus();
            }}>Discard proposal</button>
          </div>
          <p>{proposal.destination.mode === "append_shots" ? "Append to" : "New scene"} · {destinationTitle}</p>
          {proposal.content.scene && <div className="director-scene">
            {[proposal.content.scene.location, proposal.content.scene.time_of_day].filter(Boolean).join(" · ")}
            {proposal.content.scene.description && <p>{proposal.content.scene.description}</p>}
          </div>}
          <ol className="director-shot-list">
            {proposal.content.shots.map((shot, index) => <li key={index}>
              <h4>{shot.title} <span>{shot.duration_frames} frames</span></h4>
              <dl>{shotDetails.map(([field, label]) => shot[field] && <div key={field}><dt>{label}</dt><dd>{shot[field]}</dd></div>)}</dl>
            </li>)}
          </ol>
          <p className="director-status">Preview only. Your scenes and shots are unchanged.</p>
        </> : <div className="director-empty"><Clapperboard size={26} aria-hidden="true" /><h3>Shot proposal</h3><p>Generate a draft to review the shot order, camera, timing, and performance notes.</p></div>}
      </section>
    </div>
  </section>;
}
