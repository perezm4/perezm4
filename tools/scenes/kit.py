"""Small helpers to build and light miniature scenes in Blender with plain code."""
import bpy, json, math, os, random
from math import sin, cos, pi, radians, hypot, atan2
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from bpy_extras.object_utils import world_to_camera_view

FRAME, FRAMES = int(os.environ.get('FRAME', 0)), 4  # the scenes move in four steps, like stop motion
def beat(p=0.): return sin(2 * pi * (FRAME / FRAMES + p))
def hop(p=0.): return max(0., beat(p))


rnd = random.Random(7)


def lin(c): return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def rgb(h, k=1.): h = h.lstrip('#'); return tuple(lin(int(h[i:i + 2], 16) / 255) * k for i in (0, 2, 4))


# ---------------------------------------------------------------- materials
_mats = {}


def mat(
        name,
        color='#888888',
        rough=.6,
        metal=0.,
        emit=None,
        power=0.,
        vary=.05,
        vscale=3.,
        island=0.,
        bump=0.,
        bscale=25.,
        ribs=0.,
        rib=.35,
        coat=0.,
        glass=0.,
        sss=0.,
        spec=.5,
        alpha=1.):
    """One paint. vary: soft stains, island: each separate piece a bit different, bump: grain, ribs: corrugated iron."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes, t.links
    N.clear()
    out, p = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeBsdfPrincipled')
    L.new(p.outputs[0], out.inputs[0])
    I = p.inputs
    I['Roughness'].default_value = rough
    I['Metallic'].default_value = metal
    I['Coat Weight'].default_value = coat
    I['Specular IOR Level'].default_value = spec
    if glass:
        I['Transmission Weight'].default_value = glass
        I['IOR'].default_value = 1.2
    if alpha < 1:
        I['Alpha'].default_value = alpha
    if sss:
        I['Subsurface Weight'].default_value = sss
        I['Subsurface Radius'].default_value = (.25, .32, .4)
    if emit:
        I['Emission Color'].default_value = (*rgb(emit), 1)
        I['Emission Strength'].default_value = power
    co = N.new('ShaderNodeTexCoord').outputs['Object']
    hs = N.new('ShaderNodeHueSaturation')
    hs.inputs['Color'].default_value = (*rgb(color), 1)
    L.new(hs.outputs[0], I['Base Color'])
    val = None

    def math_(op, a, b=None):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for k, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                L.new(x, n.inputs[k])
        return n.outputs[0]
    if vary:
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = vscale
        n.inputs['Detail'].default_value = 4
        L.new(co, n.inputs['Vector'])
        val = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', n.outputs[0], .5), vary * 5), 1)
    if island:
        g = N.new('ShaderNodeNewGeometry')
        k = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', g.outputs['Random Per Island'], .5), island * 2), 1)
        val = math_('MULTIPLY', val, k) if val else k
    if val:
        L.new(val, hs.inputs['Value'])
    if emit and vary:  # the glow has stains too
        he = N.new('ShaderNodeHueSaturation')
        he.inputs['Color'].default_value = (*rgb(emit), 1)
        L.new(val, he.inputs['Value'])
        L.new(he.outputs[0], I['Emission Color'])
    h = None
    if ribs:
        s = N.new('ShaderNodeSeparateXYZ')
        L.new(co, s.inputs[0])
        h = math_('SINE', math_('MULTIPLY', math_('ADD', s.outputs[0], s.outputs[1]), 2 * pi / ribs))
    if bump:
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = bscale
        n.inputs['Detail'].default_value = 6
        L.new(co, n.inputs['Vector'])
    if h or bump:
        b = N.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = rib if h else bump
        b.inputs['Distance'].default_value = .05
        L.new(h or n.outputs[0], b.inputs['Height'])
        L.new(b.outputs[0], I['Normal'])
    _mats[name] = m
    return m


# ---------------------------------------------------------------- shapes
def arc(cx, cz, r, a0, a1, n=8): return [(cx + r * cos(radians(a0 + (a1 - a0) * i / n)), cz + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def rrect(x0, z0, x1, z1, tl=0, tr=None, br=None, bl=None, n=8):
    """Rounded rectangle, counter-clockwise from the bottom left."""
    tr, br, bl = (tl if q is None else q for q in (tr, br, bl))
    P = []
    P += arc(x0 + bl, z0 + bl, bl, 180, 270, n) if bl else [(x0, z0)]
    P += arc(x1 - br, z0 + br, br, 270, 360, n) if br else [(x1, z0)]
    P += arc(x1 - tr, z1 - tr, tr, 0, 90, n) if tr else [(x1, z1)]
    P += arc(x0 + tl, z1 - tl, tl, 90, 180, n) if tl else [(x0, z1)]
    return P


def area(P): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2


class Build:
    """Collects many simple pieces into one mesh, each with its paint."""
    def __init__(s, name='piece'): s.name, s.v, s.f, s.m, s.mats = name, [], [], [], []

    def add(s, V, F, m, T=None):
        if m.name not in s.mats:
            s.mats.append(m.name)
        k, b = s.mats.index(m.name), len(s.v)
        s.v += [tuple(T @ Vector(v)) if T else tuple(v) for v in V]
        s.f += [[b + i for i in f] for f in F]
        s.m += [k] * len(F)
        return s

    def box(s, x, y, z, w, d, h, m, rz=0, rx=0, ry=0, top=1.):
        """Centre of the base at (x, y, z). top < 1 narrows it upwards."""
        a, b = w / 2, d / 2
        V = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)] + [(q * top, r * top, h) for q, r in ((-a, -b), (a, -b), (a, b), (-a, b))]
        T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y')
        return s.add(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, T)

    def cyl(s, x, y, z, r, h, m, n=24, r2=None, rx=0, ry=0, rz=0):
        r2 = r if r2 is None else r2
        V = [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), 0) for i in range(n)]
        T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y')
        if r2 < 1e-4:
            return s.add(V + [(0, 0, h)], [tuple(range(n))[::-1]] + [(i, (i + 1) % n, n) for i in range(n)], m, T)
        V += [(r2 * cos(2 * pi * i / n), r2 * sin(2 * pi * i / n), h) for i in range(n)]
        return s.add(V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, T)

    def ball(s, x, y, z, r, m, sx=1, sy=1, sz=1, n=16, T=None):
        k = n // 2
        V = [(0, 0, -r * sz)] + [(r * sx * sin(pi * j / k) * cos(2 * pi * i / n), r * sy * sin(pi * j / k) *
                                  sin(2 * pi * i / n), -r * sz * cos(pi * j / k)) for j in range(1, k) for i in range(n)] + [(0, 0, r * sz)]
        F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + (j - 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n, 1 + j * n + i)
                                                               for j in range(1, k - 1) for i in range(n)] + [(1 + (k - 2) * n + i, 1 + (k - 2) * n + (i + 1) % n, len(V) - 1) for i in range(n)]
        return s.add(V, F, m, (T or Matrix.Identity(4)) if T else Matrix.Translation((x, y, z)))

    def shape(s, loops, a, b, m, plane='xz', T=None):
        """Outline with holes, extruded from a to b along the missing axis."""
        loops = [list(l) if (area(l) > 0) == (i == 0) else list(l)[::-1] for i, l in enumerate(loops)]
        put = (lambda p, q: (p[0], q, p[1])) if plane == 'xz' else (lambda p, q: (p[0], p[1], q)) if plane == 'xy' else (lambda p, q: (q, p[0], p[1]))
        P = [p for l in loops for p in l]
        n = len(P)
        V = [put(p, a) for p in P] + [put(p, b) for p in P]
        tri = tessellate_polygon([[Vector((x, y, 0)) for x, y in l] for l in loops])
        flip = plane == 'xz'
        F = []
        for t in tri:
            i, j, k = t
            if (P[j][0] - P[i][0]) * (P[k][1] - P[i][1]) - (P[k][0] - P[i][0]) * (P[j][1] - P[i][1]) < 0:
                j, k = k, j
            F += [(i, j, k), (n + i, n + k, n + j)] if flip else [(i, k, j), (n + i, n + j, n + k)]
        o = 0
        for l in loops:
            q = len(l)
            for i in range(q):
                u, w = o + i, o + (i + 1) % q
                F.append((u, n + u, n + w, w) if flip else (u, w, n + w, n + u))
            o += q
        if (b < a):
            F = [f[::-1] for f in F]
        return s.add(V, F, m, T)

    def tube(s, pts, r, m, n=8, closed=False, r2=None):
        P = [Vector(p) for p in pts]
        V, F, u = [], [], Vector((0, 0, 0))
        k = len(P)
        for i, p in enumerate(P):
            d = (P[(i + 1) % k] if closed or i < k - 1 else p) - (P[i - 1] if closed or i else p)
            d.normalize()
            u = u - d * u.dot(d)  # each ring turned like the one before, or the tube twists
            if u.length < 1e-3:
                u = d.cross(Vector((0, 0, 1))) if abs(d.z) < .95 else d.cross(Vector((1, 0, 0)))
            u.normalize()
            w = d.cross(u)
            q = r if r2 is None else r + (r2 - r) * i / (k - 1)
            V += [p + (u * cos(2 * pi * j / n) + w * sin(2 * pi * j / n)) * q for j in range(n)]
        for i in range(k if closed else k - 1):
            a, b = i * n, (i + 1) % k * n
            F += [(a + j, b + j, b + (j + 1) % n, a + (j + 1) % n) for j in range(n)]
        if not closed:
            F += [tuple(range(n)), tuple(range((k - 1) * n, k * n))[::-1]]
        return s.add(V, F, m)

    def done(s, bevel=.02, seg=2, angle=35, sub=0, lump=None, at=(0, 0, 0), rz=0, melt=0):
        me = bpy.data.meshes.new(s.name)
        me.from_pydata(s.v, [], s.f)
        for n in s.mats:
            me.materials.append(bpy.data.materials[n])
        me.polygons.foreach_set('material_index', s.m)
        me.polygons.foreach_set('use_smooth', [True] * len(s.f))
        me.update()
        me.set_sharp_from_angle(angle=radians(angle))
        o = bpy.data.objects.new(s.name, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = at
        o.rotation_euler[2] = rz
        if bevel:
            b = o.modifiers.new('b', 'BEVEL')
            b.width = bevel
            b.segments = seg
            b.limit_method = 'ANGLE'
            b.angle_limit = radians(angle)
            b.harden_normals = True
            b.use_clamp_overlap = True
        if melt:
            a = o.modifiers.new('m', 'REMESH')
            a.mode = 'VOXEL'
            a.voxel_size = melt
            a.use_smooth_shade = True
            a = o.modifiers.new('q', 'SMOOTH')
            a.factor = .8
            a.iterations = 9
        if sub:
            q = o.modifiers.new('s', 'SUBSURF')
            q.levels = q.render_levels = sub
        if lump:
            tx = bpy.data.textures.new('lump', 'CLOUDS')
            tx.noise_scale = lump[1]
            d = o.modifiers.new('d', 'DISPLACE')
            d.texture = tx
            d.strength = lump[0]
            d.mid_level = .5
            d.texture_coords = 'GLOBAL'
        return o


def copies(o, places):
    """The same object again at (x, y, z, turn, size)."""
    for x, y, z, rz, k in places:
        c = o.copy()
        bpy.context.scene.collection.objects.link(c)
        c.location = (x, y, z)
        c.rotation_euler = (0, 0, rz)
        c.scale = (k, k, k)


# ---------------------------------------------------------------- light, camera, picture
def lamp(x, y, z, color, power, size=.15, kind='POINT', **k):
    l = bpy.data.lights.new('l', kind)
    l.color = rgb(color)
    l.energy = power
    if kind == 'AREA':
        l.size = size
    else:
        l.shadow_soft_size = size
    for a, v in k.items():
        if a != 'aim':
            setattr(l, a, v)
    o = bpy.data.objects.new('l', l)
    o.location = (x, y, z)
    bpy.context.scene.collection.objects.link(o)
    if 'aim' in k:
        o.rotation_euler = (Vector(k['aim']) - o.location).to_track_quat('-Z', 'Y').to_euler()
    return o


def sun(az, el, color, power, soft=3.):
    """az: where it shines from, 0 = the viewer, 90 = the right."""
    l = bpy.data.lights.new('sun', 'SUN')
    l.color = rgb(color)
    l.energy = power
    l.angle = radians(soft)
    o = bpy.data.objects.new('sun', l)
    bpy.context.scene.collection.objects.link(o)
    a, e = radians(az), radians(el)
    o.rotation_euler = Vector((-sin(a) * cos(e), cos(a) * cos(e), -sin(e))).to_track_quat('-Z', 'Y').to_euler()


def sky(color, power, low=None):
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    o, b = t.nodes.new('ShaderNodeOutputWorld'), t.nodes.new('ShaderNodeBackground')
    t.links.new(b.outputs[0], o.inputs[0])
    b.inputs[1].default_value = power
    if not low:
        b.inputs[0].default_value = (*rgb(color), 1)
        return
    g, s, r = t.nodes.new('ShaderNodeTexCoord'), t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeValToRGB')
    t.links.new(g.outputs['Generated'], s.inputs[0])
    t.links.new(s.outputs[2], r.inputs[0])
    t.links.new(r.outputs[0], b.inputs[0])
    r.color_ramp.elements[0].color = (*rgb(low), 1)
    r.color_ramp.elements[1].color = (*rgb(color), 1)
    r.color_ramp.elements[1].position = .5


def camera(at, wide, pitch=30, yaw=45):
    """Orthographic, like a model on a table. pitch 30 and yaw 45 are the angles of the map."""
    c = bpy.data.cameras.new('c')
    c.type = 'ORTHO'
    c.ortho_scale = wide
    c.clip_end = 500
    o = bpy.data.objects.new('c', c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    p, y = radians(pitch), radians(yaw)
    d = Vector((sin(y) * cos(p), -cos(y) * cos(p), sin(p)))
    o.location = Vector(at) + d * 120
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return o


def picture(out, w, h, samples=64, exposure=0., look='AgX - Medium High Contrast', anchors=None, around=None):
    """anchors: points of the scene whose place in the picture is noted beside it. around: draw only the part that holds these points."""
    s = bpy.context.scene
    r = s.render
    r.engine = 'CYCLES'
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'METAL'
    pr.get_devices()
    for d in pr.devices:
        d.use = d.type == 'METAL'
    c = s.cycles
    c.device = 'GPU'
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .01
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 8
    c.sample_clamp_indirect = 6
    c.caustics_reflective = c.caustics_refractive = False
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.film_transparent = True
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    r.filepath = out
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = look
    s.view_settings.exposure = exposure
    bpy.context.view_layer.update()
    if around:
        q = [world_to_camera_view(s, s.camera, Vector(p)) for p in around]
        r.use_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = min(a.x for a in q), max(a.x for a in q), min(a.y for a in q), max(a.y for a in q)
    if anchors:
        json.dump({k: [[round(q.x * w, 2), round((1 - q.y) * h, 2)] for q in (world_to_camera_view(s, s.camera, Vector(p)) for p in P)]
                  for k, P in anchors.items()}, open(os.path.splitext(out)[0] + '.json', 'w'))
    bpy.ops.render.render(write_still=True)
