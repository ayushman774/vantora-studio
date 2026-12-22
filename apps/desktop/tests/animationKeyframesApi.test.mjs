import assert from "node:assert/strict";
import { test } from "node:test";
import { updateKeyframe } from "../src/animationKeyframesApi.ts";
import { updateLayerKeyframe } from "../src/layerKeyframesApi.ts";

const scope = {
  projectId: "p", seasonId: "s", episodeId: "e", sceneId: "c",
  shotId: "h", frameId: "f",
};

test("editing a saved frame keyframe sends only editable fields", async (t) => {
  // The legacy editor uses a saved response as its form state and removes
  // the ID before saving. The API intentionally forbids server-owned fields.
  const saved = {
    id: "k", storyboard_frame_id: "f", frame_offset: 0,
    position_x: 10, position_y: 0, scale: 1, rotation: 0,
    opacity: 0, easing: "linear",
    created_at: "2026-12-22T00:00:00Z", updated_at: "2026-12-22T00:00:00Z",
  };
  const { id, ...draft } = { ...saved, position_x: 25 };
  const fetchMock = t.mock.method(globalThis, "fetch", async () =>
    new Response(JSON.stringify({ ...saved, position_x: 25 }), { status: 200 }));
  const updated = await updateKeyframe(scope, id, draft);
  assert.equal(updated.position_x, 25);
  assert.equal(fetchMock.mock.callCount(), 1);
  const [url, options] = fetchMock.mock.calls[0].arguments;
  assert.match(url, /storyboard-frames\/f\/keyframes\/k$/);
  assert.equal(options.method, "PATCH");
  assert.deepEqual(JSON.parse(options.body), {
    frame_offset: 0, position_x: 25, position_y: 0, scale: 1,
    rotation: 0, opacity: 0, easing: "linear",
  });
});

test("partial updates keep explicitly supplied zero values and omit absent fields", async (t) => {
  t.mock.method(globalThis, "fetch", async (_url, options) => {
    assert.deepEqual(JSON.parse(options.body), { position_x: 0, opacity: 0 });
    return new Response(JSON.stringify({ id: "k", position_x: 0, opacity: 0 }), { status: 200 });
  });
  const updated = await updateKeyframe(scope, "k", { position_x: 0, opacity: 0 });
  assert.equal(updated.opacity, 0);
});

test("editing a saved visual layer keyframe sends only editable fields", async (t) => {
  const saved = {
    id: "k", visual_layer_id: "layer", frame_offset: 0,
    position_x: 10, position_y: 0, scale: 1, rotation: 0,
    opacity: 0, easing: "linear",
    created_at: "2026-12-22T00:00:00Z", updated_at: "2026-12-22T00:00:00Z",
  };
  const { id, ...draft } = { ...saved, position_x: 25 };
  const fetchMock = t.mock.method(globalThis, "fetch", async () =>
    new Response(JSON.stringify({ ...saved, position_x: 25 }), { status: 200 }));
  const updated = await updateLayerKeyframe(scope, "layer", id, draft);
  assert.equal(updated.position_x, 25);
  assert.equal(fetchMock.mock.callCount(), 1);
  const [url, options] = fetchMock.mock.calls[0].arguments;
  assert.match(url, /storyboard-frames\/f\/layers\/layer\/keyframes\/k$/);
  assert.equal(options.method, "PATCH");
  assert.deepEqual(JSON.parse(options.body), {
    frame_offset: 0, position_x: 25, position_y: 0, scale: 1,
    rotation: 0, opacity: 0, easing: "linear",
  });
});

test("layer partial updates preserve zero values and omit absent fields", async (t) => {
  const fetchMock = t.mock.method(globalThis, "fetch", async () =>
    new Response(JSON.stringify({ id: "k", frame_offset: 0, position_x: 0, opacity: 0 }), { status: 200 }));
  const updated = await updateLayerKeyframe(scope, "layer", "k", { frame_offset: 0, position_x: 0, opacity: 0 });
  assert.equal(updated.opacity, 0);
  assert.deepEqual(JSON.parse(fetchMock.mock.calls[0].arguments[1].body), {
    frame_offset: 0, position_x: 0, opacity: 0,
  });
});
