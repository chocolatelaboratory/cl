# usage (in clip dir with art.jpg): python3 ../rec.py "fx,fy;fx,fy;fx,fy" [preview]
import os, sys, time, json, datetime
from playwright.sync_api import sync_playwright
URL='https://lucianvox.com/p-70yz30lq1zp6ff/'; CH='/opt/pw-browsers/chromium'
FPS=30; FMS=1000/FPS; RATE=0.16; REAL=FMS/RATE/1000
FR=[tuple(map(float,p.split(','))) for p in sys.argv[1].split(';')]; PREVIEW=len(sys.argv)>2
IMG=os.path.abspath('art.jpg')
TAP="""window.__tap=(()=>{let d;function el(){if(!d){d=document.createElement('div');d.style.cssText='position:fixed;width:48px;height:48px;margin:-24px 0 0 -24px;border-radius:50%;background:rgba(255,255,255,.45);border:3px solid rgba(255,255,255,.95);box-shadow:0 2px 10px rgba(0,0,0,.25);pointer-events:none;z-index:2147483647;opacity:0;transition:opacity .25s,transform .25s';document.documentElement.appendChild(d)}return d}
return{show(x,y){const e=el();e.style.transition='none';e.style.left=x+'px';e.style.top=y+'px';e.style.opacity=0;e.style.transform='scale(1.25)';e.offsetWidth;e.style.transition='opacity .25s ease-out,transform .25s ease-out';e.style.opacity=1;e.style.transform='scale(1)'},
press(){const e=el();e.style.transition='transform .14s,background .14s';e.style.transform='scale(.82)';e.style.background='rgba(200,200,200,.6)'},
release(){const e=el();e.style.transition='opacity .65s ease-out,transform .65s ease-out';e.style.transform='scale(1.5)';e.style.opacity=0;e.style.background='rgba(255,255,255,.45)'}}})();"""
SETS=['h320','oa320','h104','h48','hbasic48','hpastel48','hpastel48b','hskin36','hcoco48','hyix48','hjade48','oa120','k24','k60i','k60l','k24b','k60p','h216','h168','h120','oa200']
speeds=[]; name='raw'; os.makedirs(name,exist_ok=True)
for f in os.listdir(name): os.remove(os.path.join(name,f))
def setup(pg):
    pg.goto(URL); pg.wait_for_timeout(7000)
    try:
        pg.locator('.lv-lic input').first.fill(__import__('os').environ['PALETTE_CODE'],timeout=6000)
        pg.locator('.lv-lic').get_by_text('Unlock').first.click(); pg.wait_for_timeout(4000)
    except Exception: print('nolic')
    for s in ['.lv-an-ok','text=I already have it']:
        try: pg.locator(s).first.click(timeout=8000); pg.wait_for_timeout(800)
        except Exception: print('skip',s)
    pg.goto(URL+'?view=markers'); pg.wait_for_timeout(2500)
    ON="s=>document.querySelector(`[data-id=${s}]`).classList.contains('on')"
    for _ in range(4):   # tick what's off, then re-check: ticking an already-on set would REMOVE its markers
        off=[s for s in SETS if not pg.evaluate(ON,s)]
        if not off: break
        for s in off:
            if pg.evaluate(ON,s): continue
            pg.evaluate("s=>document.querySelector(`[data-id=${s}]`).click()",s)
            try: pg.wait_for_function(ON,arg=s,timeout=4000)
            except Exception: print('slow',s)
        pg.wait_for_timeout(1200)
    off=[s for s in SETS if not pg.evaluate(ON,s)]
    if off: raise SystemExit(f'sets not ticked: {off}')
    pg.wait_for_timeout(2500)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH)
    ctx=b.new_context(viewport={'width':390,'height':693},device_scale_factor=3,is_mobile=True,has_touch=True)
    ctx.add_init_script(TAP); pg=ctx.new_page(); setup(pg)
    if PREVIEW:
        pg.goto(URL+'?view=home'); pg.wait_for_timeout(3000)
        with pg.expect_file_chooser() as fc: pg.locator('[data-action=pick-photo]').last.click()
        fc.value.set_files(IMG); pg.wait_for_timeout(9000); pg.evaluate("window.scrollTo(0,95)"); pg.wait_for_timeout(800)
        cr=pg.locator('.photo-card canvas').bounding_box()
        for i,(fx,fy) in enumerate(FR):
            pg.mouse.click(cr['x']+fx*cr['width'],cr['y']+fy*cr['height']); pg.wait_for_timeout(1500)
            pg.screenshot(path=f'prev{i}.png')
        print('count',pg.evaluate("document.body.innerText.match(/(\\d{3}) markers?|Markers you own\\s*(\\d+)/i)")); b.close(); sys.exit()
    t0=datetime.datetime.now().replace(microsecond=0)
    pg.clock.install(time=t0); pg.clock.pause_at(t0+datetime.timedelta(seconds=1))
    cdp=ctx.new_cdp_session(pg); cdp.send('Animation.enable')
    pg.goto(URL+'?view=home')
    st={'acc':0.0,'nxt':0,'n':0,'save':False,'spd':1.0}; marks=[]
    def frame():
        st['acc']+=FMS; s=int(st['acc']); st['acc']-=s; pg.clock.run_for(s)
        if st['save']:
            now=time.perf_counter()
            if now<st['nxt']: time.sleep(st['nxt']-now)
            st['nxt']=max(st['nxt']+REAL,time.perf_counter()); pg.wait_for_timeout(20)
            pg.screenshot(path=f"{name}/{st['n']:05d}.jpg",type='jpeg',quality=92); speeds.append(st['spd']); st['n']+=1
    def hold(sec,spd=None):
        if spd: st['spd']=spd
        for _ in range(round(sec*FPS)): frame()
    def tapxy(x,y):
        pg.evaluate(f'__tap.show({x},{y})'); hold(0.25); pg.evaluate('__tap.press()'); hold(0.12)
        pg.mouse.click(x,y); pg.evaluate('__tap.release()')
    def tapsel(sel):
        r=pg.locator(sel).first.bounding_box(); tapxy(r['x']+r['width']/2, r['y']+r['height']/2)
    for _ in range(60): frame()
    with pg.expect_file_chooser() as fc: pg.locator('[data-action=pick-photo]').last.click()
    fc.value.set_files(IMG)
    for _ in range(300): frame()
    pg.evaluate("window.scrollTo(0,95)")
    for _ in range(30): frame()
    cdp.send('Animation.setPlaybackRate',{'playbackRate':RATE})
    st['save']=True; st['nxt']=time.perf_counter()
    marks.append({'k':'match','i':st['n']}); hold(0.5,1.0)
    cr=pg.locator('.photo-card canvas').bounding_box()
    for fx,fy in FR:
        hold(0.15,2.2); tapxy(cr['x']+fx*cr['width'], cr['y']+fy*cr['height']); hold(0.15,1.0)
        marks.append({'k':'tap','i':st['n']}); hold(0.85,1.0)
    marks.append({'k':'done','i':st['n']})
    y0=pg.evaluate('scrollY'); y1=pg.evaluate("document.querySelector('#home-body > section:nth-child(2)').getBoundingClientRect().top+scrollY-16")
    N=round(0.7*FPS); st['spd']=1.6
    for i in range(1,N+1):
        t=i/N; e=4*t**3 if t<.5 else 1-(-2*t+2)**3/2
        pg.evaluate(f'window.scrollTo(0,{y0+(y1-y0)*e})'); frame()
    marks.append({'k':'palette','i':st['n']}); hold(0.9,1.0)
    tapsel('.bottom-nav [data-view=markers]'); pg.evaluate('window.scrollTo(0,0)')
    marks.append({'k':'markers','i':st['n']}); hold(1.0,1.0)
    b.close()
json.dump(speeds,open(name+'/speeds.json','w')); json.dump(marks,open(name+'/marks.json','w')); print('frames',len(speeds))
