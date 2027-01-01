"""The look of a story ("look" in series.json), applied in Blender just before rendering. Load it after the .blend and before the render script:
blender -b scene.blend --python-exit-code 3 -P look.py -P anim.py -- frames 1 240
It finds series.json above the .blend, changes the open scene only in memory and prints LOOK OK. Never save the .blend after it.
  3d     as built, nothing changes
  pixel  rendered small, then reduced to few colours and enlarged with square pixels to the full size
  toon   flat shading in three steps and a dark outline
  clay   matte, slightly uneven surfaces; every picture is held for two frames, like stop motion"""
import json, os, shutil, struct, zlib
import bpy
import numpy as np
LOOKS = ('3d', 'pixel', 'toon', 'clay'); S = bpy.context.scene
def chosen():
    d = os.path.dirname(bpy.data.filepath)
    while d and d != os.path.dirname(d):
        p = os.path.join(d, 'series.json')
        if os.path.exists(p):
            with open(p, encoding='utf8') as f: k = json.load(f).get('look') or '3d'
            if k not in LOOKS: raise SystemExit('Unknown look in series.json: %s' % k)
            return k
        d = os.path.dirname(d)
    raise SystemExit('series.json was not found above the .blend')
def materials():
    """Every Principled shader of the scene: (material, tree, shader)."""
    for m in bpy.data.materials:
        if m.node_tree:
            for n in list(m.node_tree.nodes):
                if n.type == 'BSDF_PRINCIPLED' and n.outputs[0].is_linked: yield m, m.node_tree, n
def copy_input(t, a, b):
    if a.is_linked: t.links.new(a.links[0].from_socket, b)
    else: b.default_value = a.default_value
# ---- pixel
# The pictures are read and written here without bpy: making Blender images while an animation renders crashes it.
def read_png(p):
    with open(p, 'rb') as f: d = f.read()
    w, h, depth, kind = struct.unpack('>IIBB', d[16:26]); i = 8; z = b''
    if depth != 8 or kind != 2: raise RuntimeError('Expected an 8-bit RGB picture: ' + p)
    while i < len(d): n = struct.unpack('>I', d[i:i + 4])[0]; z += d[i + 8:i + 8 + n] if d[i + 4:i + 8] == b'IDAT' else b''; i += n + 12
    r = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, w * 3 + 1); out = np.zeros((h, w * 3), np.uint8); up = np.zeros(w * 3, np.uint8)
    for y in range(h):
        t, x = r[y, 0], r[y, 1:]
        if t == 1: x = (np.cumsum(x.reshape(w, 3).astype(np.int64), 0) & 255).astype(np.uint8).ravel()
        elif t == 2: x = x + up
        elif t > 2:
            c, u, v = x.tolist(), up.tolist(), [0] * (w * 3 + 3)      # v is shifted by one pixel
            for j in range(w * 3):
                a, b = v[j], u[j]
                if t == 3: q = (a + b) >> 1
                else:
                    e = u[j - 3] if j > 2 else 0; g = a + b - e; pa, pb, pc = abs(g - a), abs(g - b), abs(g - e); q = a if pa <= pb and pa <= pc else b if pb <= pc else e
                v[j + 3] = (c[j] + q) & 255
            x = np.array(v[3:], np.uint8)
        out[y] = up = x
    return out.reshape(h, w, 3)
def write_png(p, a):
    h, w = a.shape[:2]; r = np.zeros((h, w * 3 + 1), np.uint8); r[:, 1:] = a.reshape(h, -1); chunk = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    with open(p + '.part', 'wb') as f: f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(r.tobytes(), 6)) + chunk(b'IEND', b''))
    os.replace(p + '.part', p)
def pixel():
    R = S.render; W, H = R.resolution_x * R.resolution_percentage // 100, R.resolution_y * R.resolution_percentage // 100; k = max(2, round(min(W, H) / 216))      # 216 pixels on the short side
    R.resolution_x, R.resolution_y, R.resolution_percentage = -(-W // k), -(-H // k), 100; R.filter_size = .01; R.use_motion_blur = False
    B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 - .47
    R.image_settings.file_format, R.image_settings.color_mode, R.image_settings.color_depth = 'PNG', 'RGB', '8'
    def enlarge(p):
        a = read_png(p); h, w = a.shape[:2]
        if (w, h) == (W, H): return
        a = a.astype(np.float32) / 255; a = np.clip(np.round(a * 11 + np.tile(B, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * .35) / 11, 0, 1)      # 12 steps per colour, with a light pattern instead of smooth transitions
        write_png(p, np.repeat(np.repeat((a * 255).astype(np.uint8), k, 0), k, 1)[:H, :W])
    return enlarge
# ---- toon
# The light is cut into three steps of brightness and keeps its colour, slightly weaker.
def toon():
    for m, t, n in materials():
        if n.inputs['Emission Strength'].default_value > 0 and not n.inputs['Emission Strength'].is_linked and max(n.inputs['Emission Color'].default_value[:3]) > 0: continue      # lamps and screens keep shining
        if n.inputs['Transmission Weight'].default_value > .5 or n.inputs['Alpha'].is_linked or n.inputs['Alpha'].default_value < 1: continue
        N = t.nodes.new; d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); g = N('ShaderNodeShaderToRGB'); v = N('ShaderNodeSeparateColor'); v.mode = 'HSV'; r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; q = r.color_ramp.elements
        q[0].position, q[0].color = 0, (.05, .05, .07, 1); q[1].position, q[1].color = .07, (.38, .38, .42, 1); e = q.new(.35); e.color = (1, 1, 1, 1)
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; tint = N('ShaderNodeHueSaturation'); tint.inputs['Saturation'].default_value = 1.25; tint.inputs['Value'].default_value = 1.1; em = N('ShaderNodeEmission'); c = N('ShaderNodeCombineColor'); c.mode = 'HSV'; z = N('ShaderNodeMath'); z.operation = 'MULTIPLY'; z.inputs[1].default_value = .65
        L = t.links.new; L(d.outputs[0], g.inputs[0]); L(g.outputs[0], v.inputs[0]); L(v.outputs[2], r.inputs[0]); copy_input(t, n.inputs['Base Color'], tint.inputs['Color']); L(tint.outputs[0], x.inputs[6]); L(v.outputs[0], c.inputs[0]); L(v.outputs[1], z.inputs[0]); L(z.outputs[0], c.inputs[1]); L(r.outputs[0], c.inputs[2]); L(c.outputs[0], x.inputs[7]); L(x.outputs[2], em.inputs[0])
        for l in list(n.outputs[0].links): L(em.outputs[0], l.to_socket)
    ink = bpy.data.materials.new('LOOK_ink'); ink.use_backface_culling = True; t = ink.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.008, .007, .012, 1); t.links.new(em.outputs[0], o.inputs[0])
    ink.use_backface_culling_shadow = True
    for ob in S.objects:
        if ob.type != 'MESH' or ob.hide_render or not ob.data.polygons: continue
        big = max(ob.dimensions); flat = min(ob.dimensions)
        if big > 6 or flat < big * .004: continue                              # rooms and sheets get no outline
        if not ob.data.materials: ob.data.materials.append(None)
        if ob.data.materials[-1] != ink: ob.data.materials.append(ink)
        s = ob.modifiers.new('LOOK_outline', 'SOLIDIFY'); s.offset = 1; s.thickness = min(.008, max(.0015, big * .006)) / max(1e-6, max(abs(x) for x in ob.matrix_world.to_scale())); s.use_flip_normals = True; s.use_rim = False; s.material_offset = 99; s.use_quality_normals = True
# ---- clay
def clay():
    for m, t, n in materials():
        if n.inputs['Transmission Weight'].default_value > .5: continue
        n.inputs['Metallic'].default_value = 0
        for l in [l for i in ('Roughness', 'Metallic') for l in n.inputs[i].links]: t.links.remove(l)
        n.inputs['Roughness'].default_value = .78; N = t.nodes.new; c = N('ShaderNodeTexCoord'); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 20; z.inputs['Detail'].default_value = 3; big = N('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 7
        a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .35; b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = .02
        L = t.links.new; L(c.outputs['Object'], z.inputs['Vector']); L(c.outputs['Object'], big.inputs['Vector']); L(z.outputs[0], a.inputs[0]); L(big.outputs[0], a.inputs[2]); L(a.outputs[0], b.inputs['Height'])
        if n.inputs['Normal'].is_linked: L(n.inputs['Normal'].links[0].from_socket, b.inputs['Normal'])
        L(b.outputs[0], n.inputs['Normal'])
    S.render.use_motion_blur = False
    def hold(p):
        f = S.frame_current; q = S.render.frame_path(frame=f + 1)
        if f % 2 and f < S.frame_end and p != q and animating[0] and not os.path.exists(q): shutil.copyfile(p, q + '.part'); os.replace(q + '.part', q)      # the even frame exists now, so Blender skips it
    return hold
animating = [False]; look = chosen(); after = {'pixel': pixel, 'toon': toon, 'clay': clay}.get(look, lambda: None)()
if after:
    def written(scene, *_):
        p = bpy.path.abspath(scene.render.filepath); q = scene.render.frame_path(frame=scene.frame_current); animating[0] = '#' in p or p.endswith((os.sep, '/')) or not os.path.exists(p)
        after(q if animating[0] else p)
    bpy.app.handlers.render_write.append(written)
print('LOOK OK:', look)
