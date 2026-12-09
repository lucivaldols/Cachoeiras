"""Rádio Natureza: pássaros, rio, vento e insetos sintetizados."""
import numpy as np, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import musica as M
SR=M.SR; tt=M.tt
def ave(rng,tipo):
    if tipo==0:   # bem-te-vi simplificado: três notas
        out=[]
        for f0,d in ((2900,.09),(3600,.07),(2500,.22)):
            t=tt(d); f=f0*(1+.15*np.sin(2*np.pi*18*t)); out.append(np.sin(2*np.pi*np.cumsum(f)/SR)*M.env(t,.005,d*.6,.3,.02,d*.9)); out.append(np.zeros(int(.04*SR)))
        return np.concatenate(out)*.25
    if tipo==1:   # trinado
        d=rng.uniform(.4,.9); t=tt(d); f=4200+900*np.sin(2*np.pi*rng.uniform(14,22)*t)-800*t
        return np.sin(2*np.pi*np.cumsum(f)/SR)*M.env(t,.02,d*.5,.5,.05,d*.9)*(.5+.5*np.sin(2*np.pi*rng.uniform(14,22)*t))*.18
    d=rng.uniform(.12,.3); t=tt(d); f=np.linspace(rng.uniform(2000,3000),rng.uniform(3500,5000),len(t))  # piado subindo
    return np.sin(2*np.pi*np.cumsum(f)/SR)*M.env(t,.01,d*.5)*.2
def faixa(seg,seed,rio,vento,aves,grilos):
    rng=np.random.default_rng(seed); M.rng=rng; F=M.Faixa(seg); n=len(F.L)
    base=rng.standard_normal(n); F.L+=M.lpf(M.hpf(base,200),1800)*rio; F.R+=M.lpf(M.hpf(np.roll(base,777),200),1800)*rio
    w=M.lpf(rng.standard_normal(n),500); lfo=.6+.4*np.sin(2*np.pi*np.arange(n)/SR/7); F.L+=w*vento*lfo; F.R+=np.roll(w,333)*vento*lfo
    t=0.0
    while t<seg-2:
        t+=rng.exponential(1/aves); F.add(t,ave(rng,rng.integers(0,3)),rng.uniform(.4,1),rng.uniform(-.8,.8))
    if grilos:
        tg=np.arange(n)/SR; g=np.sin(2*np.pi*4300*tg)*(np.sin(2*np.pi*30*tg)>.3)*(np.sin(2*np.pi*.7*tg)>0)*.03*grilos; F.L+=g; F.R+=np.roll(g,500)
    return F
M.grava('natureza_1',faixa(90,11,.05,.03,1.6,0),-20)
M.grava('natureza_2',faixa(90,12,.16,.02,.7,0),-19)
M.grava('natureza_3',faixa(90,13,.04,.05,.5,1),-21)
