# Speech for videos. speech(text, voice, speed, space) -> (sound, 24000)
#   space: dry | close (almost dry, a trace of a small room) | hallway (strong echo) | door | ear
import os, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
H=os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(H,'..','..','app')); import paths
M=os.path.join(paths.voice(),'model'); K=Kokoro(os.path.join(M,'kokoro-v1.0.onnx'),os.path.join(M,'voices-v1.0.bin')); SR=24000
def filt(x,lo,hi):
    F=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); g=1/(1+(q/hi)**4)*(1-1/(1+(q/lo)**4)); return np.fft.irfft(F*g,len(x))
def reverb(x,sec,mix):
    r=np.random.default_rng(3); n=int(sec*SR); ir=r.normal(0,1,n)*np.exp(-np.arange(n)/n*6); ir=filt(ir,200,3500); ir/=np.sqrt((ir**2).sum())
    m=len(x)+n; w=np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(ir,m),m); return np.pad(x,(0,n))+mix*w
def speech(t,voice,speed=1.0,space='hallway',pitch=1.0,pause=.45):
    P=[]
    for part in t.split('|'):          # | = longer pause
        a,_=K.create(part.strip(),voice=voice,speed=speed/pitch,lang='en-gb' if voice[0]=='b' else 'en-us'); P+=[a.astype(float),np.zeros(int(pause*SR))]
    x=np.concatenate(P)
    if pitch!=1: x=np.interp(np.arange(0,len(x)-1,pitch),np.arange(len(x)),x)
    x=filt(x,70,9000)
    if space=='hallway': x=reverb(x,1.3,.28)
    if space=='close': x=reverb(x,.22,.05)
    if space=='door': x=reverb(filt(x,90,900),.5,.2)
    if space=='ear': x=np.tanh(filt(x,60,7000)/abs(x).max()*2.2)
    return x/abs(x).max()*.85,SR
