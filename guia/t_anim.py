import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from estudio import *; new(); from anima import *; from bichos import *
studio(); os.makedirs(D+'/v/a',exist_ok=True); fs=[]; sc=bpy.context.scene
def ver(s,c,tr,frs,az,res=(300,400)):
    ad=s.arm.animation_data
    for t in ad.nla_tracks: t.mute=t.name!=tr
    s.arm.rotation_euler.z=math.radians(az)
    for f in frs: sc.frame_set(f); p=f'{D}/v/a/{s.n}_{tr}_{f}.png'; shot(c,p,res,8); fs.append(p)
g=guia(); g.rig(); gente(g); c=cam('C',(0,-6.2,1.05),(0,0,.95),70)
for tr,fr,az in (('Acenar',(1,12,18,24,30,58),-15),): ver(g,c,tr,fr,az)
for o in g.obs: o.hide_render=True
for f,tr,fr in ((bemtevi,'Voar',(1,3,5,7,9,11)),(snake,'Bote',(1,6,11,14,18,25)),(scorpion,'Ferroar',(1,6,10,13,18,25))):
    s=f(); s.arm and bicho(s); k=1.5 if f in(fox,lizard,scorpion) else 2.2; s.arm.scale=(k,)*3; s.arm.location.z=.35; ver(s,c,tr,fr,60 if f is not butterfly else 20)
    for o in s.obs: o.hide_render=True
sheet(fs,D+'/v/anim.png',6)
