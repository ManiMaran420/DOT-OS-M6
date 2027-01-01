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
    page.get_by_role('button',name='APPS',exact=True).click()
    page.locator('#screen').get_by_role('button',name='Device',exact=True).click()
    page.get_by_role('button',name='Support & update').click()
    page.get_by_role('button',name='Firmware update').click()
    page.get_by_role('button',name='Local update').click()
    page.get_by_role('button',name='Cancel').click()
    assert page.locator('#screen h2').inner_text()=='Firmware update'
    page.get_by_role('button',name='APPS',exact=True).click()
    page.get_by_role('button',name='Store').click()
    page.get_by_role('button',name='DOT Home').click()
    page.get_by_role('button',name='Simulate install confirmation').click()
    assert 'Installed' in page.locator('#screen').inner_text()
    page.locator('#theme').select_option('#cd8aff')
    assert page.locator('#screen').evaluate("e => e.style.getPropertyValue('--a')")=='#cd8aff'
    page.locator('#customColor').fill('#ff8844')
    assert page.locator('#theme').input_value()=='custom'
    page.locator('#studio').click()
    assert page.locator('#screen h2').inner_text()=='Design studio'
    page.get_by_role('button',name='Move Now playing up').click()
    page.locator('[data-layout=storage] button').first.click()
    page.get_by_role('button',name='Dot size').click()
    page.get_by_role('button',name='HOME',exact=True).click()
    assert page.locator('.dashboard .module').first.get_attribute('data-widget')=='player'
    assert page.locator('[data-widget=storage]').count()==0
    assert page.locator('#screen').get_attribute('data-density')=='large'
    page.locator('.waveform input').fill('120')
    assert '2:00' in page.locator('.metrics').inner_text()
    page.get_by_role('button',name='MUSIC',exact=True).click()
    assert page.locator('.playerart i').count()==625
    page.get_by_role('button',name='EQ',exact=True).click()
    assert page.locator('.eq input').count()==10
    page.get_by_role('button',name='FILES',exact=True).click()
    assert page.locator('#screen h2').inner_text()=='Files'
    with page.expect_download() as e: page.locator('#export').click()
    payload=json.loads(Path(e.value.path()).read_text())
    assert payload['changes']['06.02.10']['notes']=='Use plain dot scale'
    assert payload['design']['palette']=='custom'
    assert payload['design']['custom']=='#ff8844'
    assert payload['design']['order'][0]=='player'
    assert 'storage' in payload['design']['hidden']
    page.reload()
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
    for width in [360,480,1280]:
        page.set_viewport_size({'width':width,'height':880})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        assert page.locator('#screen').bounding_box()['width']<=width
    page.set_viewport_size({'width':1366,'height':1000})
    page.locator('#studio').click()
    page.get_by_role('button',name='Restore design defaults').click()
    page.get_by_role('button',name='HOME',exact=True).click()
    page.locator('#resetPreview').click()
    page.screenshot(path='/tmp/dot-workbench-preview.png',full_page=True)
    assert not errors,errors
    browser.close()
print('PASS: 266 nodes, EQ, five-tab navigation, playback, updater, store, custom colours, home layout, design reset, feedback export/import, persistence, responsive widths and no page errors.')
