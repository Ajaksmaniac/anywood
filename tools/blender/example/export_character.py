# Stores the character and location from a baked scene: blender -b hallway_fast.blend -P export_character.py
import bpy,os
H=os.path.dirname(bpy.data.filepath); root=bpy.data.objects['FIGURA']; O=[root]+list(root.children_recursive)
for o in O: o.animation_data_clear()
root.location=(0,0,0); bpy.data.objects['GLAVA'].rotation_euler.y=0.4189
c=bpy.data.collections.new('LIK_desanka')
for o in O: c.objects.link(o)
bpy.data.libraries.write(os.path.join(H,'series','3-07','characters','desanka','look.blend'),{c},fake_user=True,compress=True)
for o in O: bpy.data.objects.remove(o)
bpy.data.collections.remove(c)
bpy.context.scene.camera.animation_data_clear()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'series','3-07','locations','hallway_floor_3.blend'),compress=True,copy=True)
print('EXPORTED',len(O))
