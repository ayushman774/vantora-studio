export type DirectorScope = { project_id: string; season_id: string; episode_id: string };
export type DirectorDestination = { mode: "new_scene" } | { mode: "append_shots"; scene_id: string };
type DirectorShot = {
  title: string;
  description: string;
  framing: string;
  camera_movement: string;
  character_placement: string;
  action: string;
  dialogue: string;
  emotion: string;
  duration_frames: number;
};
export type DirectorProposal = {
  scope: DirectorScope;
  destination: DirectorDestination;
  destination_revision: string;
  source: "deterministic" | "model";
  content: {
    scene: { title: string; description: string; location: string; time_of_day: string } | null;
    shots: DirectorShot[];
  };
};

export async function generateDirectorProposal(
  scope: DirectorScope, destination: DirectorDestination, brief: string, signal: AbortSignal,
): Promise<DirectorProposal> {
  let response: Response;
  try {
    response = await fetch("http://127.0.0.1:8000/api/v1/director/proposals", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ scope, destination, brief }),
      signal,
    });
  } catch (error) {
    if (signal.aborted) throw error;
    throw new Error("Local backend unavailable. Start FastAPI and try again.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === "string" ? body.detail : "Could not generate a proposal. Check the brief and try again.");
  }
  return response.json();
}
export async function applyDirectorProposal(proposal: DirectorProposal, idempotencyKey: string): Promise<{scene_id: string; shot_ids: string[]}> {
  const { source: _source, ...reviewed } = proposal;
  const response = await fetch("http://127.0.0.1:8000/api/v1/director/apply", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ...reviewed, approved: true, idempotency_key: idempotencyKey }),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === "string" ? body.detail : "Could not save the reviewed proposal. Check the shot fields and retry.");
  }
  return response.json();
}
