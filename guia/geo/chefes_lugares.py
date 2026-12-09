"""Lugares dos chefoes: 12 pontos nos extremos do mapa que da para alcancar a pe saindo da vila. Grava geo/chefes_lugares.json"""
import os,json,numpy as np
from scipy.ndimage import label,binary_erosion,uniform_filter
R=os.path.dirname(os.path.abspath(__file__))+'/..'; os.chdir(R)
M=json.load(open('../Jogo_Godot/data/mapa.json')); (X0,Z0),(NX,NZ),P=M['origem'],M['celulas'],M['passo']
T=np.fromfile('../Jogo_Godot/data/terreno.bin','<f4').reshape(NZ,NX,4); H,agua=T[...,0],T[...,3]
gz,gx=np.gradient(H,P); inc=np.hypot(gx,gz); seco=agua<H-0.3
anda=(uniform_filter(inc,5)<0.32)&seco                         # chao firme e pouco inclinado em volta
anda[:8]=anda[-8:]=False; anda[:,:8]=anda[:,-8:]=False          # longe da beirada do mundo
xs=lambda j:X0+j*P; zs=lambda i:Z0+i*P
vi,vj=int((48-Z0)/P),int((150-X0)/P)
lab,_=label(anda); vila=lab[vi,vj]; ok=binary_erosion(lab==vila,iterations=4)   # so o que se alcanca a partir da praca
I,J=np.nonzero(ok); pts=np.c_[xs(J),zs(I)]
casas=np.array([[q['x'],q['z']] for q in M['props']]) if M['props'] else np.zeros((0,2))
d0=np.hypot(*(pts-[150,48]).T); pts=pts[d0>160]; print('pontos possiveis',len(pts))
esc=[]; dist=np.hypot(*(pts-[150,48]).T)
for k in range(12):          # cada novo ponto e o mais longe de tudo o que ja foi escolhido (e da vila)
    i=int(np.argmax(dist)); esc.append(pts[i].round(1).tolist()); dist=np.minimum(dist,np.hypot(*(pts-pts[i]).T))
print(esc)
ordem=dict(escorpiao=[0,3,6],javali=[1,4,7,9],fogo=[2,5,8,10,11])
json.dump({k:[esc[i] for i in v] for k,v in ordem.items()},open('geo/chefes_lugares.json','w'))
