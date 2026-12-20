# Cumbre (fictional climbing gym): a bouldering wall and loose holds.  blender -b -P render.py -- <test|all> <outdir>
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
from mathutils import Vector, noise
MODE, OUT = args()[:2]
random.seed(12)

def resin(name, hexcolor):
    """Gritty climbing resin, dusted with chalk on the faces that hands touch."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; I = nt.nodes['Principled BSDF'].inputs
    I['Roughness'].default_value = .62; I['Specular IOR Level'].default_value = .35
    pos = nt.nodes.new('ShaderNodeNewGeometry'); tex = nt.nodes.new('ShaderNodeTexCoord')
    def noise_tex(scale, detail=4):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
        nt.links.new(pos.outputs['Position'], n.inputs['Vector']); return n.outputs['Fac']
    def remap(v, a, b, c, d):
        r = nt.nodes.new('ShaderNodeMapRange'); r.clamp = True
        for k, x in (('From Min', a), ('From Max', b), ('To Min', c), ('To Max', d)): r.inputs[k].default_value = x
        nt.links.new(v, r.inputs['Value']); return r.outputs['Result']
    def mix(a, b_color, fac):
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'
        nt.links.new(fac, x.inputs['Factor']); x.inputs['B'].default_value = b_color
        if isinstance(a, tuple): x.inputs['A'].default_value = a
        else: nt.links.new(a, x.inputs['A'])
        return x.outputs['Result']
    base = srgb(hexcolor)
    speck = mix(base, tuple(c * .45 for c in base[:3]) + (1,), remap(noise_tex(38, 2), .56, .66, 0, 1))
    chalk = mix(speck, srgb('#f2efe8'), remap(noise_tex(2.6, 9), .55, .78, 0, .8))
    nt.links.new(chalk, I['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .55; bump.inputs['Distance'].default_value = .035
    nt.links.new(noise_tex(24), bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], I['Normal'])
    return m

COLOURS = {'coral': '#ff6b4a', 'moss': '#7fd4a0', 'sun': '#ffc93c', 'sky': '#3d8bfd', 'plum': '#8b5cf6', 'chalk': '#e9e5da'}
RESIN = {k: resin(k, v) for k, v in COLOURS.items()}
steel = mat('steel', '#8d9096', 1, .35); hole = mat('hole', '#0b0c0e', .4, .6)

def hold(name, kind, material, seed, size=1.0):
    """A bolt-on hold: a squashed noisy dome, shaped by kind."""
    g = empty(name)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    sx, sy, sz = {'jug': (1.15, .85, .62), 'crimp': (1.35, .42, .34), 'sloper': (1.15, 1.05, .55), 'pinch': (.55, 1.3, .6), 'foot': (.55, .48, .36)}[kind]
    off = Vector((seed * 7.3, seed * 3.1, seed))
    for v in bm.verts:
        p = v.co.copy()
        k = 1 + .34 * noise.noise(p * 1.15 + off) + .12 * noise.noise(p * 2.7 + off)
        x, y, z = p.x * sx * k, p.y * sy * k, max(p.z, -.05) * sz * k
        if kind == 'jug' and p.z > 0:
            # hollow out a lip to curl the fingers into
            d = math.hypot((p.x) / .75, (p.y - .38) / .42)
            z -= .42 * max(0, 1 - d * d)
        if kind == 'pinch' and p.z > 0: x *= 1 - .3 * math.exp(-(p.y * 2.2) ** 2)
        d = math.hypot(x, y + (.3 if kind == 'jug' else 0))
        if d < .2 and p.z > 0 and kind != 'foot': z -= .2 * (1 - (d / .2) ** 6)  # bolt recess
        v.co = (x, y, z)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(material)
    for p in me.polygons: p.use_smooth = True
    link(bpy.data.objects.new(name + '-body', me), g)
    if kind != 'foot':
        by = -.3 if kind == 'jug' else 0
        hit = max((v.co.z for v in me.vertices if math.hypot(v.co.x, v.co.y - by) < .12), default=.2)
        cyl('washer', .15, .06, (0, by, hit + .01), steel, g, 'z', .015)
        cyl('socket', .07, .03, (0, by, hit + .045), hole, g, 'z', .005, seg=6)
    g.scale = (size,) * 3
    return g

def show(objs):
    keep = set()
    for o in objs: keep |= {o, *o.children_recursive}
    for o in scene.collection.objects:
        if o.type not in ('LIGHT', 'CAMERA'): o.hide_render = o not in keep

# ---------- the wall ----------
wall = empty('wall')
ply = mat('wall', '#202c3b', 0, .82)
seam = mat('seam', '#111925', 0, .9)
mesh('panel', [(-24, -14, 0), (24, -14, 0), (24, 14, 0), (-24, 14, 0)], [(0, 1, 2, 3)], ply, wall, smooth=False)
for x in (-16, -8, 0, 8, 16):
    cyl('seam-v', .025, 28, (x + .4, 0, .0), seam, wall, 'y', 0)
for y in (-6, 2, 10):
    cyl('seam-h', .025, 48, (0, y + .3, .0), seam, wall, 'x', 0)
for ix in range(-18, 19):
    for iy in range(-11, 12):
        p = (ix * 1.25 + (.62 if iy % 2 else 0), iy * 1.2, .005)
        cyl('tnut', .065, .012, p, hole, wall, 'z', 0, seg=10)

def place(g, x, y, z, rz):
    g.location = (x, y, z); g.rotation_euler.z = math.radians(rz)

# x, y, kind, colour, size: a route per colour, denser away from the headline on the left
LAYOUT = [(3.4, -6.2, 'jug', 'coral', 1.0), (5.2, -3.4, 'pinch', 'coral', .9), (3.2, -.8, 'crimp', 'coral', .9), (5.6, 2.0, 'jug', 'coral', .95), (4.4, 5.2, 'sloper', 'coral', 1.0),
          (9.0, -5.0, 'sloper', 'moss', 1.25), (11.6, -2.2, 'jug', 'moss', 1.0), (9.6, 1.2, 'pinch', 'moss', 1.0), (12.2, 4.4, 'crimp', 'moss', 1.1),
          (-1.0, -6.6, 'foot', 'sun', 1.0), (.8, 4.2, 'jug', 'sun', .85), (7.4, 6.6, 'crimp', 'sun', 1.0), (14.2, .6, 'sloper', 'sun', .9), (-11.5, 6.3, 'pinch', 'sun', .8),
          (-13.4, -5.6, 'jug', 'sky', .9), (-9.8, -6.8, 'crimp', 'sky', .8), (14.0, -6.0, 'pinch', 'sky', 1.0), (15.0, 6.4, 'jug', 'sky', .85),
          (-14.6, 3.0, 'sloper', 'plum', .9), (-5.6, 7.0, 'foot', 'plum', 1.0), (7.2, -.6, 'foot', 'plum', 1.0), (13.2, -4.0, 'foot', 'plum', .9), (2.0, 1.8, 'foot', 'chalk', .9), (-6.0, -7.4, 'foot', 'chalk', .9), (7.6, -7.4, 'foot', 'chalk', 1.0)]
for i, (x, y, kind, colour, size) in enumerate(LAYOUT):
    h = hold(f'w{i}', kind, RESIN[colour], i + 1, size)
    place(h, x, y, .02, random.uniform(-40, 40)); h.parent = wall

LOOSE = [('jug', 'coral', 3), ('pinch', 'moss', 8), ('sloper', 'sun', 5), ('crimp', 'sky', 11), ('jug', 'plum', 21)]
loose = []
for i, (kind, colour, seed) in enumerate(LOOSE):
    loose.append(hold(f'hold-{colour}', kind, RESIN[colour], seed))

world(.28, color='#9fb4d0')
area((-10, 12, 11), 3400, 3, color=(1, .9, .8)); area((14, 4, 9), 900, 8, color=(.75, .85, 1)); area((2, -12, 10), 500, 10)
setup(look_name='AgX - Medium High Contrast')
test = MODE == 'test'
S_ = 24 if test else 96

show([wall])
view(0, 90, 60, (0, 0, 0), 100, ortho=30)
render(OUT, 'wall', 1100 if test else 2400, 620 if test else 1350, S_)
for g in loose:
    show([g]); place(g, 0, 0, 0, 18)
    view(-14, 58, 30, (0, 0, .25), 100, ortho=3.4)
    render(OUT, g.name, 300 if test else 520, 300 if test else 520, S_)
