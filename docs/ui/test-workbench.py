"""Offline desktop/mobile review regression. Requires playwright and Chromium."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent
HTML=ROOT/'ui-workbench.html'
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':1366,'height':1000}, accept_downloads=True)
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto(HTML.as_uri())
    assert page.locator('#tree button').count()==266
    assert page.locator('#packages p').count()==12
    page.locator('#search').fill('06.02.10')
    page.locator('#tree button').click()
    page.locator('#notes').fill('Use plain dot scale')
    page.locator('#action').select_option('Redesign')
    page.locator('#showPage').click()
    assert page.locator('#screen h2').inner_text()=='Equalizer'
    assert page.locator('.eq input').count()==10
    page.locator('.eq input').first.fill('6')
    page.get_by_role('button',name='Reset bands').click()
    assert page.locator('.eq input').first.input_value()=='0'
    page.get_by_role('button',name='HOME',exact=True).click()
    page.get_by_role('button',name='Play',exact=True).click()
    assert page.get_by_role('button',name='Pause',exact=True).count()==1
    page.get_by_role('button',name='Next',exact=True).click()
    assert page.locator('.track').inner_text()=='Glass Horizon'
    page.get_by_role('button',name='DEVICE',exact=True).click()
    page.get_by_role('button',name='Support & update').click()
    page.get_by_role('button',name='Firmware update').click()
    page.get_by_role('button',name='Local update').click()
    page.get_by_role('button',name='Cancel',exact=True).click()
    assert page.locator('#screen h2').inner_text()=='Firmware update'
    page.get_by_role('button',name='APPS',exact=True).click()
    page.get_by_role('button',name='Store').click()
    page.get_by_role('button',name='DOT Home').click()
    page.get_by_role('button',name='Simulate install confirmation').click()
    assert 'Installed' in page.locator('#screen').inner_text()
    with page.expect_download() as e: page.locator('#export').click()
    payload=json.loads(Path(e.value.path()).read_text())
    assert payload['changes']['06.02.10']['notes']=='Use plain dot scale'
    page.reload()
    page.locator('#search').fill('06.02.10')
    page.locator('#tree button').click()
    assert page.locator('#notes').input_value()=='Use plain dot scale'
    with TemporaryDirectory() as tmp:
        f=Path(tmp)/'old.json'
        f.write_text(json.dumps({'schema':'m6-fw104-map-1','changes':{'01':{'action':'Keep','notes':'Old format'}}}))
        page.locator('#file').set_input_files(f)
        page.wait_for_function("document.querySelector('#notes').value === 'Old format'")
        f.write_text(json.dumps({'schema':'m6-fw104-map-1','changes':{'bad-id':{'action':'Keep'}}}))
        page.locator('#file').set_input_files(f)
        page.wait_for_function("document.querySelector('#saveStatus').textContent.includes('Import rejected')")
    for width in [360,480,1280]:
        page.set_viewport_size({'width':width,'height':880})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        assert page.locator('#screen').bounding_box()['width']<=width
    page.set_viewport_size({'width':1366,'height':1000})
    page.locator('#resetPreview').click()
    page.screenshot(path='/tmp/dot-workbench-preview.png',full_page=True)
    assert not errors,errors
    browser.close()
print('PASS: 266 nodes, EQ, navigation, playback, updater, store, feedback export/import, persistence, responsive widths and no page errors.')
