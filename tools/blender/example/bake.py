import bpy
for o in bpy.context.scene.objects: o.select_set(False)
T=[o for o in bpy.context.scene.objects if o.type in('MESH','CURVE','FONT') and (o.modifiers or o.type!='MESH') and not o.hide_render]
for o in T: o.select_set(True)
bpy.context.view_layer.objects.active=T[0]; bpy.ops.object.convert(target='MESH')
for o in list(bpy.data.objects):
    if o.name.startswith('rez'): bpy.data.objects.remove(o)
print('BAKED',len(T),'mods',sum(len(o.modifiers) for o in bpy.data.objects),'tris',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath.replace('hallway.blend','hallway_fast.blend'))
