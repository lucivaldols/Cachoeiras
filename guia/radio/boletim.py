import numpy as np, wave, os, sys; sys.argv=[sys.argv[0],'nada']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import musica as M
from scipy.signal import resample_poly
D=os.path.dirname(os.path.abspath(__file__)); SR=M.SR
def ler(p):
    with wave.open(p) as w: r=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
    return resample_poly(x,SR,r)
def vinheta(seed):
    M.rng=np.random.default_rng(seed); b=60/124; F=M.Faixa(4*b*2+1)
    for k,(n,d) in enumerate([(72,.5),(74,.5),(76,.5),(79,1),(77,.5),(76,.5),(74,1.5)]):
        F.add(sum([.5,.5,.5,1,.5,.5,1.5][:k])*b,M.sanfona(n,d*b*.95),1.2,.1)
    for k in range(8):
        F.add(k*b,M.zabumba(k%2==0),.8); F.add(k*b+.5*b,M.triangulo(True),.3,.4)
    return (F.L+F.R)/2
for i in range(1,13):   # 26/12: 6 falas novas (b7 a b12)
    v=ler(f'{D}/fala_gemini/b{i}.wav'); v=v/np.sqrt(np.mean(v**2))*10**(-19/20)
    j=vinheta(i); cama=M.lpf(M.baiao('c',67,118,int(len(v)/SR/2.03)+3,40+i).L,1200)
    cama=cama/np.sqrt(np.mean(cama**2))*10**(-35/20)
    n=len(j)+len(v)+SR; x=np.zeros(n); x[:len(j)]+=j/np.sqrt(np.mean(j**2))*10**(-19/20); o=len(j)-int(.4*SR); x[o:o+len(v)]+=v
    c=cama[:n-o]; x[o:o+len(c)]+=c*np.minimum(1,np.linspace(0,8,len(c)))
    F=M.Faixa(n/SR); F.L[:n]=x; F.R[:n]=x; M.grava(f'comunitaria_{i}',F,-17)
