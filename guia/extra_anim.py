"""Acrescenta Pular e Nadar aos 5 personagens do .blend ja entregue."""
import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import bpy; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(D+'/../Caca_as_Cachoeiras/Caca_as_Cachoeiras.blend'))
from anima import *
def nada(t):
    p=TAU*t; c=.5+.5*math.cos(p); o={**fist('',(6,8,6),(0,4,4)),'quadril':(78,0,3*S(p)),'peito':(-6,0,0),'cabeca':(-48,0,0),'braco':(62+104*c,0,12+58*(1-c)*(.5+.5*S(p))),'antebraco':(12+62*(1-c),0,0)}
    for sd,q in (('.L',3*p),('.R',3*p+math.pi)): o['coxa'+sd]=(15*S(q),0,3); o['canela'+sd]=(-14-11*S(q-1),0,0); o['pe'+sd]=(-38,0,0)
    return o
pula=lambda t:{**fist('',(20,30,20),(5,10,8)),'peito':(5,0,0),'braco.L':(24,0,48+4*S(TAU*t)),'braco.R':(-18,0,52-4*S(TAU*t)),'antebraco':(48,0,0),'coxa.L':(46+3*S(TAU*t),0,4),'canela.L':(-68,0,0),'coxa.R':(-6,0,4),'canela.R':(-38-3*S(TAU*t),0,0),'pe':(-14,0,0)}
for n in ELENCO:
    a=bpy.data.objects[n+'_Rig']; sv={b.name:(b.rotation_euler.copy(),b.location.copy()) for b in a.pose.bones}
    for k,f,d in (('Pular',pula,20),('Nadar',nada,40)):
        if k not in a.animation_data.nla_tracks: grava(a,k,d,lambda t:pose(a,f(t)),2)
    for b in a.pose.bones: b.rotation_euler,b.location=sv[b.name]
    print(n,[t.name for t in a.animation_data.nla_tracks])
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_mainfile(compress=True)
