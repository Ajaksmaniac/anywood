import bpy,os
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); S=bpy.context.scene; v=H+'/E01_The_Doorbell.mp4'
c=bpy.data.movieclips.load(v); print('VIDEO',tuple(c.size),c.frame_duration,c.fps)
Q=S.sequence_editor_create().strips; m=Q.new_movie('v',v,1,1); a=Q.new_sound('a',v,2,1); print('SOUND',a.content_duration)
R=S.render; R.resolution_x,R.resolution_y,R.resolution_percentage=270,480,100; S.view_settings.view_transform='Standard'; m.transform.scale_x=m.transform.scale_y=.25; I=[]
for f in(10,70,120,170,235,247,300,348,390,430,470,515,525,538,580,700):
    S.frame_set(f); R.filepath=H+'/test/p.png'; bpy.ops.render.render(write_still=True); i=bpy.data.images.load(R.filepath); I.append(np.array(i.pixels[:]).reshape(480,270,-1)[:,:,:3]); bpy.data.images.remove(i)
s=np.concatenate([np.concatenate(I[8:],1),np.concatenate(I[:8],1)],0); q=np.ones((*s.shape[:2],4),np.float32); q[:,:,:3]=s; o=bpy.data.images.new('o',s.shape[1],s.shape[0]); o.pixels.foreach_set(q.ravel()); o.filepath_raw=H+'/test/preview.png'; o.file_format='PNG'; o.save()
