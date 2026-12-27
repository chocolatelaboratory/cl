# usage (in clip dir): python3 ../edit.py OUTNAME ["line one\nline two"]   (pass "" for no text, silent)
import json, os, sys, subprocess, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SK=glob.glob('/root/.claude/plugins/synced/*/minimal-motion-quotes*/skills/minimal-motion-quotes')[0]
OUTNAME=sys.argv[1]; TXT=(sys.argv[2] if len(sys.argv)>2 else 'this app finds ohuhu markers\\nin any image!').replace('\\n','\n')
W,H=1170,2079; FPS=30
PX=62; F=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'Fredoka.ttf'),PX); LS=1; CPS=0.05
BY=int(H*0.6); BH=230; LH=80
M=json.load(open('ramp_map.json')); mk=json.load(open('raw/marks.json'))
o=lambda r:min(range(len(M)),key=lambda j:abs(M[j]-r))
body=sorted(os.listdir('ramp')); NO=24; NE=8; NX=12
taps=[NO+o(m['i']) for m in mk if m['k']=='tap']; end0=NO+len(body)
TS=max(NO/FPS+0.15,taps[0]/FPS+0.25-1.0); TE=end0/FPS
C=[(TS+0.2,TXT)]
def width(s): return sum(F.getlength(c)+LS for c in s)-LS
MX=56; RAD=64; BOX=(MX,BY-BH//2,W-MX,BY+BH//2)
GR=(np.random.default_rng(7).normal(0,1,(BOX[3]-BOX[1],BOX[2]-BOX[0],1))*5).astype(np.float32)
MASK=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(MASK).rounded_rectangle(tuple(v*2 for v in BOX),radius=RAD*2,fill=255); MASK=MASK.resize((W,H),Image.LANCZOS).crop(BOX)
OV=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); ImageDraw.Draw(OV).rounded_rectangle(tuple(v*2 for v in BOX),radius=RAD*2,outline=(255,255,255,70),width=4); OV=OV.resize((W,H),Image.LANCZOS)
def frost(img):
    x0,y0,x1,y1=BOX; pad=60
    reg=img.crop((x0-pad,y0-pad,x1+pad,y1+pad)).filter(ImageFilter.GaussianBlur(26)).crop((pad,pad,pad+x1-x0,pad+y1-y0))
    a=np.asarray(reg,np.float32); lum=a.mean(2,keepdims=True); a=lum+(a-lum)*1.15
    a=a*0.55+38; g=np.linspace(1,0,a.shape[0])[:,None,None]**2*22
    img.paste(Image.fromarray(np.clip(a+g+GR,0,255).astype(np.uint8)),(x0,y0),MASK); img.paste(OV,(0,0),OV)
def banner(img,t):
    if not TXT: return
    a=min(1,max(0,(t-TS)/0.25),max(0,(TE-t)/0.25))
    if a<=0: return
    a=a*a*(3-2*a); base=img.copy(); frost(img); d=ImageDraw.Draw(img)
    st,txt=C[0]
    if t>=st:
        n=min(len(txt),int((t-st)/CPS)+1); lines=txt.split('\n'); y0=BY-len(lines)*LH/2+4; left=n; x=y=0
        for li,L in enumerate(lines):
            show=L[:max(0,left)]; left-=len(L)+1; x=(W-width(L))/2; y=y0+li*LH
            for ch in show: d.text((x,y),ch,font=F,fill='white'); x+=F.getlength(ch)+LS
            if left<0: break
        if n<len(txt) or int(t*2.2)%2==0: d.rounded_rectangle((x+5,y+PX*0.18,x+5+PX*0.09,y+PX*1.02),radius=3,fill='white')
    if a<1: img.paste(Image.blend(base,img,a))
art=Image.open('art.jpg').convert('RGB')
bg=Image.blend(art.resize((W,H)).filter(ImageFilter.GaussianBlur(40)),Image.new('RGB',(W,H),'black'),0.3)
def opener(i,n):
    z=1.0+0.06*i/max(1,n-1); w=int(W*0.98*z); h=int(art.height*w/art.width)
    if h>H*0.9: h=int(H*0.9*z); w=int(art.width*h/art.height)
    fr=bg.copy(); fr.paste(art.resize((w,h),Image.LANCZOS),((W-w)//2,(H-h)//2)); return fr
raw=[opener(i,NO) for i in range(NO)]+['ramp/'+f for f in body]+[opener(NO-1,NO)]*NE
os.makedirs('v3',exist_ok=True); [os.remove('v3/'+f) for f in os.listdir('v3')]
def get(i):
    r=raw[i]; fr=Image.open(r).convert('RGB').resize((W,H)) if isinstance(r,str) else r.copy(); banner(fr,i/FPS); return fr
first=get(0)
for i in range(len(raw)): get(i).save('v3/%05d.jpg'%i,quality=93)
last=get(len(raw)-1)
for k in range(NX):
    t=(k+1)/NX; t=t*t*(3-2*t); Image.blend(last,first,t).save('v3/%05d.jpg'%(len(raw)+k),quality=93)
dur=(len(raw)+NX)/FPS; st,txt=C[0]
if TXT: subprocess.run(['python3',SK+'/scripts/text_ticks.py',f'{dur:.3f}','ticks.wav',f'{st:.3f},{st+CPS*len(txt):.3f},{txt}'],check=True)
os.makedirs('/home/user/cl/videos',exist_ok=True)
AUD=['-i','ticks.wav'] if TXT else ['-f','lavfi','-t',f'{dur:.3f}','-i','anullsrc=r=48000:cl=stereo']
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i','v3/%05d.jpg']+AUD+['-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-vf','scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','/home/user/cl/videos/'+OUTNAME],check=True)
print('sec',dur)
