"""Makes one sample of every suggested voice, so the user can choose by listening."""
import os,time,soundfile as sf
from speech import speech,paths
D=os.path.join(paths.voice(),'samples'); os.makedirs(D,exist_ok=True)
N="The lighthouse has been dark for years.|Tonight, someone turned the light on.|I walk up the stairs.|The door is open."
W="I kept this place ready for you.|Come in, the tea is still warm."; C="Who is up there?|We are closed today.|Mind the last step."
for n,a in {'1_narrator_michael':(N,'am_michael',.92),'2_narrator_fenrir':(N,'am_fenrir',.92),'3_narrator_adam':(N,'am_adam',.92),'4_narrator_female_heart':(N,'af_heart',.92),
 '5_soft_nicole':(W,'af_nicole',.85),'6_deeper_emma':(W,'bf_emma',.8,'hallway',.9),'7_older_george':(C,'bm_george',.88,'door',.92),'8_older_lewis':(C,'bm_lewis',.88,'door',.95),
 '9_whisper_michael':("Listen to the sea.|Slowly.|It is getting late.",'am_michael',.78,'ear',.95)}.items():
    t=time.time(); x,sr=speech(*a); sf.write(os.path.join(D,n+'.wav'),x,sr,subtype='PCM_16'); print(n,'lasts',round(len(x)/sr,1),'s, made in',round(time.time()-t,1),'s')
