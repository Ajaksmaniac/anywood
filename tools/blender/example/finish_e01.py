# blender -b -P finish_e01.py -- post FROM TO STEP | sound | mix [test_frames]
import bpy,sys,os,wave,time
import numpy as np
A=sys.argv[sys.argv.index('--')+1:]; H=os.path.dirname(os.path.abspath(__file__)); RAW=H+'/frames/'; FX=H+'/fx/'; FPS=24; LAST=540; END=720
DARK=((240,252),(340,351),(425,434),(508,520)); S=bpy.context.scene
if A[0]=='post':
    os.makedirs(FX,exist_ok=True); w,h=1080,1920; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); vig=1-.45*(((xx/w-.5)*1.5)**2+((yy/h-.5)*1.25)**2); scan=(1-.05*(np.arange(h)//2%2)).astype(np.float32)[:,None,None]
    for f in range(int(A[1]),int(A[2])+1,int(A[3])):
        if os.path.exists(FX+'%04d.png'%f): continue
        while not(os.path.exists(RAW+'%04d.png'%(f+1)) or os.path.exists(H+'/render.done')): time.sleep(.5)
        im=bpy.data.images.load(RAW+'%04d.png'%f); a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[:,:,:3].copy(); bpy.data.images.remove(im)
        g=np.random.default_rng(f); ev=any(p<=f<=p+4 for p,_ in DARK) or f>520; k=6 if ev else 2
        a[:,:,0]=np.roll(a[:,:,0],k,1); a[:,:,2]=np.roll(a[:,:,2],-k,1)
        if ev:
            for _ in range(3):
                y=g.integers(0,h-160); q=g.integers(20,130); a[y:y+q]=np.roll(a[y:y+q],int(g.integers(-55,55)),1)
        nz=np.repeat(np.repeat(g.normal(0,1,(h//2,w//2)).astype(np.float32),2,0),2,1)
        a=(a*1.12*vig[:,:,None]+nz[:,:,None]*(.032 if ev else .02)+.008)*scan
        o=bpy.data.images.new('o',w,h); b=np.ones((h,w,4),np.float32); b[:,:,:3]=np.clip(a,0,1); o.pixels.foreach_set(b.ravel()); o.filepath_raw=FX+'%04d.png'%f; o.file_format='PNG'; o.save(); bpy.data.images.remove(o)
    print('POST OK',A)
VO=((0,4),(1,92),(2,193),(3,219),(4,286))      # sentence, frame
if A[0]=='sound':
    sr=48000; N=END*sr//FPS; t=np.arange(N)/sr; rng=np.random.default_rng(1); fx=np.zeros(N); vo=np.zeros(N); at=lambda f:int((f-1)/FPS*sr)
    def add(b,f,x,g=1): i=at(f); x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*g
    def lp(x,c,lo=0):
        F=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(F/(1+(q/c)**4)*(1-1/(1+(q/max(lo,1))**4)),len(x))
    dur=lambda s:np.arange(int(s*sr))/sr
    for i,f in VO:
        with wave.open(H+'/speech/%d.wav'%i) as wv: x=np.frombuffer(wv.readframes(wv.getnframes()),'<i2')/32768; r=wv.getframerate()
        x=np.interp(np.arange(int(len(x)*sr/r))*r/sr,np.arange(len(x)),x); loud=x[abs(x)>.05]; add(vo,f,x/np.sqrt((loud**2).mean())*.2,1.1 if i>2 else 1)
    end=at(LAST+1); alive=np.arange(N)<end; g=np.clip(t/22.5,0,1)
    fx+=.10*(np.sin(2*np.pi*41*t)+.7*np.sin(2*np.pi*43.3*t)+.4*np.sin(2*np.pi*61.5*t))*(.35+.9*g)*np.where(alive,1,.35)
    a=lp(rng.normal(0,1,N),420); fx+=.05*a/a.std()*(.6+.4*np.sin(t*.7))
    on=np.ones(N)
    for p,q in DARK: on[at(p):at(q)]=0
    fx+=.018*sum(np.sin(2*np.pi*100*k*t)/k for k in(1,2,3,5,7))*on*alive
    fx+=.026*sum(np.sin(2*np.pi*q*t+3*np.sin(2*np.pi*m*t)) for q,m in((523,5.1),(554,4.3),(587,6.2),(1109,5.7)))*np.clip((t-14.5)/6.5,0,1)**2*(np.arange(N)<at(508))
    d=dur(.5); clunk=np.sin(2*np.pi*75*d)*np.exp(-d*16)+.4*rng.normal(0,1,len(d))*np.exp(-d*70)
    for p,q in DARK: add(fx,p,clunk,.3 if p==240 else .5)
    d=dur(1.6); boom=np.sin(2*np.pi*(38*d+4.9*(1-np.exp(-d*9))))*np.exp(-d*2.4)
    for f,q in((252,.5),(351,.7),(434,.8)): add(fx,f,boom,q)
    d=dur(.22); st=lp(rng.normal(0,1,len(d))*np.exp(-d*28),260); st/=abs(st).max()
    for f in range(118,232,15): add(fx,f,st,.28)                       # my steps
    for f in(341,344,347,350,426,429,432): add(fx,f,st,.5)             # hers, in the dark
    for f in range(356,372,8): add(fx,f,st,.3)
    for f in range(508,520,2): add(fx,f,st,.85)
    d=dur(.3); hb=np.sin(2*np.pi*52*d)*np.exp(-d*18); f=258
    while f<506: add(fx,f,hb,.42); add(fx,f+4,hb,.3); f+=19 if f<350 else 15 if f<430 else 11
    d=dur(20/FPS); sc=sum(np.sign(np.sin(2*np.pi*q*d*(1+.05*d)))*(1+.4*np.sin(2*np.pi*33*d)) for q in(311,466,622,739,1244,1865,2489)); add(fx,521,(sc/sc.std()*.5+rng.normal(0,1,len(d))*.35)*np.minimum(1,d*150)*np.minimum(1,(d[-1]-d)*60),.62)
    for f in range(542,560,3): add(fx,f,st,.7)                         # running away
    d=dur(1.1); slam=(np.sin(2*np.pi*58*d)*np.exp(-d*9)+.7*lp(rng.normal(0,1,len(d)),1400)*np.exp(-d*22)*3); add(fx,562,slam,.9)
    d=dur(.12); lock=lp(rng.normal(0,1,len(d))*np.exp(-d*60),5000,900); lock/=abs(lock).max(); add(fx,570,lock,.3); add(fx,573,lock,.4)
    for f in(577,591,612,634): d=dur(.62); add(fx,f,lp(rng.normal(0,1,len(d)),2200,500)*np.sin(np.pi*d/.62)**2,.09)   # breathing
    d=dur(2.4); ring=lambda q:sum(np.sin(2*np.pi*q*k*d)*np.exp(-d*(2+k))/k for k in(1,2.76,5.4))
    for f in(598,664): add(fx,f,ring(659),.3); add(fx,f+12,ring(523),.3)
    env=np.convolve(abs(vo),np.ones(4800)/4800,'same'); duck=1-.45*np.clip(env/.08,0,1); m=fx*duck*.9
    L=np.tanh(1.1*(m+vo)); R=np.tanh(1.1*(np.roll(m,int(.007*sr))*.6+m*.4+vo)); pk=max(abs(L).max(),abs(R).max()); fade=np.clip((N-np.arange(N))/(sr*.5),0,1)
    with wave.open(H+'/sound.wav','wb') as wv: wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((np.stack([L,R],1)/pk*.89*fade[:,None]*32767).astype('<i2').tobytes())
    for i,f in VO: a=at(f+4); b=a+sr; print('speech/bed',i,round(float(np.sqrt((vo[a:b]**2).mean()/(m[a:b]**2).mean())),1))
    print('rms per s',[round(float(np.sqrt(((L[i*sr:(i+1)*sr]/pk*.89)**2).mean())),2) for i in range(30)])
if A[0]=='mix':
    R_=S.render; R_.resolution_x,R_.resolution_y,R_.resolution_percentage,R_.fps=1080,1920,100,FPS; S.frame_start,S.frame_end=1,END; S.view_settings.view_transform='Standard'
    Q=S.sequence_editor_create().strips; b=Q.new_effect(name='black',type='COLOR',channel=1,frame_start=1,length=END); b.color=(0,0,0)
    st=Q.new_image('video',FX+'0001.png',2,1)
    for f in range(2,LAST+1): st.elements.append('%04d.png'%f)
    st.frame_final_duration=LAST; Q.new_sound('sound',H+'/sound.wav',3,1)
    bold=bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf'); mono=bpy.data.fonts.load('C:/Windows/Fonts/consolab.ttf'); ch=[4]
    def text(s,a,b,x,y,size,col=(1,1,1,1),box=None,ft=None):
        T=Q.new_effect(name=s[:12],type='TEXT',channel=ch[0],frame_start=a,length=b-a+1); ch[0]=4+(ch[0]-3)%60
        T.text=s; T.font_size=size; T.color=col; T.location=(x,y); T.anchor_x=T.anchor_y=T.alignment_x='CENTER'; T.wrap_width=.88; T.font=ft or bold; T.use_shadow=True; T.blend_type='ALPHA_OVER'
        if box: T.use_box=True; T.box_color=box; T.box_margin=.016
    for i in range(-(-LAST//FPS)): text('03:07:%02d'%i,1+i*FPS,min(LAST,(i+1)*FPS),.5,.855,46,(.95,.95,.9,1),(0,0,0,.45),mono)
    k=(0,0,0,.6)
    for s,a,b in(('The woman in\napartment 13',5,43),('died six years ago.',44,90),('Tonight, at 3:07,',93,136),('someone rings\nmy doorbell.',137,192),('I step out.',194,218),("Nobody's here.",220,250),('Desanka?',287,322)): text(s,a,b,.5,.30,68,box=k)
    text('WHAT DO I DO?',601,END,.5,.68,104); text('A   Open the door',610,END,.5,.54,78,box=(.45,.02,.02,1)); text('B   Hide inside',620,END,.5,.44,78,box=(.10,.12,.16,1)); text('Comment A or B.\nYou decide what happens next.',632,END,.5,.325,48,(.85,.85,.85,1))
    if len(A)>1:
        for f in map(int,A[1].split(',')): S.frame_set(f); R_.filepath=H+'/test/m%04d.png'%f; R_.resolution_percentage=35; bpy.ops.render.render(write_still=True)
        sys.exit()
    im=R_.image_settings; im.media_type='VIDEO'; im.file_format='FFMPEG'; ff=R_.ffmpeg; ff.format='MPEG4'; ff.codec='H264'; ff.constant_rate_factor='HIGH'; ff.ffmpeg_preset='GOOD'; ff.gopsize=24; ff.audio_codec='AAC'; ff.audio_bitrate=192; ff.audio_mixrate=48000
    R_.use_file_extension=False; R_.filepath=H+'/E01_The_Doorbell.mp4'; bpy.ops.render.render(animation=True); print('MIX OK',os.path.getsize(R_.filepath))
