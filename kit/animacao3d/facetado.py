"""Formas facetadas (poucas faces, normais chapadas, três tons vizinhos sorteados face a face)."""
import base3d
from base3d import *

_cal = base3d.calota


def _calota(nome, r, mat, pai=None, loc=(0, 0, 0), seg=28, anel=10):      # pálpebra com faces à mostra
    o = _cal(nome, r * 1.03, mat, pai, loc, 9, 4)
    o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    return o


base3d.calota = _calota


def hexa(h):
    """Cor da tela (#rrggbb) para a cor linear do Blender."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def tinta(nome, h, rug=.6, brilho=.3, metal=0.):
    """Cria nome, nome~1 e nome~2: o tom e dois vizinhos."""
    cor = hexa(h)
    for i, k in enumerate((1., .90, 1.10)):
        m = M[nome + ('' if i == 0 else f'~{i}')] = massa(nome + str(i), tuple(min(1, x * k) for x in cor), rug, 0, brilho=brilho)
        m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = metal
    return M[nome]


def faces(o, nome, sem=0):
    o.modifiers.clear()
    o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    o.data.materials.clear()
    for s in ('', '~1', '~2'):
        o.data.materials.append(M[nome + s])
    r = random.Random(sem + len(o.data.polygons))
    o.data.polygons.foreach_set('material_index', [r.choice((0, 0, 1, 2)) for _ in o.data.polygons])
    o.data.update()
    return o


def aneis(nome, lista, cor, pai=None, loc=(0, 0, 0), n=11, jit=.0, sem=0, quad=2.3, fecha=(True, True)):
    """Sólido por anéis: lista de (z, meia largura, y da frente, y de trás[, x do centro])."""
    r = random.Random(sem); v, f = [], []
    for k, an in enumerate(lista):
        z, w, yf, yb = an[:4]; cx = an[4] if len(an) > 4 else 0
        for j in range(n):
            a = 2 * math.pi * (j + .5 * (k % 2)) / n + math.pi / 2
            c, s = math.cos(a), math.sin(a); q = (abs(c) ** quad + abs(s) ** quad) ** (-1 / quad)
            jj = lambda: (r.random() - .5) * jit
            v.append((cx + w * q * c + jj(), (yf + yb) / 2 + (yb - yf) / 2 * q * s + jj(), z + jj()))
    for k in range(len(lista) - 1):
        for j in range(n):
            a, b, c, d = k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j
            f += [(a, b, d), (b, c, d)] if k % 2 == 0 else [(a, b, c), (a, c, d)]
    if fecha[0]: f.append(tuple(range(n - 1, -1, -1)))
    if fecha[1]: f.append(tuple(range((len(lista) - 1) * n, len(lista) * n)))
    return faces(obj(nome, malha(nome, v, f), M[cor], pai, loc), cor, sem)


def bola(nome, r, cor, pai=None, loc=(0, 0, 0), esc=(1, 1, 1), sem=0, amp=0., seg=7, anel=5):
    o = esfera(nome, r, M[cor], pai, loc, esc, seg, anel)
    if amp: torto(o, amp, 2.1, sem)
    o.rotation_euler = (sem * 1.3, sem * .7, sem * 2.1)
    return faces(o, cor, sem)


def bloco(nome, sx, sy, sz, cor, pai=None, loc=(0, 0, 0), rot=(0, 0, 0), afina=1., ch=None):
    """Caixa; afina: escala do topo."""
    o = caixa(nome, sx, sy, sz, M[cor], ch if ch is not None else min(sx, sy, sz) * .12, pai, loc, seg=1)
    for v in o.data.vertices:
        if v.co.z > 0: v.co.x *= afina; v.co.y *= afina
    o.rotation_euler = rot
    return faces(o, cor, int(sx * 100))


def tubo(nome, r1, r2, cor, pai=None, n=6, bojo=0.):
    """Segmento de (0,0,0) a (0,0,1), para esticar entre dois pontos (ligar)."""
    cam = [(0, r1), (.45, (r1 + r2) / 2 * (1 + bojo)), (1, r2)]
    v = [(r * math.cos(2 * math.pi * (j + .5 * (k % 2)) / n), r * math.sin(2 * math.pi * (j + .5 * (k % 2)) / n), z) for k, (z, r) in enumerate(cam) for j in range(n)]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(2 * n, 3 * n))]
    for k in range(2):
        for j in range(n):
            a, b, c, d = k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j
            f += [(a, b, d), (b, c, d)]
    return faces(obj(nome, malha(nome, v, f), M[cor], pai), cor, n)


def fio(nome, pts, r, cor, pai=None, fecha=False):
    """Linha grossa por pontos (armação, cordão, mecha)."""
    c = bpy.data.curves.new(nome, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 0; c.resolution_u = 2
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = fecha
    o = obj(nome, c, M[cor], pai)                       # vira malha, para a gravação por partes perceber quando se mexe
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o); return obj(nome, me, None, pai)


def letra(nome, s, tam, pai, loc, rot=(math.pi / 2, 0, 0), cor='tinta', fonte='baloo'):
    o = texto(nome, s, tam, M[cor], pai, loc, rot, fonte, 0); o.data.bevel_depth = 0
    return o


def vazio(nome, pai=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(nome, None); bpy.context.scene.collection.objects.link(o); o.parent = pai; o.location = loc; o.rotation_euler = rot
    return o


def ligar(o, a, b, r=1.):
    """Estica um tubo de a até b."""
    d = Vector(b) - Vector(a); o.location = a; o.scale = (r, r, d.length); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def dois_ossos(a, h, l1, l2, dobra):
    """Cotovelo entre a e h; dobra: para que lado ele aponta. Devolve (cotovelo, h alcançado)."""
    a, h, db = Vector(a), Vector(h), Vector(dobra); d = h - a; m = (l1 + l2) * .995
    if d.length > m: h = a + d.normalized() * m; d = h - a
    D = d.length; u = d / D; k = max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D)))
    n = db - u * db.dot(u)
    return a + u * l1 * k + n.normalized() * l1 * math.sqrt(1 - k * k), h
