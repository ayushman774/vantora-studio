"""Exercise production Vite output with a real local backend and disposable project.

Seed the dedicated fixture with upgrade_data.py first. This is Chromium coverage,
not a substitute for the installed Windows Tauri acceptance test.
"""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--manifest", type=Path, required=True)
parser.add_argument("--screenshots", type=Path, required=True)
parser.add_argument("--browser-config", type=Path, help="Optional local Chromium executable and args JSON")
args = parser.parse_args()
root = args.screenshots.resolve()
root.mkdir(parents=True, exist_ok=True)
config = json.loads(args.browser_config.read_text()) if args.browser_config else {"path": None, "args": []}
manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
# Fail fast rather than modifying unrelated project data.
assert len(manifest["api"]["/api/v1/projects"]) == 1
assert manifest["api"]["/api/v1/projects"][0]["name"] == "QA upgrade project"
frame_keys=next(k for k in manifest['api'] if '/layers/' not in k and k.endswith('/keyframes'))
layer_keys=next(k for k in manifest['api'] if '/layers/' in k and k.endswith('/keyframes'))
api='http://127.0.0.1:8000'

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=config['path'], args=config['args'], headless=True)
    page=browser.new_page(viewport={'width':1320,'height':820})
    page.set_default_timeout(15000)
    errors=[]; page.on('pageerror', lambda e: errors.append(str(e)))
    def btn(name,scope=page): return scope.get_by_role('button',name=name,exact=True)
    def data(path):
        response=page.request.get(api+path)
        assert response.ok, response.text()
        return response.json()
    def screenshot(name): page.screenshot(path=str(root/(name+'.png')),full_page=True)
    def open_storyboard():
        page.goto('http://127.0.0.1:1420')
        btn('Open projects').click(); btn('Open project').click(); btn('Seasons & Episodes').click(); btn('Scenes & Shots').click(); btn('Storyboard').click()
        expect(page.get_by_role('heading',name='QA frame',exact=True)).to_be_visible()
    def slim(rows):return [{k:v for k,v in p.items() if k not in ('created_at','updated_at')} for p in rows]
    assert data("/api/v1/projects") == manifest["api"]["/api/v1/projects"], "Expected only the seeded fixture project"
    assert data(frame_keys) == manifest["api"][frame_keys]
    assert data(layer_keys) == manifest["api"][layer_keys]
    open_storyboard()
    saved=data(frame_keys)
    btn('Animate').click(); btn('Edit keyframe 0').click()
    page.locator('#ak-x').fill('0'); page.locator('#ak-y').fill('75')
    page.locator('#ak-opacity').fill('0')
    screenshot('01-frame-inspector')
    with page.expect_response(lambda r: r.request.method=='PATCH' and '/keyframes/' in r.url) as patch:
        btn('Save keyframe').click()
    assert patch.value.status==200, patch.value.text()
    expect(page.get_by_role('heading',name='Transform inspector')).to_be_visible()
    changed=data(frame_keys)
    assert changed[0]['id']==saved[0]['id'] and changed[0]['created_at']==saved[0]['created_at']
    assert changed[0]['position_x']==0 and changed[0]['position_y']==75 and changed[0]['opacity']==0 and changed[1]==saved[1]
    btn('Edit keyframe 0').click(); page.locator('#ak-x').fill('123'); btn('Cancel').click()
    assert data(frame_keys)==changed
    print('PASS legacy Animate edit, zero/opacity, identity, unrelated frame and cancel',flush=True)
    btn('Storyboard').click(); btn('Layers').click(); page.get_by_role('region',name='Visual layer stack').get_by_role('button',name='QA layer Layer 0 · Visible').click()
    expect(page.get_by_role('heading',name='Layer keyframes')).to_be_visible()
    layer_before=data(layer_keys)
    section=page.locator('.vl-keyframe-panel')
    section.locator('article').filter(has_text='Frame 0').get_by_role('button',name='Edit').click()
    page.locator('#vl-keyframe-position_x').fill('0'); page.locator('#vl-keyframe-position_y').fill('35'); page.locator('#vl-keyframe-opacity').fill('0.5')
    screenshot('02-layer-inspector')
    with page.expect_response(lambda r:r.request.method=='PATCH' and '/layers/' in r.url and '/keyframes/' in r.url) as patch:
        btn('Save keyframe',section).click()
    assert patch.value.status==200,patch.value.text()
    expect(section.get_by_role('button',name='Save keyframe')).to_have_count(0)
    layer_saved=data(layer_keys)
    assert layer_saved[0]['id']==layer_before[0]['id'] and layer_saved[0]['created_at']==layer_before[0]['created_at']
    assert layer_saved[0]['position_x']==0 and layer_saved[0]['position_y']==35 and layer_saved[0]['opacity']==0.5 and layer_saved[1]==layer_before[1]
    print('PASS saved visual-layer transform edit and unrelated frame preserved',flush=True)
    planner=page.get_by_role('region',name='Animation planner')
    planner.get_by_label('Instruction').fill('move right by 120 pixels for 12 frames, then hold for 0.5 seconds')
    planner.get_by_label('Start frame').fill('0')
    btn('Generate proposal',planner).click()
    expect(planner.get_by_text('Generated by the built-in rules.')).to_be_visible()
    expect(planner.get_by_role('heading',name='Proposed keyframes')).to_be_visible()
    assert data(layer_keys)==layer_saved
    planner.locator('input[name="1-position_x"]').fill('175')
    # Explicit preview, scrub, and confirm that none changes persisted rows.
    btn('Play preview',planner).click(); expect(btn('Pause preview',planner)).to_be_visible(); btn('Pause preview',planner).click()
    planner.get_by_role('slider').fill('10')
    expect(planner.get_by_role('slider')).to_have_value('10')
    screenshot('03-proposal-preview')
    assert data(layer_keys)==layer_saved
    btn('Approve proposal',planner).click(); expect(btn('Apply proposal',planner)).to_be_visible()
    assert data(layer_keys)==layer_saved
    btn('Apply proposal',planner).click(); expect(planner.get_by_role('heading',name='Replace saved keyframes?')).to_be_visible()
    screenshot('04-conflict-review')
    btn('Keep saved keyframes',planner).click(); assert data(layer_keys)==layer_saved
    btn('Apply proposal',planner).click(); expect(btn('Replace and apply',planner)).to_be_visible()
    btn('Replace and apply',planner).click(); expect(planner.get_by_text('Saved 3 proposed keyframes.')).to_be_visible()
    applied=data(layer_keys)
    assert [p['frame_offset'] for p in applied]==[0,12,24,47] and applied[0]['id']==layer_saved[0]['id'] and applied[1]['position_x']==175 and applied[-1]==layer_saved[-1]
    btn('Undo animation').click(); expect(btn('Redo animation')).to_be_enabled()
    assert slim(data(layer_keys))==slim(layer_saved) and data(layer_keys)[-1]==layer_saved[-1]
    btn('Redo animation').click(); expect(btn('Undo animation')).to_be_enabled()
    assert slim(data(layer_keys))==slim(applied) and data(layer_keys)[-1]==layer_saved[-1]
    print('PASS preview, edited proposal, read-only approval, conflict cancellation, atomic apply, undo, redo',flush=True)
    open_storyboard(); btn('Animate').click(); btn('Edit keyframe 0').click(); expect(page.locator('#ak-x')).to_have_value('0'); expect(page.locator('#ak-y')).to_have_value('75'); expect(page.locator('#ak-opacity')).to_have_value('0')
    page.set_viewport_size({'width':918,'height':682}); screenshot('05-minimum-legacy')
    btn('Storyboard').click(); btn('Layers').click(); page.get_by_role('region',name='Visual layer stack').get_by_role('button',name='QA layer Layer 0 · Visible').click(); expect(page.get_by_role('heading',name='Layer keyframes')).to_be_visible()
    assert slim(data(layer_keys))==slim(applied)
    screenshot('06-minimum-layer')
    # Director workflow uses the same real backend and original fixture.
    scene_path = next(k for k in manifest["api"] if k.endswith("/scenes"))
    old_scenes = data(scene_path)
    old_shots_path = scene_path + "/" + old_scenes[0]["id"] + "/shots"
    old_shots = data(old_shots_path)
    page.goto("http://127.0.0.1:1420")
    for name in ("Open projects", "Open project", "Seasons & Episodes", "Scenes & Shots", "Director"):
        btn(name).click()
    btn("Generate proposal").click()
    expect(page.get_by_role("alert")).to_have_text("Enter a story or scene brief.")
    brief = page.get_by_label("Story or scene brief")
    brief.fill("Close-up. Hold for 2 seconds.\nAction: Mina opens the door.\nDialogue: Mina: Hello.")
    pending = []
    route_pattern = "**/api/v1/director/proposals"
    page.route(route_pattern, lambda route: pending.append(route))
    btn("Generate proposal").click()
    expect(btn("Cancel generation")).to_be_visible()
    btn("Cancel generation").click()
    expect(page.locator(".director-form").get_by_role("status")).to_contain_text("Generation cancelled")
    assert data(old_shots_path) == old_shots
    page.unroute(route_pattern)
    for route in pending:
        try:
            route.abort()
        except Exception:
            pass
    btn("Generate proposal").click()
    expect(page.get_by_label("Shot title")).to_have_value("Opening shot")
    expect(btn("Apply approved proposal")).to_be_disabled()
    page.get_by_label("Shot title").fill("Director append")
    page.get_by_role("checkbox", name="I approve these scene and shot additions.").check()
    page.get_by_label("Duration (frames)").fill("49")
    expect(btn("Apply approved proposal")).to_be_disabled()
    page.get_by_role("checkbox", name="I approve these scene and shot additions.").check()
    screenshot("07-director-review-minimum")
    btn("Apply approved proposal").click()
    expect(page.get_by_text("Director append", exact=True)).to_be_visible()
    appended = data(old_shots_path)
    assert appended[:-1] == old_shots and appended[-1]["duration_frames"] == 49
    page.locator(".cinematic-episode-row").filter(has_text="Director append").get_by_role("button", name="Storyboard").click()
    page.locator(".storyboard-shot-direction summary").click()
    expect(page.locator(".storyboard-shot-direction")).to_contain_text("49 planned frames")
    expect(page.locator(".storyboard-shot-direction")).to_contain_text("Dialogue: Mina: Hello.")
    screenshot("08-director-storyboard")
    btn("Back to shots").click()
    btn("Director").click()
    page.get_by_label("Destination").select_option("")
    page.get_by_label("Story or scene brief").fill("An empty hallway.")
    btn("Generate proposal").click()
    expect(page.get_by_label("Shot title")).to_have_value("Opening shot")
    page.get_by_label("Scene title", exact=True).fill("Director new scene")
    page.get_by_role("checkbox", name="I approve these scene and shot additions.").check()
    btn("Apply approved proposal").click()
    expect(page.get_by_role("heading",name="Director new scene")).to_be_visible()
    new_scenes = data(scene_path)
    assert new_scenes[:-1] == old_scenes and new_scenes[-1]["title"] == "Director new scene"
    assert data(old_shots_path) == appended
    assert slim(data(layer_keys)) == slim(applied)
    print("PASS Director cancellation, review edit, explicit approval, append, new scene, and storyboard direction", flush=True)
    assert not errors,errors
    print('PASS reload persistence, 1320x820 and 918x682 rendered screenshots, zero uncaught JS errors',flush=True)
    browser.close()
