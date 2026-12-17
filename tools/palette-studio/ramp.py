import json, os, shutil
sp=json.load(open('raw/speeds.json')); fs=sorted(f for f in os.listdir('raw') if f.endswith('.jpg'))
os.makedirs('ramp',exist_ok=True); [os.remove('ramp/'+f) for f in os.listdir('ramp')]
M=[]; x=0.0
while int(x)<len(fs):
    M.append(int(x)); x+=sp[int(x)]
for o,r in enumerate(M): shutil.copy('raw/'+fs[r],'ramp/%05d.jpg'%o)
json.dump(M,open('ramp_map.json','w')); print('out frames',len(M),'sec',len(M)/30)
