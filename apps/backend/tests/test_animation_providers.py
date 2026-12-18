import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Thread

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.services.animation_planning import PlannedKeyframe, PlanningContext
from app.services.animation_providers import (
    InvalidProviderPlan,
    ProviderUnavailable,
    build_animation_planner,
)


@pytest.fixture
def model_endpoint():
    requests = []
    reply = {"status": 200, "body": b"", "headers": {}}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((self.path, self.headers.get("Authorization"), body))
            if gate := reply.get("gate"):
                gate.wait(timeout=2)
                return
            self.send_response(reply["status"])
            for name, value in reply["headers"].items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(reply["body"])

        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/chat/completions", requests, reply
    finally:
        server.shutdown()
        server.server_close()
        worker.join()


def context():
    return PlanningContext(
        layer_id="private-layer",
        hold_frames=24,
        initial=PlannedKeyframe(frame_offset=2, position_x=-12),
    )


def endpoint_settings(url, **overrides):
    return Settings(
        animation_provider="chat-completions",
        animation_provider_url=url,
        animation_provider_model="fixture-model",
        **overrides,
    )


def complete_points():
    return [
        context().initial.model_dump(),
        {**context().initial.model_dump(), "frame_offset": 8, "position_x": 100},
    ]


def response_body(points):
    return json.dumps({"choices": [{"message": {"content": json.dumps({"keyframes": points})}}]}).encode()


def test_model_provider_uses_http_and_preserves_server_context(model_endpoint):
    url, requests, reply = model_endpoint
    reply["body"] = response_body(complete_points())
    planner = build_animation_planner(endpoint_settings(url, animation_provider_api_key="fixture-token"))

    plan = planner("move right", context())

    assert plan.source == "model"
    assert plan.context == context()
    assert plan.keyframes[-1].position_x == 100
    path, authorization, body = requests[0]
    assert path == "/chat/completions"
    assert authorization == "Bearer fixture-token"
    assert body["model"] == "fixture-model"
    assert body["response_format"] == {"type": "json_object"}
    assert json.loads(body["messages"][1]["content"]) == {
        "instruction": "move right",
        "hold_frames": 24,
        "initial": context().initial.model_dump(),
    }
    assert "private-layer" not in json.dumps(body)


@pytest.mark.parametrize("invalid_point", [
    {"frame_offset": 24}, {"frame_offset": 2}, {"frame_offset": "8"},
    {"opacity": 1.5}, {"scale": 0}, {"easing": "step"}, {"layer_id": "other"},
])
def test_model_proposals_use_strict_plan_validation(model_endpoint, invalid_point):
    url, _, reply = model_endpoint
    points = complete_points()
    points[-1].update(invalid_point)
    reply["body"] = response_body(points)
    with pytest.raises(InvalidProviderPlan):
        build_animation_planner(endpoint_settings(url))("move right", context())


def test_missing_fields_and_oversized_responses_are_rejected(model_endpoint):
    url, _, reply = model_endpoint
    planner = build_animation_planner(endpoint_settings(url))
    for raw in (response_body([{"frame_offset": 2}, {"frame_offset": 8}]), b" " * 65537):
        reply["body"] = raw
        with pytest.raises(InvalidProviderPlan):
            planner("move right", context())


def test_fallback_is_opt_in_and_preserves_source(model_endpoint):
    url, _, reply = model_endpoint
    reply["status"] = 503
    regular = build_animation_planner(endpoint_settings(url))
    fallback = build_animation_planner(endpoint_settings(url, animation_provider_fallback=True))
    with pytest.raises(ProviderUnavailable):
        regular("hold for 1 frame", context())
    assert fallback("hold for 1 frame", context()).source == "deterministic"
    with pytest.raises(ProviderUnavailable):
        fallback("move right", context())


def test_provider_does_not_follow_redirects(model_endpoint):
    url, requests, reply = model_endpoint
    reply.update(status=307, headers={"Location": url.replace("/chat/completions", "/other")})
    with pytest.raises(ProviderUnavailable):
        build_animation_planner(endpoint_settings(url))("move right", context())
    assert [path for path, _, _ in requests] == ["/chat/completions"]


def test_provider_honors_timeout(model_endpoint):
    url, _, reply = model_endpoint
    gate = reply["gate"] = Event()
    try:
        with pytest.raises(ProviderUnavailable) as error:
            build_animation_planner(endpoint_settings(url, animation_provider_timeout=0.1))("move right", context())
        assert isinstance(error.value.__cause__, TimeoutError)
    finally:
        gate.set()


@pytest.mark.parametrize("url", ["http://remote.example/chat", "https://user:password@remote.example/chat"])
def test_provider_rejects_insecure_urls(url):
    with pytest.raises(ValidationError, match="HTTPS animation provider"):
        endpoint_settings(url)


def test_invalid_configuration_does_not_display_api_key():
    with pytest.raises(ValidationError) as error:
        endpoint_settings("http://remote.example/chat", animation_provider_api_key="sensitive-test-token")
    assert "sensitive-test-token" not in str(error.value)
