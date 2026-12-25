"""Exercise the real installed Windows desktop using supported UI Automation.

Run on a disposable hosted Windows runner with the copied, migrated test fixture.
No CDP/debugger, application build changes, browser policy overrides or real data.
The UI must initiate all writes; HTTP is used only to assert backend readbacks.
"""
import argparse
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.request import urlopen


def until(predicate, explanation, timeout=20):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(0.2)
    raise AssertionError(explanation)


def api(path):
    with urlopen("http://127.0.0.1:8000" + path, timeout=5) as response:
        assert response.status == 200, (path, response.status)
        return json.load(response)


def slim(rows):
    return [{k: v for k, v in row.items() if k not in ("created_at", "updated_at")} for row in rows]


def window_handle(pid):
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    windows = []

    @callback_type
    def visit(hwnd, _):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and user32.IsWindowVisible(hwnd):
            title = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, title, len(title))
            if title.value == "Vantora Studio":
                windows.append(hwnd)
        return True

    user32.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
    user32.EnumWindows(visit, 0)
    assert len(windows) <= 1, "Unexpected duplicate application windows"
    return windows[0] if windows else None


class DesktopUI:
    def __init__(self, hwnd, evidence, prefix):
        from pywinauto import Desktop
        self.hwnd = hwnd
        self.window = Desktop(backend="uia").window(handle=hwnd).wrapper_object()
        self.evidence = evidence
        self.prefix = prefix

    def dump(self, name):
        controls = []
        for x in self.window.descendants():
            i = x.element_info
            controls.append({"type": i.control_type, "name": i.name, "id": i.automation_id})
        (self.evidence / f"{self.prefix}-{name}-controls.json").write_text(
            json.dumps(controls, indent=2, ensure_ascii=False), encoding="utf-8")

    def screenshot(self, name):
        from pywinauto import Desktop
        image = Desktop(backend="win32").window(handle=self.hwnd).wrapper_object().capture_as_image()
        assert image is not None and image.width > 100 and image.height > 100, "No native window image"
        # Reject blank, inaccessible interactive desktops instead of marking them verified.
        assert any(low != high for low, high in image.convert("RGB").getextrema()), "Blank native screenshot"
        image.save(self.evidence / f"{self.prefix}-{name}.png")

    def find(self, name, types=(), *, scope=None, automation_id=None, count=1, index=0):
        pattern = re.compile(name, re.IGNORECASE) if isinstance(name, str) else name
        def search():
            container = scope() if scope else self.window
            candidates = container.descendants(control_type=types[0]) if len(types) == 1 else container.descendants()
            if types:
                candidates = [x for x in candidates if x.element_info.control_type in types]
            if automation_id:
                exact = [x for x in candidates if x.element_info.automation_id == automation_id]
                if exact:
                    candidates = exact
                else:
                    candidates = [x for x in candidates if pattern.fullmatch(x.element_info.name or "")]
            else:
                candidates = [x for x in candidates if pattern.fullmatch(x.element_info.name or "")]
            if len(candidates) != count:
                return None
            return candidates[index]
        return until(search, f"Expected {count} UIA elements matching {name} ({types}, id={automation_id})")

    def button(self, name, *, scope=None):
        return self.find(re.escape(name), ("Button",), scope=scope)

    def click(self, name, *, scope=None):
        def enabled():
            candidate = self.button(name, scope=scope)
            return candidate if candidate.is_enabled() else None
        el = until(enabled, f"Disabled UI control: {name}")
        el.click()  # UIA InvokePattern, including accessible off-screen elements.

    def group(self, name):
        return self.find(re.escape(name), ("Group", "Pane", "Custom"))

    def text(self, name):
        return self.find(re.escape(name), ("Text", "Group", "Header", "Custom"))

    def field(self, name, *, scope=None, automation_id=None, count=1, index=0):
        # Chromium may expose HTML number inputs as Spinner or Edit controls;
        # use exact accessible labels or the product's existing HTML id.
        return self.find(name, ("Edit", "Spinner"), scope=scope, automation_id=automation_id,
                         count=count, index=index)

    def fill(self, name, value, **kw):
        from pywinauto.keyboard import send_keys
        el = self.field(name, **kw)
        assert el.is_enabled(), f"Disabled input {name}"
        el.set_focus()
        send_keys("^a", pause=0.01)
        send_keys(str(value), with_spaces=True, pause=0.01)
        # React change handlers are driven by actual input, not by direct data writes.
        self.assert_value(name, str(value), **kw)
        send_keys("{TAB}", pause=0.01)

    def assert_value(self, name, value, **kw):
        def matches():
            el = self.field(name, **kw)
            try:
                current = el.iface_value.CurrentValue
            except Exception:
                current = el.iface_range_value.CurrentValue
            try:
                return float(current) == float(value)
            except (ValueError, TypeError):
                return str(current) == str(value)
        until(matches, f"UIA field {name} did not retain {value}")

    def slider(self, name, value, *, scope=None, automation_id=None):
        el = self.find(name, ("Slider",), scope=scope, automation_id=automation_id)
        el.set_focus()
        from pywinauto.keyboard import send_keys
        send_keys("{HOME}", pause=0.01)
        if value:
            send_keys(f"{{RIGHT {value}}}", pause=0.01)
        until(lambda: abs(float(el.iface_range_value.CurrentValue) - value) < 0.001,
              f"Slider {name} did not reach {value}")

    def resize(self):
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                         ctypes.c_int, ctypes.c_int, wintypes.UINT]
        def size():
            rect = wintypes.RECT()
            assert user32.GetWindowRect(self.hwnd, ctypes.byref(rect))
            return (rect.right - rect.left, rect.bottom - rect.top)
        before = size()
        assert user32.SetWindowPos(self.hwnd, None, 0, 0, 918, 682, 0x0002 | 0x0004 | 0x0010)
        after = until(lambda: size() if size()[0] < before[0] and size()[1] < before[1] else None,
                      "Native window did not actually shrink")
        print(f"Native outer bounds {before} -> {after}", flush=True)


@contextmanager
def launch(exe, evidence, prefix):
    # CI runs in a freshly provisioned runner. Neither persistent profile policy
    # nor WebView2 debugging arguments are used.
    process = subprocess.Popen([str(exe)], cwd=exe.parent)
    ui = None
    try:
        def ready():
            assert process.poll() is None, f"Installed executable exited: {process.returncode}"
            return window_handle(process.pid)
        hwnd = until(ready, "No visible installed Vantora Studio window was created", timeout=35)
        ui = DesktopUI(hwnd, evidence, prefix)
        ui.window.set_focus()
        ui.button("Open projects")
        ui.screenshot("00-launch")
        ui.dump("00-launch")
        print(f"PASS installed window launched, process {process.pid}, native UI tree accessible", flush=True)
        yield ui
    except Exception:
        if ui:
            for action in (ui.screenshot, ui.dump):
                try:
                    action("failure")
                except Exception as exc:
                    print(f"Diagnostic unavailable: {exc}", flush=True)
        raise
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)


def storyboard(ui):
    for name in ("Open projects", "Open project", "Seasons & Episodes", "Scenes & Shots", "Storyboard"):
        ui.click(name)
    ui.button("Animate")


def layers(ui):
    ui.click("Layers")
    ui.click("QA layer Layer 0 · Visible")
    ui.text("Layer keyframes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--screenshots", type=Path, required=True)
    args = parser.parse_args()
    assert sys.platform == "win32" and os.environ.get("GITHUB_ACTIONS") == "true"
    assert os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
    temp = Path(os.environ["RUNNER_TEMP"]).resolve()
    exe, evidence = args.native_exe.resolve(), args.screenshots.resolve()
    assert temp in exe.parents and exe.parent.name == "vantora-upgrade-install" and exe.name == "vantora-studio.exe"
    assert temp in evidence.parents and exe.is_file()
    assert Path(os.environ["STUDIO_DATA_ROOT"]).resolve() == temp / "vantora-native-fixture"
    evidence.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))["api"]
    frame = next(k for k in manifest if "/layers/" not in k and k.endswith("/keyframes"))
    layer = next(k for k in manifest if "/layers/" in k and k.endswith("/keyframes"))
    project = api("/api/v1/projects")
    assert project == manifest["/api/v1/projects"] and len(project) == 1 and project[0]["name"] == "QA upgrade project"
    assert api(frame) == manifest[frame] and api(layer) == manifest[layer]

    with launch(exe, evidence, "first") as ui:
        storyboard(ui)
        saved = api(frame)
        ui.click("Animate")
        ui.click("Edit keyframe 0")
        ui.fill(r"Position X\s*px", 0, automation_id="ak-x")
        ui.fill(r"Position Y\s*px", 75, automation_id="ak-y")
        ui.slider(r"Opacity.*", 0, automation_id="ak-opacity")
        ui.screenshot("01-frame-edit")
        ui.click("Save keyframe")
        changed = until(lambda: api(frame) if api(frame)[0]["position_y"] == 75 else None, "Frame edit not persisted")
        assert changed[0]["id"] == saved[0]["id"] and changed[0]["created_at"] == saved[0]["created_at"]
        assert changed[0]["position_x"] == 0 and changed[0]["opacity"] == 0 and changed[1] == saved[1]
        ui.click("Edit keyframe 0")
        ui.fill(r"Position X\s*px", 123, automation_id="ak-x")
        ui.click("Cancel")
        assert api(frame) == changed
        print("PASS legacy frame edit and cancel through installed window", flush=True)
        ui.click("Storyboard")
        layers(ui)
        # Use the layer keyframe list's explicit Edit action, as a user can.
        # The timeline marker was outside the hosted runner's window bounds;
        # InvokePattern on the list button exercises the same real editor
        # without requiring an off-screen physical mouse click.
        # VisualLayerEditor renders the sorted API points with one Edit each.
        editor = ui.find("Edit", ("Button",), scope=lambda: ui.group("Layer inspector"),
                         count=2, index=0)
        assert editor.is_enabled()
        editor.click()
        ui.assert_value(r"Timeline frame\s*frame", 0, automation_id="vl-keyframe-frame_offset")
        ui.fill(r"Position X\s*px", 0, automation_id="vl-keyframe-position_x")
        ui.fill(r"Position Y\s*px", 35, automation_id="vl-keyframe-position_y")
        ui.fill(r"Opacity\s*0[–-]1", 0.5, automation_id="vl-keyframe-opacity")
        ui.screenshot("02-layer-edit")
        ui.click("Save keyframe")
        current = until(lambda: api(layer) if api(layer)[0]["position_y"] == 35 else None, "Layer edit not persisted")
        before = manifest[layer]
        assert current[0]["id"] == before[0]["id"] and current[0]["created_at"] == before[0]["created_at"]
        assert current[0]["position_x"] == 0 and current[0]["opacity"] == 0.5 and current[1] == before[1]
        print("PASS layer keyframe edit through installed window", flush=True)
        ui.click("Open animation planner")
        planner_region = ui.group("Animation planner")
        planner = lambda: planner_region
        ui.fill("Instruction", "move right by 120 pixels for 12 frames, then hold for 1.25 seconds", scope=planner)
        ui.fill("Start frame", 0, scope=planner)
        ui.click("Generate proposal", scope=planner)
        ui.text("Proposed keyframes")
        assert api(layer) == current
        ui.fill(r"X position \(px\)", 175, scope=planner, count=3, index=1)
        ui.click("Play preview", scope=planner)
        ui.click("Pause preview", scope=planner)
        # The native slider was visible at frame 0 after Home, but the
        # synthetic repeated RIGHT sequence did not advance it. Scrub using
        # the preferred UIA RangeValue user-accessibility action instead, and
        # verify both its value and the rendered React label (not just UIA).
        # This is a real control interaction, not DOM or database mutation.
        scrubber = ui.find(r"Preview frame.*", ("Slider",), scope=planner)
        minimum = float(scrubber.iface_range_value.CurrentMinimum)
        maximum = float(scrubber.iface_range_value.CurrentMaximum)
        assert (minimum, maximum) == (0, 42)
        scrubber.iface_range_value.SetValue(10.0)
        until(lambda: float(ui.find(r"Preview frame.*", ("Slider",), scope=planner)
                            .iface_range_value.CurrentValue) == 10,
              "Native preview slider did not reach frame 10")
        ui.find(r"Preview frame 10 / 42", ("Slider",), scope=planner)
        print("PASS native preview UI reports frame 10 / 42 after range action", flush=True)
        ui.screenshot("03-preview")
        assert api(layer) == current
        ui.click("Approve proposal", scope=planner)
        ui.button("Apply proposal", scope=planner)
        assert api(layer) == current
        ui.click("Apply proposal", scope=planner)
        ui.button("Keep saved keyframes", scope=planner)
        ui.screenshot("04-conflict")
        ui.click("Keep saved keyframes", scope=planner)
        assert api(layer) == current
        ui.click("Apply proposal", scope=planner)
        ui.click("Replace and apply", scope=planner)
        applied = until(lambda: api(layer) if len(api(layer)) == 4 else None, "Confirmed proposal not persisted")
        assert [p["frame_offset"] for p in applied] == [0, 12, 42, 47]
        assert applied[0]["id"] == current[0]["id"] and applied[1]["position_x"] == 175 and applied[-1] == current[-1]
        ui.click("Undo animation")
        until(lambda: slim(api(layer)) == slim(current), "Undo failed to restore reviewed state")
        assert api(layer)[-1] == current[-1]
        ui.click("Redo animation")
        until(lambda: slim(api(layer)) == slim(applied), "Redo failed to restore reviewed state")
        assert api(layer)[-1] == current[-1]
        print("PASS preview, draft edit, read-only approval, conflict cancel/replace, apply, undo and redo", flush=True)

    # Close and start the *installed* application again instead of reading only
    # the already-loaded state. The backend reopens the persisted fixture.
    with launch(exe, evidence, "restart") as ui:
        storyboard(ui)
        ui.click("Animate")
        ui.click("Edit keyframe 0")
        ui.assert_value(r"Position X\s*px", 0, automation_id="ak-x")
        ui.assert_value(r"Position Y\s*px", 75, automation_id="ak-y")
        slider = ui.find(r"Opacity.*", ("Slider",), automation_id="ak-opacity")
        assert float(slider.iface_range_value.CurrentValue) == 0
        ui.resize()
        ui.screenshot("05-minimum-frame")
        ui.click("Storyboard")
        layers(ui)
        assert slim(api(layer)) == slim(applied) and api(layer)[-1] == current[-1]
        ui.screenshot("06-minimum-layer")
        print("PASS installed application restart, native resize and persisted data", flush=True)


    with launch(exe, evidence, "director") as ui:
        scene_path = next(k for k in manifest if k.endswith("/scenes"))
        original_scenes = api(scene_path)
        shots_path = scene_path + "/" + original_scenes[0]["id"] + "/shots"
        original_shots = api(shots_path)
        for name in ("Open projects", "Open project", "Seasons & Episodes", "Scenes & Shots", "Director"):
            ui.click(name)
        ui.click("Generate proposal")
        ui.fill("Story or scene brief", "Close-up. Hold for 2 seconds. Mina opens the door.")
        ui.click("Generate proposal")
        ui.assert_value("Shot title", "Opening shot")
        assert not ui.button("Apply approved proposal").is_enabled()
        ui.fill("Shot title", "Director approved shot")
        ui.fill(r"Duration \(frames\)", 49)
        checkbox = ui.find(r"I approve these scene and shot additions\.", ("CheckBox",))
        checkbox.toggle()
        assert ui.button("Apply approved proposal").is_enabled()
        ui.resize()
        ui.screenshot("07-director-approval")
        ui.click("Apply approved proposal")
        saved = until(lambda: api(shots_path) if len(api(shots_path)) == len(original_shots)+1 else None,
                      "Director approval did not persist")
        assert saved[:-1] == original_shots
        assert saved[-1]["title"] == "Director approved shot" and saved[-1]["duration_frames"] == 49
        until(lambda: ui.find("Storyboard", ("Button",), count=2, index=1), "Director-created shot unavailable")
        ui.find("Storyboard", ("Button",), count=2, index=1).click()
        direction = ui.find(r"Shot direction.*49 planned frames", ("Button",))
        direction.click()
        ui.find(r"Framing: Close-up.*", ("Text",))
        ui.screenshot("08-director-storyboard")
        assert api(scene_path) == original_scenes
        assert api(shots_path) == saved
        print("PASS installed Director edited approval, original records, minimum viewport and storyboard direction", flush=True)


if __name__ == "__main__":
    main()
