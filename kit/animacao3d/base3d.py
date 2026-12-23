"""Base da animação 3D feita por código (Blender como módulo do Python, Cycles em CPU).

Aqui ficam só as peças reutilizáveis: materiais, formas, boneco com rosto, luz, câmera e gravação.
Cada peça tem uma pasta em cenas/ com roteiro.json (tempos, falas, legendas, sons) e cena.py (cenário e atuação).

Na cena:
    from base3d import *
    R = roteiro(__file__)
    ... TOMADAS_3D, monta(), atua(t, q) ...
    if __name__ == '__main__': rodar(globals())

Uso: python3 cena.py still <t1,t2,...> [largura] [amostras]          -> stills/t_XX.png
     python3 cena.py render <quadro_ini> <quadro_fim> [largura] [amostras] [pasta]
Variáveis de ambiente: FPS (padrão 24) e PASSO (grava 1 a cada N quadros).
Se a gravação cair, pode recomeçar do primeiro quadro de qualquer tomada.
"""
import bpy, json, math, os, random, sys, time
from mathutils import Vector, noise

KIT = os.path.dirname(os.path.abspath(__file__))
FPS = int(os.environ.get('FPS', 24)); PASSO = int(os.environ.get('PASSO', 1))
M, S = {}, {}          # materiais e objetos da cena


# ---------------------------------------------------------------- roteiro e bocas
# (largura, altura) por boca do Rhubarb Lip Sync
VIS = {'A': (1.0, .03), 'B': (1.0, .2), 'C': (1.0, .45), 'D': (1.08, .8), 'E': (.72, .6), 'F': (.45, .36),
       'G': (.9, .14), 'H': (.92, .42), 'X': None}
CUES, FALAS, TOMADAS = {}, {}, []


def roteiro(arquivo):
    """Lê o roteiro.json ao lado da cena e carrega as bocas de cada fala (voz/<arquivo>.json, do Rhubarb)."""
    pasta = os.path.dirname(os.path.abspath(arquivo)); R = json.load(open(f'{pasta}/roteiro.json')); R['pasta'] = pasta
    for k, f in R['falas'].items():
        FALAS[k] = (f['inicio'], f['arquivo'])
        CUES[k] = [(f['inicio'] + c['start'], f['inicio'] + c['end'], c['value']) for c in json.load(open(f"{pasta}/voz/{f['arquivo']}.json"))['mouthCues']]
    TOMADAS.extend((n, a, b) for n, a, b in R['tomadas'])
    return R


def visema(k, t):
    for a, b, v in CUES[k]:
        if a <= t < b:
            return VIS[v]
    return None


def ease(x):
    x = max(0., min(1., x))
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return a + (b - a) * x


def back_out(x, s=1.9):
    x = max(0., min(1., x)) - 1
    return x * x * ((s + 1) * x + s) + 1


# ---------------------------------------------------------------- materiais
def novo_mat(nome):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def massa(nome, cor, rug=.62, relevo=.25, escala=9, brilho=.35, sss=0.0):
    m, n, l = novo_mat(nome)
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1)
    b.inputs['Roughness'].default_value = rug
    b.inputs['Specular IOR Level'].default_value = brilho
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (.2, .12, .08)
        b.inputs['Subsurface Scale'].default_value = .15
    if relevo:
        tc = n.new('ShaderNodeTexCoord')
        a = n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = escala * 1.6; a.inputs['Detail'].default_value = 1.5
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = relevo; bp.inputs['Distance'].default_value = .05
        l.new(tc.outputs['Object'], a.inputs['Vector']); l.new(a.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return m


def emissivo(nome, cor, forca):
    m, n, l = novo_mat(nome)
    n.clear()
    e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (*cor, 1); e.inputs[1].default_value = forca
    l.new(e.outputs[0], o.inputs[0])
    return m, e


def filme(nome, relevo=.35, opac=.05):
    """Plástico filme: quase transparente, com vincos que brilham de leve."""
    m, n, l = novo_mat(nome)
    n.clear()
    o = n.new('ShaderNodeOutputMaterial'); mix = n.new('ShaderNodeMixShader')
    tr = n.new('ShaderNodeBsdfTransparent'); gl = n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .24
    ns = n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3.2; ns.inputs['Detail'].default_value = 1; ns.inputs['Distortion'].default_value = 1.6
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = relevo; bp.inputs['Distance'].default_value = .2
    fr = n.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = .2
    ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .42; ad.inputs[2].default_value = opac
    tc = n.new('ShaderNodeTexCoord')
    l.new(tc.outputs['Object'], ns.inputs['Vector']); l.new(ns.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], gl.inputs['Normal'])
    l.new(fr.outputs['Fresnel'], ad.inputs[0]); l.new(ad.outputs[0], mix.inputs[0])
    l.new(tr.outputs[0], mix.inputs[1]); l.new(gl.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], o.inputs[0])
    return m


# ---------------------------------------------------------------- malhas
def obj(nome, me, mat=None, pai=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    if mat is not None and hasattr(me, 'materials'):
        me.materials.append(mat)
    if pai:
        o.parent = pai
    o.location = loc
    return o


def malha(nome, v, f):
    me = bpy.data.meshes.new(nome); me.from_pydata(v, [], f); me.update()
    return me


def lisa(o):
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))


def aplicar(o):
    """Aplica os modificadores (sem operadores, que dependem de janela)."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    velho = o.data; o.modifiers.clear(); o.data = me
    if velho.users == 0:
        bpy.data.meshes.remove(velho)
    return o


def torto(o, amp, esc=1.3, sem=0):
    """Deforma de leve, para parecer feito à mão."""
    for v in o.data.vertices:
        p = v.co * esc + Vector((sem * 3.1, sem * 1.7, sem))
        v.co += Vector((noise.noise(p), noise.noise(p + Vector((9, 0, 0))), noise.noise(p + Vector((0, 9, 0))))) * amp


def caixa(nome, sx, sy, sz, mat, chanfro=.06, pai=None, loc=(0, 0, 0), amp=.0, sem=0, seg=4, base=False):
    x, y, z = sx / 2, sy / 2, sz / 2
    zb = 0 if base else -z; zt = sz if base else z
    v = [(-x, -y, zb), (x, -y, zb), (x, y, zb), (-x, y, zb), (-x, -y, zt), (x, -y, zt), (x, y, zt), (-x, y, zt)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = obj(nome, malha(nome, v, f), mat, pai, loc)
    b = o.modifiers.new('b', 'BEVEL'); b.width = chanfro; b.segments = seg; b.limit_method = 'NONE'
    aplicar(o)
    if amp:
        torto(o, amp, sem=sem)
    lisa(o)
    w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    return o


def esfera(nome, r, mat, pai=None, loc=(0, 0, 0), esc=(1, 1, 1), seg=32, anel=20, zmin=-1.):
    v, f = [], []
    for i in range(anel + 1):
        th = math.pi * i / anel
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            z = max(math.cos(th), zmin)
            v.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * z))
    for i in range(anel):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            f.append((a, a + seg, b + seg, b))
    o = obj(nome, malha(nome, v, f), mat, pai, loc)
    o.scale = esc
    lisa(o)
    return o


def calota(nome, r, mat, pai=None, loc=(0, 0, 0), seg=28, anel=10):
    """Meia esfera aberta (pálpebra), cúpula para +Z, com espessura."""
    v, f = [], []
    for i in range(anel + 1):
        th = (math.pi / 2) * i / anel
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            v.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
    for i in range(anel):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            f.append((a, a + seg, b + seg, b))
    o = obj(nome, malha(nome, v, f), mat, pai, loc)
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = r * .12; s.offset = 1
    aplicar(o); lisa(o)
    return o


def texto(nome, s, tam, mat, pai, loc, rot=(math.pi / 2, 0, 0), fonte='lilita', ext=.012, espac=1.):
    c = bpy.data.curves.new(nome, 'FONT'); c.body = s; c.size = tam; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    c.font = bpy.data.fonts.load(f'{KIT}/fontes/{fonte}.ttf', check_existing=True)
    c.extrude = ext; c.bevel_depth = .004; c.space_character = espac
    o = obj(nome, c, mat, pai, loc); o.rotation_euler = rot
    return o


# ---------------------------------------------------------------- personagens
class Boneco:
    """Corpo + olhos com pálpebra + sobrancelhas + boca trocada a cada quadro."""

    def __init__(s, nome, yface, zolho, dx, r, mat_palp, larg_boca, zboca, sobr=None, cores_boca=None):
        s.nome, s.yf, s.larg, s.zb, s.r = nome, yface, larg_boca, zboca, r
        s.raiz = bpy.data.objects.new(nome, None); bpy.context.scene.collection.objects.link(s.raiz)
        s.corpo = bpy.data.objects.new(nome + '_c', None); bpy.context.scene.collection.objects.link(s.corpo); s.corpo.parent = s.raiz
        s.olhos = []
        for sg in (-1, 1):
            e = bpy.data.objects.new(nome + '_o', None); bpy.context.scene.collection.objects.link(e)
            e.parent = s.corpo; e.location = (sg * dx, yface, zolho); e.scale = (1, .62, 1.08)
            esfera(nome + '_g', r, M['olho'], e)
            piv = bpy.data.objects.new(nome + '_p', None); bpy.context.scene.collection.objects.link(piv); piv.parent = e
            esfera(nome + '_pp', r * .5, M['pupila'], piv, (0, -r * .72, 0), (1, .62, 1), 20, 12)
            esfera(nome + '_b', r * .15, M['brilho'], piv, (-r * .17, -r * 1.03, r * .2), (1, .5, 1), 12, 8)
            cima = calota(nome + '_l1', r * 1.05, mat_palp, e); baixo = calota(nome + '_l2', r * 1.04, mat_palp, e)
            s.olhos.append((e, piv, cima, baixo))
        s.sobr = []
        if sobr:
            mt, comp, esp, alt = sobr
            for sg in (-1, 1):
                b = esfera(nome + '_s', 1, mt, s.corpo, (sg * dx, yface - .05, zolho + alt), (comp, esp, esp), 18, 12)
                torto(b, .25, 2.2, 3 + sg)
                s.sobr.append((b, sg, dx, zolho + alt))
        n = 28
        fmesh = [tuple(range(1, n + 1))]
        s.nb = n
        s.boca = obj(nome + '_boca', malha('boca', [(0, 0, 0)] + [(math.cos(i), 0, math.sin(i)) for i in range(n)], fmesh), M['boca'], s.corpo)
        s.lingua = obj(nome + '_ling', malha('ling', [(0, 0, 0)] + [(math.cos(i), 0, math.sin(i)) for i in range(n)], fmesh), M['lingua'], s.corpo)
        s.dentes = obj(nome + '_dent', malha('dent', [(0, 0, 0)] + [(math.cos(i), 0, math.sin(i)) for i in range(n)], fmesh), M['dente'], s.corpo)

    def _elipse(s, o, w, hc, hb, cx, cz, curva, y):
        co = [0.] * 3
        for i in range(s.nb):
            a = 2 * math.pi * i / s.nb
            c, d = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(c) ** .85, c)
            z = (hc if d > 0 else hb) * d
            z += curva * ((x / max(w, 1e-4)) ** 2 - .45) * w
            co += [cx + x, y, cz + z]
        o.data.vertices.foreach_set('co', co); o.data.update()

    vivo = 0.

    def pose(s, loc, rz=0, rx=0, ry=0, amassa=1., olhar=(0, 0), palp=.12, palp_b=.0, sobr=(0, 0), boca=None, repouso=(.8, .03, .3), curva=0., q=0):
        rnd = random.Random(hash((s.nome, q // 2)) & 0xffffff)
        j = lambda a: (rnd.random() - .5) * a * s.vivo
        s.raiz.location = (loc[0] + j(.008), loc[1] + j(.008), loc[2])
        s.raiz.rotation_euler = (rx + j(.012), ry + j(.014), rz + j(.012))
        s.raiz.scale = (1 / math.sqrt(amassa), 1 / math.sqrt(amassa), amassa)
        for e, piv, cima, baixo in s.olhos:
            piv.rotation_euler = (-olhar[1] * .75, 0, olhar[0] * .75)
            cima.rotation_euler = (lerp(-1.15, 1.5, palp), 0, 0)
            baixo.rotation_euler = (math.pi - lerp(-1.2, 1.5, palp_b), 0, 0)
        for b, sg, dx, z in s.sobr:
            b.location = (sg * dx, s.yf - .06, z + sobr[0]); b.rotation_euler = (0, sg * sobr[1], 0)
        if boca is None:
            w, h, cv = s.larg * repouso[0], s.larg * repouso[1], repouso[2]
        else:
            w, h, cv = s.larg * boca[0], s.larg * boca[1], curva
        y = s.yf - .022
        s._elipse(s.boca, w, h * .45 + .008, h * .75 + .008, 0, s.zb, cv, y)
        ab = h > s.larg * .3
        s.lingua.hide_render = not ab; s.dentes.hide_render = not ab
        if ab:
            s._elipse(s.lingua, w * .55, h * .22, h * .22, 0, s.zb - h * .46 + cv * -.45 * w, 0, y - .006)
            s._elipse(s.dentes, w * .66, h * .1, h * .12, 0, s.zb + h * .3 + cv * -.4 * w, cv * .5, y - .008)


def materiais_rosto():
    """Materiais que o Boneco usa. Chamar antes de criar personagens."""
    M['olho'] = massa('olho', (.93, .92, .88), .22, 0, brilho=.6)
    M['pupila'] = massa('pupila', (.012, .01, .012), .12, 0, brilho=.8)
    M['brilho'], _ = emissivo('brilho', (1, 1, 1), 1.6)
    M['boca'] = massa('boca', (.10, .012, .018), .5, 0)
    M['lingua'] = massa('lingua', (.72, .16, .18), .45, 0)
    M['dente'] = massa('dente', (.92, .9, .84), .35, 0)


# ---------------------------------------------------------------- luz
def area(nome, loc, alvo, tam, cor):
    d = bpy.data.lights.new(nome, 'AREA'); d.shape = 'DISK'; d.size = tam; d.color = cor; d.energy = 0
    o = bpy.data.objects.new(nome, d); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


# ---------------------------------------------------------------- câmera por tomada
def mundo(cor=(.01, .02, .05), forca=1):
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*cor, 1); w.node_tree.nodes['Background'].inputs[1].default_value = forca


def camera():
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.dof.use_dof = True; c.clip_start = .02
    S['cam'] = o


def tomada(t):
    return next((x for x in TOMADAS if x[1] <= t < x[2]), TOMADAS[-1])


def enquadra(t, tomadas3d):
    """Posiciona a câmera. tomadas3d[nome] = dict(pos, alvo, lente, pos2, alvo2, foco, inclina, fstop); os três últimos são opcionais."""
    nome, a, b = tomada(t); c = tomadas3d[nome]; x = ease((t - a) / (b - a))
    p = Vector(c['pos']).lerp(Vector(c.get('pos2', c['pos'])), x); alvo = Vector(c['alvo']).lerp(Vector(c.get('alvo2', c['alvo'])), x)
    o = S['cam']; o.location = p; o.rotation_euler = (alvo - p).to_track_quat('-Z', 'Y').to_euler()
    o.rotation_euler.rotate_axis('Z', c.get('inclina', 0))
    o.data.lens = c['lente']
    o.data.dof.focus_distance = c.get('foco') or (alvo - p).length - .35
    o.data.dof.aperture_fstop = c.get('fstop', .55)
    return nome, x


# ---------------------------------------------------------------- atuação e gravação
def pisca(t, momentos, dur=.17):
    return any(m <= t < m + dur for m in momentos)


def esconde(o, sim):
    if o.get('_esc') == sim:
        return
    o['_esc'] = sim
    for x in [o] + list(o.children_recursive):
        x.hide_render = sim


def config(larg, amostras):
    sc = bpy.context.scene; r = sc.render
    r.engine = 'CYCLES'; r.resolution_x = larg; r.resolution_y = larg * 16 // 9; r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'; r.use_persistent_data = True; r.threads_mode = 'AUTO'
    c = sc.cycles
    c.device = 'CPU'; c.samples = amostras; c.use_adaptive_sampling = False; c.use_light_tree = False
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 1; c.transparent_max_bounces = 6
    c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces_render = 1
    sc.world.light_settings.distance = 2.2; sc.world.light_settings.ao_factor = 1
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 6; c.blur_glossy = 1
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35
    sc.render.film_transparent = False


def assinatura():
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for o in bpy.data.objects:
        if o.type in ('MESH', 'FONT') and not o.hide_render:
            m = tuple(round(x, 4) for l in o.matrix_world for x in l)
            if o.name.split('.')[0].endswith(('_boca', '_ling', '_dent')):
                m += tuple(round(c, 4) for v in o.data.vertices for c in v.co)
            out[o.name] = m
    return out


def caixa_tela(nomes):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc = bpy.context.scene; x0 = y0 = 9; x1 = y1 = -9
    for n in nomes:
        o = bpy.data.objects.get(n)
        for c in o.bound_box:
            p = w2c(sc, S['cam'], o.matrix_world @ Vector(c))
            x0, x1, y0, y1 = min(x0, p.x), max(x1, p.x), min(y0, p.y), max(y1, p.y)
    return x0, y0, x1, y1


def grava(cena, i0, i1, larg, amostras, pasta):
    """Grava os quadros. Em cada tomada, o primeiro sai inteiro e os seguintes só redesenham a região que mudou.
    cena['INTEIRAS']: tomadas em que tudo muda (câmera andando); cena['LARGURAS']: quadro mais largo que a tela, para a câmera 2D passear."""
    import cv2, numpy as np
    sc = bpy.context.scene; r = sc.render; os.makedirs(pasta, exist_ok=True)
    atua, inteiras, larguras = cena['atua'], cena.get('INTEIRAS', ()), cena.get('LARGURAS', {})
    base = None; atual = None; tot = 0
    for q in range(i0, i1, PASSO):
        t = q / FPS + 1e-4; fp = f'{pasta}/f_{q:04d}.png'
        nome = tomada(t)[0]
        config(int(larg * larguras.get(nome, 1)), amostras); r.resolution_y = larg * 16 // 9
        a = time.time(); atua(t, q); bpy.context.view_layer.update()
        sig = assinatura()
        if nome != atual or nome in inteiras:
            r.use_border = False; r.filepath = '/tmp/r.png'; bpy.ops.render.render(write_still=True)
            base = cv2.imread('/tmp/r.png'); atual = nome; sig0 = sig; cx0 = {}; img = base; parte = 1.
        else:
            muda = [n for n in sig if sig0.get(n) != sig[n]] + [n for n in sig0 if n not in sig]
            if not muda:
                img = base; parte = 0.
            else:
                b1 = caixa_tela([n for n in muda if n in bpy.data.objects])
                atua(q0 / FPS + 1e-4, q0); bpy.context.view_layer.update(); b0 = caixa_tela(muda); atua(t, q); bpy.context.view_layer.update()
                m = .035
                x0, y0 = max(0, min(b0[0], b1[0]) - m), max(0, min(b0[1], b1[1]) - m); x1, y1 = min(1, max(b0[2], b1[2]) + m), min(1, max(b0[3], b1[3]) + m)
                if x1 - x0 < .02 or y1 - y0 < .02:   # o que mudou está fora da tela
                    cv2.imwrite(fp, base); print(f'>> quadro {q} ({nome}, fora da tela)', flush=True); continue
                r.use_border = True; r.use_crop_to_border = False
                r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
                r.filepath = '/tmp/r.png'; bpy.ops.render.render(write_still=True)
                novo = cv2.imread('/tmp/r.png'); H, W = base.shape[:2]
                k = np.zeros((H, W), np.float32); e = max(3, W // 110)
                k[int((1 - y1) * H) + e:int((1 - y0) * H) - e, int(x0 * W) + e:int(x1 * W) - e] = 1
                if x0 <= 0: k[int((1 - y1) * H) + e:int((1 - y0) * H) - e, :e + 1] = 1
                if x1 >= 1: k[int((1 - y1) * H) + e:int((1 - y0) * H) - e, -e - 1:] = 1
                k = cv2.blur(k, (e, e))[..., None]
                img = (novo * k + base * (1 - k)).round().astype(np.uint8); parte = (x1 - x0) * (y1 - y0)
        if parte == 1. and nome not in inteiras: q0 = q
        cv2.imwrite(fp + '.tmp.png', img); os.replace(fp + '.tmp.png', fp); d = time.time() - a; tot += d
        print(f'>> quadro {q} ({nome}, {parte:.0%} da tela) em {d:.1f}s, total {tot / 60:.1f} min', flush=True)


def rodar(cena):
    modo = sys.argv[1]; larg = int(sys.argv[3 if modo == 'still' else 4]) if len(sys.argv) > (3 if modo == 'still' else 4) else 540
    k = 4 if modo == 'still' else 5; am = int(sys.argv[k]) if len(sys.argv) > k else 8; pasta = cena['R']['pasta']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cena['monta']()
    if modo == 'still':
        config(larg, am); os.makedirs(f'{pasta}/stills', exist_ok=True)
        for t in [float(x) for x in sys.argv[2].split(',')]:
            a = time.time(); cena['atua'](t, int(round(t * FPS)))
            bpy.context.scene.render.filepath = f'{pasta}/stills/t_{t:05.2f}.png'; bpy.ops.render.render(write_still=True)
            print(f'>> {t:.2f}s em {time.time() - a:.1f}s', flush=True)
    else:
        grava(cena, int(sys.argv[2]), int(sys.argv[3]), larg, am, f"{pasta}/{sys.argv[6] if len(sys.argv) > 6 else 'quadros'}")
