"""Test-only launcher for an installed Tauri WebView2 app in a disposable Windows runner.

Uses the official Playwright WebView2 CDP setup, not a modified/debug product binary.
https://playwright.dev/python/docs/webview2
Never use this launcher against an existing user installation or profile.
"""
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import urlopen
from urllib.parse import urlsplit


def loopback_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(("127.0.0.1", 0))
        return server.getsockname()[1]


def get_window_handle(pid):
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    windows = []

    @callback_type
    def enumerate_windows(hwnd, _):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and user32.IsWindowVisible(hwnd):
            title = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, title, len(title))
            if title.value == "Vantora Studio":
                windows.append(hwnd)
        return True

    user32.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
    user32.EnumWindows(enumerate_windows, 0)
    assert len(windows) == 1, f"Expected one visible Vantora window for launched PID; got {len(windows)}"
    return windows[0]


def resize_native(pid, page):
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    hwnd = get_window_handle(pid)
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                     ctypes.c_int, ctypes.c_int, wintypes.UINT]
    before = page.evaluate("[window.innerWidth, window.innerHeight]")
    rect = wintypes.RECT()
    assert user32.GetWindowRect(hwnd, ctypes.byref(rect)), ctypes.get_last_error()
    print(f"Native initial outer bounds: {rect.right-rect.left}x{rect.bottom-rect.top}; webview {before}")
    # Preserve window position and z-order; Tauri min-width governs actual bounds.
    assert user32.SetWindowPos(hwnd, None, 0, 0, 918, 682, 0x0002 | 0x0004 | 0x0010), ctypes.get_last_error()
    page.wait_for_function("before => innerWidth < before[0] && innerHeight < before[1]", arg=before)
    assert user32.GetWindowRect(hwnd, ctypes.byref(rect)), ctypes.get_last_error()
    current = page.evaluate("[window.innerWidth, window.innerHeight]")
    print(f"Native reduced outer bounds: {rect.right-rect.left}x{rect.bottom-rect.top}; webview {current}")
    assert current[0] > 0 and current[1] > 0


@contextmanager
def launch_installed(pw, exe):
    assert sys.platform == "win32", "Native WebView2 tests require Windows"
    assert os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted", "Use only a hosted disposable CI runner"
    runner_temp = Path(os.environ["RUNNER_TEMP"]).resolve()
    exe = exe.resolve()
    assert exe.name.casefold() == "vantora-studio.exe" and exe.is_file()
    assert runner_temp in exe.parents and exe.parent.name in {"vantora-upgrade-install", "vantora-clean-install"}, "Expected disposable CI installer target"
    # The environment is applied only to the explicitly launched disposable process.
    port = loopback_port()
    with tempfile.TemporaryDirectory(prefix="vantora-native-test-", dir=runner_temp, ignore_cleanup_errors=True) as profile:
        env = {**os.environ,
               "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS": f"--remote-debugging-port={port} --remote-debugging-address=127.0.0.1",
               "WEBVIEW2_USER_DATA_FOLDER": profile}
        process = subprocess.Popen([str(exe)], cwd=exe.parent, env=env)
        browser = None
        try:
            deadline = time.monotonic() + 45
            endpoint = f"http://127.0.0.1:{port}"
            while time.monotonic() < deadline:
                assert process.poll() is None, f"Installed executable exited: {process.returncode}"
                try:
                    with urlopen(endpoint + "/json/version", timeout=1) as response:
                        if response.status == 200:
                            break
                except (URLError, TimeoutError):
                    pass
                time.sleep(0.25)
            else:
                raise RuntimeError("Installed WebView2 did not expose its isolated test CDP endpoint")
            browser = pw.chromium.connect_over_cdp(endpoint, timeout=15000)
            deadline = time.monotonic() + 15
            page = None
            while time.monotonic() < deadline:
                for context in browser.contexts:
                    for candidate in context.pages:
                        if urlsplit(candidate.url).hostname == "tauri.localhost":
                            page = candidate
                            break
                    if page:
                        break
                if page:
                    break
                time.sleep(0.2)
            assert page is not None, "Expected a bundled Tauri webview, not external browser content"
            assert process.poll() is None
            page.get_by_role("button", name="Open projects", exact=True).wait_for(timeout=15000)
            assert get_window_handle(process.pid)
            print(f"Verified installed application window and bundled origin: {page.url}", flush=True)
            yield browser, page, process.pid
        finally:
            try:
                if browser:
                    browser.close()
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=10)
