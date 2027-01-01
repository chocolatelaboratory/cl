# usage (in clip dir with art.jpg): python3 ../shots.py "fx,fy;fx,fy;..."  -> shots/*.png  (real 9:16 app screenshots)
import os, sys
from playwright.sync_api import sync_playwright
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rec.py')).read()
FR=[tuple(map(float,p.split(','))) for p in sys.argv[1].split(';')]
exec("SETS="+src.split('SETS=')[1].split('\n')[0]); URL=src.split("URL='")[1].split("'")[0]
exec('def setup(pg):'+src.split('def setup(pg):')[1].split('with sync_playwright')[0])
os.makedirs('shots',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg=b.new_context(viewport={'width':390,'height':693},device_scale_factor=3,is_mobile=True,has_touch=True).new_page(); setup(pg)
    # switch off the app's holiday touches (its own Settings button) so the robin doesn't cover codes
    pg.evaluate("(()=>{const b=document.querySelector('#hx-set button');if(b&&b.textContent=='Turn off')b.click()})()")
    snap=lambda n:(pg.wait_for_timeout(1500),pg.screenshot(path=f'shots/{n}.png'))
    def nav(v): pg.locator(f'.bottom-nav [data-view={v}]').first.click(); pg.wait_for_timeout(2500); pg.evaluate('window.scrollTo(0,0)')
    pg.goto(URL+'?view=markers'); pg.wait_for_timeout(4000); snap('markers')
    y=pg.evaluate("(()=>{const e=document.querySelector('[data-id=hcoco48]');return e.getBoundingClientRect().top+scrollY-6})()")
    pg.evaluate(f'window.scrollTo(0,{y})'); snap('sets')
    print([l for l in pg.evaluate('document.body.innerText').split('\n') if l.strip()][:60])
    pg.goto(URL+'?view=home'); pg.wait_for_timeout(3000)
    with pg.expect_file_chooser() as fc: pg.locator('[data-action=pick-photo]').last.click()
    fc.value.set_files(os.path.abspath('art.jpg')); pg.wait_for_timeout(9000); snap('home')
    for i,(fx,fy) in enumerate(FR):
        pg.evaluate('window.scrollTo(0,95)'); pg.wait_for_timeout(300)
        cr=pg.locator('.photo-card canvas').bounding_box()
        pg.mouse.click(cr['x']+fx*cr['width'],cr['y']+fy*cr['height']); snap(f'tap{i}')
    y=pg.evaluate("document.querySelector('#home-body .pal-bar').closest('section').getBoundingClientRect().top+scrollY-16")
    pg.evaluate(f'window.scrollTo(0,{y})'); snap('palette')
    pg.evaluate(f'window.scrollTo(0,{y+480})'); snap('blends')
    for v in ['ideas']: nav(v); snap(v)
    b.close()
