import os,sys,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,json.load(open(os.path.expanduser('~/.anywood/config.json'),encoding='utf8'))['program']+'/tools/voice')
import numpy as np, soundfile as sf
from speech import speech
T=["The woman in apartment 13 died six years ago.","Tonight, at 3:07, someone rings my doorbell.","I step out.","Nobody's here.","Desanka?"]
for i,t in enumerate(T):
    x,sr=speech(t,'am_michael',.92 if i<4 else .8,'hallway',pause=.05); sf.write(f'{H}/speech/{i}.wav',x,sr,subtype='PCM_16')
    e=np.nonzero(abs(x)>.04)[0]; print(i,'from',round(e[0]/sr,2),'to',round(e[-1]/sr,2),t)
