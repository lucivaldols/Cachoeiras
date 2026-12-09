"""Músicas do rádio, sintetizadas aqui (sem arquivos de terceiros). Grava WAV em radio/wav/."""
import numpy as np, wave, os, sys
SR=32000; D=os.path.dirname(os.path.abspath(__file__)); os.makedirs(D+'/wav',exist_ok=True)
rng=np.random.default_rng(7)
def nota(n): return 440*2**((n-69)/12)
def env(t,a,d,s=0,r=0.0,dur=None):
    e=np.minimum(t/max(a,1e-4),1)*np.where(t<a,1,s+(1-s)*np.exp(-(t-a)/max(d,1e-4)))
    if dur is not None and r>0: e*=np.clip(1-(t-dur)/r,0,1)
    return e
def lp(x,a):  # filtro passa-baixa de 1 polo
    y=np.empty_like(x); v=0.0
    for i in range(len(x)): v+=a*(x[i]-v); y[i]=v
    return y
def lpf(x,fc): 
    from numpy.fft import rfft,irfft,rfftfreq
    X=rfft(x); f=rfftfreq(len(x),1/SR); X*=1/np.sqrt(1+(f/fc)**4); return irfft(X,len(x))
def hpf(x,fc):
    from numpy.fft import rfft,irfft,rfftfreq
    X=rfft(x); f=rfftfreq(len(x),1/SR); X*=1/np.sqrt(1+(fc/np.maximum(f,1))**4); return irfft(X,len(x))
class Faixa:
    def __init__(s,seg): s.L=np.zeros(int(seg*SR)+SR); s.R=np.zeros_like(s.L)
    def add(s,t0,x,g=1.0,pan=0.0):
        i=int(t0*SR); n=min(len(x),len(s.L)-i)
        if n<=0: return
        s.L[i:i+n]+=x[:n]*g*np.sqrt((1-pan)/2); s.R[i:i+n]+=x[:n]*g*np.sqrt((1+pan)/2)
def tt(d): return np.arange(int(d*SR))/SR
# instrumentos
def zabumba(aberto=True):
    t=tt(.45); f=55+60*np.exp(-t*30); x=np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.002,.18 if aberto else .07)
    x+=lpf(rng.standard_normal(len(t)),900)*env(t,.001,.02)*.5; return x
def bacalhau():  # varinha do zabumba, estalo agudo
    t=tt(.08); return hpf(rng.standard_normal(len(t)),2500)*env(t,.0005,.012)*.6
def triangulo(aberto):
    t=tt(.5 if aberto else .08); x=sum(np.sin(2*np.pi*f*t)*a for f,a in ((5200,1),(7650,.6),(9900,.4)))
    return x*env(t,.0005,.25 if aberto else .02)*.18
def sanfona(n,dur,vib=True):
    t=tt(dur+.08); f=nota(n)*(1+.004*np.sin(2*np.pi*5.5*t)*(t>.15)) if vib else nota(n)
    ph=np.cumsum(np.broadcast_to(f,t.shape))/SR
    x=0
    for det in (-.0035,0,.0035):   # palhetas desafinadas como acordeão
        p=ph*(1+det); x=x+(2*(p%1)-1)*.5+np.sign(np.sin(2*np.pi*p))*.25
    x=lpf(x,2600)*env(t,.025,.3,.75,.06,dur)
    return x*.22
def baixo(n,dur):
    t=tt(dur); f=nota(n); x=np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t)
    return x*env(t,.006,.35,.4,.05,dur*.9)*.35
def violao(n,dur):  # Karplus-Strong
    p=int(SR/nota(n)); b=rng.uniform(-1,1,p); out=np.zeros(int(dur*SR)); 
    for i in range(len(out)): v=b[i%p]; out[i]=v; b[i%p]=.5*(v+b[(i+1)%p])*.996
    return lpf(out,3500)*.25
def kick():
    t=tt(.35); f=48+110*np.exp(-t*40); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.001,.16)
def caixa():
    t=tt(.25); return (hpf(rng.standard_normal(len(t)),1200)*.6*env(t,.001,.07)+np.sin(2*np.pi*190*t)*env(t,.001,.05))*.6
def chimbal(aberto=False):
    t=tt(.2 if aberto else .05); return hpf(rng.standard_normal(len(t)),7000)*env(t,.0005,.08 if aberto else .012)*.25
def synth(n,dur,brilho=3000):
    t=tt(dur+.05); f=nota(n); x=sum((2*((f*k*t)%1)-1)/k for k in (1,1.005))*.5
    return lpf(x,brilho)*env(t,.005,.2,.5,.04,dur)*.18
def palma():
    t=tt(.18); x=hpf(rng.standard_normal(len(t)),900); e=sum(env(np.maximum(t-o,0),.0005,.01)*(t>=o) for o in (0,.008,.016))+env(t,.02,.06)*.5
    return lpf(x,4000)*e*.35
# escalas e acordes
MIXO=[0,2,4,5,7,9,10]
def grau(tom,g,esc=MIXO,oit=0): return tom+esc[g%7]+12*(g//7+oit)
def baiao(nome,tom,bpm,compassos,seed):
    global rng; rng=np.random.default_rng(seed); b=60/bpm; F=Faixa(compassos*4*b+2)
    prog=[0,0,3,4, 0,0,6,4, 3,3,0,0, 4,3,0,0]  # graus por compasso (I, IV, V, bVII)
    mel=None
    for c in range(compassos):
        t0=c*4*b; g=prog[c%len(prog)]
        for k in range(4):   # dois baiões por compasso (2/4 dobrado)
            tb=t0+k*b
            if k%2==0: F.add(tb,zabumba(True),.9); F.add(tb+.75*b,zabumba(False),.7)
            else: F.add(tb+.5*b,zabumba(True),.75)
            F.add(tb+.5*b,bacalhau(),.5,.3)
            for q in range(4): F.add(tb+q*b/4,triangulo(q==2),.45 if q==2 else .25,.5)
        r=grau(tom-24,g); [F.add(t0+o*b,baixo(r+iv,.45*b),1,-.1) for o,iv in ((0,0),(.75,7),(1,12),(2,0),(2.75,7),(3,12))]
        acorde=[grau(tom-12,g+i) for i in (0,2,4)]
        for o in (.5,1.5,2.5,3.5): [F.add(t0+o*b,violao(n_,.4*b),.5,-.4) for n_ in acorde]
    # melodia da sanfona: frases de 4 compassos que seguem o acorde
    seq=[]
    for f in range(compassos//4):
        base=prog[(f*4)%len(prog)]; contorno=rng.choice([[0,2,4,2],[4,3,2,1],[2,4,5,4],[0,1,2,4],[7,6,4,2]])
        ritmo=rng.choice([[1,.5,.5,1,1],[.75,.75,.5,1,1],[.5,.5,.5,.5,2]])
        for r in range(4):
            t=(f*4+r)*4*b; gg=prog[(f*4+r)%len(prog)]; i=0
            for d in ritmo:
                if f%4==3 and r>=2: break  # respiro
                n_=grau(tom,gg+contorno[i%4]+(r%2)*rng.integers(0,2)); seq.append((t,n_,d*b*.95)); t+=d*b; i+=1
    for t,n_,d in seq: F.add(t,sanfona(n_,d),1,.15)
    return F
def aventura(nome,tom,bpm,compassos,seed,menor=False):
    global rng; rng=np.random.default_rng(seed); b=60/bpm; F=Faixa(compassos*4*b+2)
    esc=[0,2,3,5,7,8,10] if menor else [0,2,4,5,7,9,11]; prog=[0,5,3,4] if not menor else [0,5,2,6]
    for c in range(compassos):
        t0=c*4*b; g=prog[c%4]; sec=(c//8)%4
        for k in range(4):
            if sec>0 or k in (0,2): F.add(t0+k*b,kick(),.9)
            if sec>0 and k in (1,3): F.add(t0+k*b,caixa(),.7); F.add(t0+k*b,palma(),.5,.2)
            for h in range(2): F.add(t0+(k+h/2)*b,chimbal(h==1 and sec==2),.6,.4)
        r=grau(tom-24,g,esc); [F.add(t0+o*b/2,baixo(r+(12 if o%4==3 else 0),.4*b),1) for o in range(8)]
        ac=[grau(tom,g+i,esc) for i in (0,2,4,7)]
        for o in range(16): F.add(t0+o*b/4,synth(ac[[0,1,2,3,2,1,0,1][o%8]],.22*b,2400+1200*(sec==3)),.8,-.3+.6*(o%2))
        if sec>=2:
            for o in (0,1.5,3): F.add(t0+o*b,synth(grau(tom+12,g+rng.choice([0,2,4]),esc),1.2*b,4000),.9,.1)
    return F
def grava(nome,F,alvo=-16):
    x=np.stack([F.L,F.R],1); x=hpf(x[:,0],30)[:,None]*0+x
    rms=np.sqrt(np.mean(x**2)); x*=10**(alvo/20)/max(rms,1e-9); x=np.tanh(x*1.2)/1.2
    fim=int(1.5*SR); x[-fim:]*=np.linspace(1,0,fim)[:,None]; x[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR))[:,None]
    with wave.open(f'{D}/wav/{nome}.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes())
    print(nome,round(len(x)/SR,1),'s')
quais=sys.argv[1:] or ['itaitu_1','itaitu_2','itaitu_3','aventura_1','aventura_2','aventura_3']
if 'itaitu_1' in quais: grava('itaitu_1',baiao('itaitu_1',67,118,48,1))
if 'itaitu_2' in quais: grava('itaitu_2',baiao('itaitu_2',62,126,48,2))
if 'itaitu_3' in quais: grava('itaitu_3',baiao('itaitu_3',69,110,40,3))
if 'aventura_1' in quais: grava('aventura_1',aventura('aventura_1',64,124,40,4))
if 'aventura_2' in quais: grava('aventura_2',aventura('aventura_2',62,132,40,5,True))
if 'aventura_3' in quais: grava('aventura_3',aventura('aventura_3',65,118,36,6))
