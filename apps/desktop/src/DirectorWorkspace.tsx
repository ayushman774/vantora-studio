import { useEffect, useRef, useState, type FormEvent } from "react";
import { ArrowLeft, Clapperboard } from "lucide-react";
import { applyDirectorProposal, generateDirectorProposal, type DirectorProposal, type DirectorScope } from "./directorApi";
import type { Scene } from "./sceneTypes";

type Props = {
  scope: DirectorScope;
  episodeTitle: string;
  scenes: Scene[];
  selectedSceneId: string | null;
  onBack: () => void;
  onApplied: (sceneId: string) => void;
};

const sceneLabels = { title: "Scene title", description: "Scene description", location: "Location", time_of_day: "Time of day" };

const shotDetails = [
  ["description", "Description"], ["framing", "Framing"], ["camera_movement", "Camera movement"],
  ["character_placement", "Character placement"], ["action", "Action"],
  ["dialogue", "Dialogue"], ["emotion", "Emotional direction"],
] as const;

export default function DirectorWorkspace({ scope, episodeTitle, scenes, selectedSceneId, onBack, onApplied }: Props) {
  const [brief, setBrief] = useState("");
  const [sceneId, setSceneId] = useState(selectedSceneId ?? "");
  const [proposal, setProposal] = useState<DirectorProposal | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [approved, setApproved] = useState(false);
  const [applyError, setApplyError] = useState("");
  const retryKey = useRef("");
  const applying = useRef(false);
  const [notice, setNotice] = useState("");
  const pending = useRef<AbortController | null>(null);
  const briefField = useRef<HTMLTextAreaElement>(null);
  const resultHeading = useRef<HTMLHeadingElement>(null);

  useEffect(() => () => pending.current?.abort(), []);
  const hasProposal = proposal !== null;
  useEffect(() => { if (hasProposal) resultHeading.current?.focus(); }, [hasProposal]);

  async function generate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending.current || applying.current) return;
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
    setApproved(false);
    setApplyError("");
    retryKey.current = crypto.randomUUID();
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

  function editProposal(next: DirectorProposal) {
    setProposal(next);
    setApproved(false);
    setApplyError("");
    retryKey.current = crypto.randomUUID();
  }

  async function apply(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!proposal || !approved || applying.current) return;
    applying.current = true;
    setSaving(true);
    setApplyError("");
    try {
      const result = await applyDirectorProposal(proposal, retryKey.current);
      onApplied(result.scene_id);
    } catch (failure) {
      setApplyError(failure instanceof Error ? failure.message : "Save failed. Retry the same approval.");
    } finally {
      applying.current = false;
      setSaving(false);
    }
  }

  const destination = proposal?.destination;
  const destinationTitle = destination?.mode === "append_shots"
    ? scenes.find(scene => scene.id === destination.scene_id)?.title
    : proposal?.content.scene?.title;

  return <section className="director-workspace" aria-labelledby="director-heading">
    <div className="project-toolbar">
      <div>
        <button type="button" className="secondary-action" onClick={onBack} disabled={saving}><ArrowLeft size={15} /> Scenes &amp; Shots</button>
        <p className="director-episode">{episodeTitle}</p>
        <h2 id="director-heading">Director</h2>
      </div>
    </div>
    <div className="director-layout">
      <form className="project-form director-form" onSubmit={event => void generate(event)}>
        <label>Destination
          <select value={sceneId} disabled={loading || saving} onChange={event => {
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
          <textarea ref={briefField} rows={8} maxLength={10000} readOnly={loading || saving} value={brief}
            placeholder="Describe what happens and how you want the shot to feel."
            onChange={event => { setBrief(event.target.value); setError(""); setNotice(""); }} />
        </label>
        {error && <div className="project-error" role="alert">{error}</div>}
        <div className="projects-actions">
          <button className="primary-action" type="submit" disabled={loading || saving}>Generate proposal</button>
          {loading && <button className="secondary-action" type="button" onClick={cancelGeneration}>Cancel generation</button>}
        </div>
        <div role="status" className="director-status">{loading ? "Generating proposal…" : notice}</div>
      </form>
      <section className="director-review" aria-label="Proposal review" aria-busy={loading || saving}>
        {proposal ? <>
          <div className="director-review-header">
            <div>
              <h3 ref={resultHeading} tabIndex={-1}>Shot proposal</h3>
              <p>{proposal.source === "model" ? "Model draft" : "Local draft"} · {proposal.content.shots.length} {proposal.content.shots.length === 1 ? "shot" : "shots"}</p>
            </div>
            <button className="secondary-action" type="button" disabled={saving} onClick={() => {
              setProposal(null);
              setNotice("Proposal discarded.");
              briefField.current?.focus();
            }}>Discard proposal</button>
          </div>
          <p>{proposal.destination.mode === "append_shots" ? "Append to" : "New scene"} · {destinationTitle}</p>
          <form className="project-form" onSubmit={event => void apply(event)}>
            <fieldset disabled={saving} className="director-edit-fields">
              {proposal.content.scene && <div className="director-scene">
                {(["title", "description", "location", "time_of_day"] as const).map(field => <label key={field}>
                  {sceneLabels[field]}
                  <textarea aria-label={sceneLabels[field]} rows={field === "description" ? 3 : 1} required={field === "title"}
                    maxLength={{title:160, description:10000, location:160, time_of_day:80}[field]}
                    value={proposal.content.scene?.[field] ?? ""}
                    onChange={event => {
                      const scene = proposal.content.scene;
                      if (scene) editProposal({...proposal, content:{...proposal.content, scene:{...scene,[field]:event.target.value}}});
                    }} />
                </label>)}
              </div>}
              <ol className="director-shot-list">
                {proposal.content.shots.map((shot, index) => {
                  const updateShot = (patch: Partial<typeof shot>) => {
                    editProposal({...proposal, content:{...proposal.content, shots:proposal.content.shots.map((item,i)=>i===index?{...item,...patch}:item)}});
                  };
                  return <li key={index}>
                    <label>Shot title<input required maxLength={160} value={shot.title} onChange={event=>updateShot({title:event.target.value})}/></label>
                    <label>Duration (frames)<input required type="number" min={1} max={100000} step={1} value={shot.duration_frames || ""} onChange={event=>updateShot({duration_frames:Number(event.target.value)})}/></label>
                    {shotDetails.map(([field,label])=><label key={field}>{label}
                      <textarea rows={2} maxLength={["description","action","dialogue"].includes(field)?10000:5000} value={shot[field]} onChange={event=>updateShot({[field]:event.target.value})}/>
                    </label>)}
                  </li>;
                })}
              </ol>
              <label className="director-approval"><input type="checkbox" checked={approved} onChange={event=>setApproved(event.target.checked)}/> I approve these scene and shot additions.</label>
              <button className="primary-action" type="submit" disabled={!approved || saving}>{saving ? "Saving�" : "Apply approved proposal"}</button>
            </fieldset>
            {applyError && <div className="project-error" role="alert">{applyError}</div>}
          </form>
        </> : <div className="director-empty"><Clapperboard size={26} aria-hidden="true" /><h3>Shot proposal</h3><p>Generate a draft to review the shot order, camera, timing, and performance notes.</p></div>}
      </section>
    </div>
  </section>;
}
