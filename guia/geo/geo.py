"""Dados reais -> coordenadas do jogo (m). x leste, z sul, origem perto do centro da vila.
Fora da vila o caminho e encurtado: a funcao dobra() aperta o oeste e o norte."""
import json,math,numpy as np,os
from scipy.ndimage import gaussian_filter,map_coordinates
AQ=os.path.dirname(os.path.abspath(__file__)); LA,LO=-11.3395,-40.4880; MX=111320*math.cos(math.radians(LA)); MZ=110574
m2=lambda lo,la:((np.asarray(lo)-LO)*MX,-(np.asarray(la)-LA)*MZ)
XK,ZK,FX,FZ,S=-250.,-320.,.28,.38,60.
def aperta(v,k,f): # suave: derivada 1 -> f em S metros
    d=np.maximum(k-np.asarray(v,float),0); return np.where(d<=0,v,k-np.where(d<S,d-(1-f)*d*d/(2*S),S-(1-f)*S/2+f*(d-S)))
def solta(v,k,f):
    d=np.maximum(k-np.asarray(v,float),0); L=S-(1-f)*S/2; a=(1-f)/(2*S); q=np.where(d<L,(1-np.sqrt(np.maximum(1-4*a*np.minimum(d,L),0)))/(2*a),S+(d-L)/f); return np.where(d<=0,v,k-q)
dobra=lambda x,z:(aperta(x,XK,FX),aperta(z,ZK,FZ)); desdobra=lambda x,z:(solta(x,XK,FX),solta(z,ZK,FZ))
_d=np.load(AQ+'/dem.npz'); _M=gaussian_filter(_d['M'],1.6); _n=2**int(_d['z'])
def dem(x,z):
    x,z=desdobra(x,z); lo=LO+x/MX; la=LA-z/MZ; px=((lo+180)/360*_n-_d['x0'])*256; py=((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*_n-_d['y0'])*256; return map_coordinates(_M,[np.atleast_1d(py),np.atleast_1d(px)],order=1,mode='nearest')
EL=json.load(open(AQ+'/osm.json',encoding='utf-8'))['elements']
def linha(e): return np.array([[g['lon'],g['lat']] for g in e['geometry'] if g])
def jogo(P): x,z=m2(P[:,0],P[:,1]); return np.stack(dobra(x,z),-1)
CASAS=json.load(open(AQ+'/casas.json'))
