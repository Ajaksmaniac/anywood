import bpy,sys,os
a=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene; d=os.path.join(os.path.dirname(bpy.data.filepath),a[0])+os.sep
S.frame_start,S.frame_end=int(a[1]),int(a[2]); S.render.filepath=d+'####'; S.render.use_overwrite=False; S.render.image_settings.compression=5
bpy.ops.render.render(animation=True); print('ANIM OK')
