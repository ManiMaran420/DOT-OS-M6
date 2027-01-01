"""Offline desktop/mobile review regression. Requires playwright and Chromium."""
import json
import base64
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
    original=json.loads((ROOT/'ui-data.json').read_text())
    assert len(original['nodes'])==266 and len(original['proposal_nodes'])==42
    assert page.locator('#tree button').count()==308
    page.wait_for_function("document.querySelector('#screen').dataset.mode === 'inspect'")
    play_button=page.locator('#screen').get_by_role('button',name='Play',exact=True)
    play_button.click()
    assert '05.04.02' in page.locator('#selected').inner_text()
    assert play_button.is_visible(), 'inspect mode must not toggle playback'
    assert page.locator('#tree button[aria-current=true]').get_attribute('data-id')=='05.04.02'
    png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jX1sAAAAASUVORK5CYII=')
    gif=base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7')
    page.locator('#assetRole').select_option('icon')
    page.locator('#assetFile').set_input_files({'name':'play.png','mimeType':'image/png','buffer':png})
    page.wait_for_function("document.querySelector('[data-role=icon] img') !== null")
    assert page.locator('#screen button[data-ui-id="05.04.02"] .attached-icon').count()==1
    page.locator('#assetRole').select_option('style')
    page.locator('#assetFile').set_input_files({'name':'style.png','mimeType':'image/png','buffer':png})
    page.wait_for_function("document.querySelector('[data-role=style] img') !== null")
    page.locator('#screen .hero-clock').click()
    assert 'U1.01.01' in page.locator('#selected').inner_text()
    page.locator('#assetRole').select_option('visual')
    page.locator('#assetFile').set_input_files({'name':'clock.gif','mimeType':'image/gif','buffer':gif})
    page.wait_for_function("document.querySelector('.hero-clock .attached-visual') !== null")
    assert page.locator('[data-role=visual] img').count()==1
    page.locator('#assetFile').set_input_files({'name':'invalid.svg','mimeType':'image/svg+xml','buffer':b'<svg onload="alert(1)"/>'})
    page.wait_for_function("document.querySelector('#assetStatus').textContent.includes('Upload rejected')")
    page.locator('#testMode').click()
    assert page.locator('#screen').get_attribute('data-mode')=='test'
    assert page.locator('#packages p').count()==12
    page.locator('#search').fill('06.02.10')
    page.locator('#tree button').click()
    page.locator('#notes').fill('Use plain dot scale')
    page.locator('#action').select_option('Redesign')
    page.locator('#showPage').click()
    assert page.locator('#screen h2').inner_text()=='Equalizer'
    assert page.locator('.eq input').count()==10
    page.locator('.eq input').first.fill('6')
    page.locator('#screen').get_by_role('button',name='Reset bands').click()
    assert page.locator('.eq input').first.input_value()=='0'
    page.locator('#screen').get_by_role('button',name='HOME',exact=True).click()
    page.locator('#screen').get_by_role('button',name='Play',exact=True).click()
    assert page.locator('#screen').get_by_role('button',name='Pause',exact=True).count()==1
    page.locator('#screen').get_by_role('button',name='Next',exact=True).click()
    assert page.locator('.track').inner_text()=='Glass Horizon'
    page.locator('#screen').get_by_role('button',name='APPS',exact=True).click()
    page.locator('#screen').get_by_role('button',name='Device',exact=True).click()
    page.locator('#screen').get_by_role('button',name='Support & update').click()
    page.locator('#screen').get_by_role('button',name='Firmware update').click()
    page.locator('#screen').get_by_role('button',name='Local update').click()
    page.locator('#screen').get_by_role('button',name='Cancel').click()
    assert page.locator('#screen h2').inner_text()=='Firmware update'
    page.locator('#screen').get_by_role('button',name='APPS',exact=True).click()
    page.locator('#screen').get_by_role('button',name='Store').click()
    page.locator('#screen').get_by_role('button',name='DOT Home').click()
    page.locator('#screen').get_by_role('button',name='Simulate install confirmation').click()
    assert 'Installed' in page.locator('#screen').inner_text()
    page.locator('#theme').select_option('#cd8aff')
    assert page.locator('#screen').evaluate("e => e.style.getPropertyValue('--a')")=='#cd8aff'
    page.locator('#customColor').fill('#ff8844')
    assert page.locator('#theme').input_value()=='custom'
    page.locator('#studio').click()
    assert page.locator('#screen h2').inner_text()=='Design studio'
    page.locator('#screen').get_by_role('button',name='Move Now playing up').click()
    page.locator('[data-layout=storage] button').first.click()
    page.locator('#screen').get_by_role('button',name='Dot size').click()
    page.locator('#screen').get_by_role('button',name='HOME',exact=True).click()
    assert page.locator('.dashboard .module').first.get_attribute('data-widget')=='player'
    assert page.locator('[data-widget=storage]').count()==0
    assert page.locator('#screen').get_attribute('data-density')=='large'
    page.locator('.waveform input').fill('120')
    assert '2:00' in page.locator('.metrics').inner_text()
    page.locator('#screen').get_by_role('button',name='MUSIC',exact=True).click()
    assert page.locator('.playerart i').count()==625
    page.locator('#screen').get_by_role('button',name='EQ',exact=True).click()
    assert page.locator('.eq input').count()==10
    page.locator('#screen').get_by_role('button',name='FILES',exact=True).click()
    assert page.locator('#screen h2').inner_text()=='Files'
    with page.expect_download() as e: page.locator('#export').click()
    payload=json.loads(Path(e.value.path()).read_text())
    assert payload['changes']['06.02.10']['notes']=='Use plain dot scale'
    assert payload['assets']['05.04.02']['icon']['type']=='image/png'
    assert payload['assets']['05.04.02']['style']['name']=='style.png'
    assert payload['assets']['U1.01.01']['visual']['type']=='image/gif'
    assert payload['design']['palette']=='custom'
    assert payload['design']['custom']=='#ff8844'
    assert payload['design']['order'][0]=='player'
    assert 'storage' in payload['design']['hidden']
    page.reload()
    page.wait_for_function("document.querySelector('#screen button[data-ui-id=\"05.04.02\"] .attached-icon') !== null")
    assert page.locator('.hero-clock .attached-visual').count()==1
    page.locator('#testMode').click()
    assert page.locator('#theme').input_value()=='custom'
    assert page.locator('.dashboard .module').first.get_attribute('data-widget')=='player'
    assert page.locator('[data-widget=storage]').count()==0
    page.locator('#search').fill('06.02.10')
    page.locator('#tree button').click()
    assert page.locator('#notes').input_value()=='Use plain dot scale'
    with TemporaryDirectory() as tmp:
        f=Path(tmp)/'old.json'
        f.write_text(json.dumps({'schema':'m6-fw104-map-1','changes':{'01':{'action':'Keep','notes':'Old format'}}}))
        page.locator('#file').set_input_files(f)
        page.wait_for_function("document.querySelector('#notes').value === 'Old format'")
        f.write_text(json.dumps({'schema':'m6-fw104-map-1','changes':{},'design':{**payload['design'],'order':['clock']}}))
        page.locator('#file').set_input_files(f)
        page.wait_for_function("document.querySelector('#saveStatus').textContent.includes('Invalid design settings')")
        f.write_text(json.dumps({'schema':'m6-fw104-map-1','changes':{'bad-id':{'action':'Keep'}}}))
        page.locator('#file').set_input_files(f)
        page.wait_for_function("document.querySelector('#saveStatus').textContent.includes('Import rejected')")
    with TemporaryDirectory() as tmp:
        f=Path(tmp)/'full.json'
        f.write_text(json.dumps(payload))
        fresh=browser.new_context(viewport={'width':480,'height':880})
        other=fresh.new_page()
        other.goto(HTML.as_uri())
        other.locator('#file').set_input_files(f)
        other.wait_for_function("document.querySelector('#screen button[data-ui-id=\"05.04.02\"] .attached-icon') !== null")
        assert other.locator('.hero-clock .attached-visual').count()==1
        assert other.locator('#theme').input_value()=='custom'
        fresh.close()
    page.locator('#browse').select_option('U1')
    page.locator('#filter').select_option('proposal')
    page.locator('#search').fill('')
    assert page.locator('#tree button').count()==42
    page.locator('#browse').select_option('all')
    page.locator('#filter').select_option('all')
    page.locator('#inspectMode').click()
    page.locator('#screen').get_by_role('button',name='HOME',exact=True).click()
    page.locator('#screen button[data-ui-id="05.04.02"]').click()
    assert '05.04.02' in page.locator('#selected').inner_text()
    page.get_by_role('button',name='Remove Icon',exact=True).click()
    page.wait_for_function("document.querySelector('#screen button[data-ui-id=\"05.04.02\"] .attached-icon') === null")
    # Other roles are retained after removing the icon.
    assert page.locator('[data-role=style] img').count()==1
    page.locator('#testMode').click()
    for width in [360,480,1280]:
        page.set_viewport_size({'width':width,'height':880})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        assert page.locator('#screen').bounding_box()['width']<=width
    page.set_viewport_size({'width':1366,'height':1000})
    page.locator('#studio').click()
    page.locator('#screen').get_by_role('button',name='Restore design defaults').click()
    page.locator('#screen').get_by_role('button',name='HOME',exact=True).click()
    page.locator('#resetPreview').click()
    page.screenshot(path='/tmp/dot-workbench-preview.png',full_page=True)
    assert not errors,errors
    browser.close()
print('PASS: 266 original + 42 proposal nodes, contextual auto-selection, PNG/GIF upload, safe rejection, local asset persistence/export/remove, EQ, five-tab navigation, playback, updater, store, custom colours, home layout, design reset, feedback export/import, persistence, responsive widths and no page errors.')
