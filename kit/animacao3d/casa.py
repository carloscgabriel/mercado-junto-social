"""A cozinha de "Consta em Ata" e os objetos que o elenco segura.

Todo objeto de mão nasce com a origem no meio do cabo e o eixo Z apontando para a ponta útil: é o que Gente.segura() espera.
"""
from facetado import *
from mathutils import Matrix, Euler


def materiais_casa():
    for k, h, r, b in (('mesa', '#b9794a', .5, .35), ('mesa2', '#8a5230', .6, .2), ('parede', '#2f6f78', .8, .15), ('azulejo', '#e9e2cf', .35, .5), ('gelad', '#e7dcc4', .4, .5), ('puxador', '#a9a294', .3, .6),
                       ('madeira', '#a8693a', .6, .25), ('azul_p', '#3f78c2', .4, .4), ('ima', '#d8453b', .4, .4), ('prato', '#f4f1ea', .25, .6), ('metal', '#aeb6bd', .32, .7), ('queimado', '#2a130b', .22, .8),
                       ('cabo', '#c23a34', .4, .4), ('quadro', '#7b4a2c', .6, .3), ('regua', '#e9b93a', .4, .4), ('calda', '#c4571a', .08, .9), ('aro', '#2c2a33', .35, .5), ('lamina', '#d5dbe0', .16, .9)):
        tinta(k, h, r, b, .55 if k in ('metal', 'lamina') else 0.)
    m, n, l = novo_mat('vidro'); n.clear(); o = n.new('ShaderNodeOutputMaterial'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .14
    a, b = n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeBsdfGlossy'); a.inputs[0].default_value = (.86, .96, 1, 1); b.inputs['Roughness'].default_value = .08
    l.new(a.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0]); M['vidro'] = m


def cozinha():
    bloco('mesa', 6.4, 3.4, .16, 'mesa', None, (0, -1.15, -.08), ch=.03)
    for i in range(5): bloco('tabua', .02, 3.42, .012, 'mesa2', None, (-2.2 + i * 1.1, -1.15, .001), ch=.001)
    bloco('parede', 9, .2, 8, 'parede', None, (0, 3.0, 2), ch=.01)
    for i in range(14):
        for j in range(4): bloco('azj', .52, .04, .52, 'azulejo', None, (-3.6 + i * .56, 2.88, -.3 + j * .56), ch=.02)
    gl = vazio('gelad', None, (-1.55, 2.35, 0))
    bloco('g1', 1.5, 1.0, 5.4, 'gelad', gl, (0, 0, .7), ch=.14); bloco('g2', 1.52, 1.02, .05, 'puxador', gl, (0, 0, 2.05), ch=.01); bloco('g3', .07, .1, .8, 'puxador', gl, (.6, -.55, 2.65), ch=.03)
    for x, z, w, h, r in ((-.12, 2.72, .62, .80, .03), (.22, 1.55, .40, .46, -.05), (-.34, 1.50, .42, .55, .04)):     # avisos do Valdir
        bloco('av', w, .015, h, 'papel', gl, (x, -.52, z), (0, r, 0), ch=.004); bola('im', .05, 'ima', gl, (x, -.54, z + h * .42), (1, .5, 1))
        for k in range(int(h / .11) - 2): bloco('li', w * (.72 if k % 3 else .5), .01, .022, 'cinza', gl, (x, -.532, z + h * .15 - k * .10), (0, r, 0), ch=.002)
    letra('reg', 'REGIMENTO', .11, gl, (-.12, -.532, 2.955), (math.pi / 2, .03, 0))
    bloco('pr', 1.7, .4, .07, 'madeira', None, (1.75, 2.7, 3.05), ch=.02)
    for x, c, h, r in ((1.2, 'ima', .42, .15), (1.55, 'pudim', .34, .15), (1.95, 'azul_p', .46, .16), (2.35, 'metal', .3, .16)):
        aneis('pt', [(0, r, -r, r), (.02, r, -r, r), (h - .02, r, -r, r), (h, r, -r, r)], c, None, (x, 2.62, 3.09), n=9)
        aneis('tp', [(0, r * 1.06, -r * 1.06, r * 1.06), (.01, r * 1.06, -r * 1.06, r * 1.06), (.06, r * 1.06, -r * 1.06, r * 1.06), (.07, r, -r, r)], 'madeira', None, (x, 2.62, 3.09 + h), n=9)


def luzes():
    for k, p, a, tam, cor, e in (('key', (-3.6, -4.6, 5.0), (0, .2, 1.4), 2.0, (1, .90, .76), 560), ('fill', (4.0, -4.6, 2.2), (0, .2, 1.3), 3.4, (.62, .82, 1), 120), ('rim', (2.6, 2.4, 4.6), (0, .2, 1.8), 1.4, (1, .80, .55), 330),
                                 ('rim2', (-2.8, 2.2, 4.0), (0, .2, 1.8), 1.2, (.55, .85, 1), 190), ('mesa_luz', (.2, -1.6, 3.4), (0, -.9, 0), .8, (1, .92, .8), 60)):
        S[k] = area(k, p, a, tam, cor); S[k].data.energy = e
    mundo((.42, .55, .66), .42)


# ---------------------------------------------------------------- mesa
def prato(loc=(0, 0, 0)):
    p = vazio('prato', None, loc); n = 16
    aneis('p1', [(0, .30, -.30, .30), (.03, .42, -.42, .42), (.075, .60, -.60, .60), (.085, .585, -.585, .585), (.045, .40, -.40, .40)], 'prato', p, n=n, quad=2)
    aneis('p2', [(.078, .562, -.562, .562), (.088, .555, -.555, .555)], 'azul_p', p, n=n, quad=2, fecha=(False, False))
    aneis('p3', [(.044, .33, -.30, .30), (.052, .30, -.27, .27)], 'caramelo', p, n=11, jit=.02)
    return p


def fatia(nome, ang, pai=None, k=3, furos=5):
    """Fatia de pudim de ang radianos: ponta para trás (+Y), casca para a frente, origem no meio da base."""
    s = vazio(nome, pai); c = .60
    def setor(r0, r1, z0, z1, d=0.):
        v, f = [], []
        for i in range(k + 1):
            a = -ang / 2 - d + (ang + 2 * d) * i / k
            for r, z in ((r0, z0), (r1, z0), (r1 * .94, z1), (r0 * 1.10, z1)): v.append((r * math.sin(a), c - r * math.cos(a), z))
        for i in range(k):
            b = i * 4; f += [(b + q, b + (q + 1) % 4, b + 4 + (q + 1) % 4, b + 4 + q) for q in range(4)]
        return v, f + [(3, 2, 1, 0), tuple(k * 4 + q for q in range(4))]
    v, f = setor(.26, .92, 0, .40); faces(obj(nome + '_u', malha('pu', v, f), M['pudim'], s), 'pudim', 1)
    v, f = setor(.275, .885, .397, .45); faces(obj(nome + '_c', malha('ca', v, f), M['caramelo'], s), 'caramelo', 1)
    r = random.Random(int(ang * 100))
    for i in range(max(1, int(ang * 4))):
        a = -ang / 2 + ang * (i + .5) / max(1, int(ang * 4)); h = r.uniform(.12, .30)
        bola(nome + '_g', .04, 'caramelo', s, (.885 * math.sin(a), c - .885 * math.cos(a), .43 - h / 2), (1, .6, h * 13), 0, 0)
    for i in range(furos):                                                       # furinhos na face cortada
        for sg in (-1, 1):
            q = r.uniform(.38, .82); a = sg * ang / 2; bola(nome + '_f', r.uniform(.012, .022), 'caramelo', s, (q * math.sin(a) + sg * .001, c - q * math.cos(a), r.uniform(.07, .34)), (1, 1, 1), 1, 0, 5, 3)
    return s


def arruma(o, centro, rot, a, afasta=0., tomba=0., c=.60):
    """Põe uma fatia no prato: a é o ângulo dela dentro do pedaço de antes do corte; afasta: distância do corte."""
    q = rot + a; pc = Vector(centro) + Matrix.Rotation(rot, 3, 'Z') @ Vector((0, c, 0)); sg = 1 if a > 0 else -1 if a < 0 else 0
    o.location = pc + Matrix.Rotation(q, 3, 'Z') @ Vector((sg * afasta, -c, 0)); o.rotation_euler = (0, tomba, q)
    return Matrix.Translation(o.location) @ Euler(o.rotation_euler).to_matrix().to_4x4()


PONTA = (4.32, .26)          # escorrido da frente, de onde pinga a gota


def ponta_da_forma(o):
    """Onde a gota nasce, no mundo."""
    a, h = PONTA; r = .632 - (h + .035) * .19; return Vector(o.location) + Vector((r * math.cos(a), r * math.sin(a), .455 - h - .045)) * o.scale.x


def forma(loc=(0, 0, 0), esc=1.):
    """Forma de pudim com a calda queimada e a colher de pau grudada."""
    p = vazio('forma', None, loc); p.scale = (esc,) * 3; n = 16
    aneis('f1', [(0, .44, -.44, .44), (.42, .58, -.58, .58), (.45, .64, -.64, .64), (.47, .64, -.64, .64), (.47, .555, -.555, .555), (.10, .42, -.42, .42), (.08, .16, -.16, .16), (.50, .10, -.10, .10), (.50, .07, -.07, .07)], 'metal', p, n=n, quad=2)
    aneis('f2', [(.10, .43, -.43, .43), (.17, .455, -.455, .455), (.18, .20, -.2, .2), (.12, .15, -.15, .15)], 'queimado', p, n=n, jit=.02, quad=2)
    r = random.Random(2)
    for i in range(12):                                                          # crosta por dentro; por fora, escorridos que descem da borda
        a = i * math.pi / 6 + r.uniform(-.13, .13); h = r.uniform(.12, .36)
        if i == 8: a, h = PONTA
        bola('cr', .06, 'queimado', p, (.455 * math.cos(a), .455 * math.sin(a), .43 - h * .54), (.9, .9, h * 9), 0, .1)
        w = r.uniform(.040, .062); d = aneis('ce', [(-h - .035, w * .35, -.012, .012), (-h, w * .80, -.024, .024), (-h * .72, w * .55, -.020, .020), (-h * .25, w * .72, -.022, .022), (.0, w * 1.7, -.030, .034), (.035, w * 1.4, -.03, .05)], 'queimado', p, ((.632) * math.cos(a), (.632) * math.sin(a), .455), n=7, quad=2)
        d.rotation_euler = (-.19, 0, a + math.pi / 2)
        bola('cb', .07, 'queimado', p, (.60 * math.cos(a + .26), .60 * math.sin(a + .26), .475), (1.5, 1.2, .35), 0, .1)
    cp = vazio('colherpau', p, (.13, -.02, .15), (.10, .48, -.25)); t = tubo('cp1', .036, .030, 'madeira', cp); t.scale = (1, 1, .95); bola('cp2', .11, 'madeira', cp, (0, 0, -.03), (1, .5, 1.35)); bola('cp3', .13, 'queimado', cp, (0, 0, -.04), (1, .6, 1), 2, .2)
    return p


def gota(nome='gota'):
    g = bola(nome, .05, 'calda', None, (0, 0, 0), (.8, .8, 1.35), 1); g.rotation_euler = (0, 0, 0); return g


# ---------------------------------------------------------------- objetos de mão
def faca():
    """Lâmina no plano XZ, corte para +X."""
    p = vazio('faca'); bloco('k1', .062, .05, .36, 'cabo', p, (0, 0, 0), ch=.015)
    for z in (-.09, .05): bola('kr', .014, 'metal', p, (0, -.026, z), (1, .5, 1))
    v = [(-.040, 0, .18), (.055, 0, .19), (.062, 0, .66), (.02, 0, .77), (-.040, 0, .70)]
    o = obj('k2', malha('k2', v, [(0, 1, 2, 3, 4)]), M['lamina'], p); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .014; s.offset = 0; aplicar(o); return p


def colher():
    """Concha virada para -Y, com a ponta útil em z=.36."""
    p = vazio('colher'); bloco('w1', .042, .022, .46, 'colher', p, (0, 0, .0), ch=.008); bloco('w0', .060, .024, .12, 'colher', p, (0, 0, -.22), ch=.01)
    aneis('w2', [(.20, .022, -.012, .012), (.27, .075, -.030, .020), (.36, .100, -.036, .034), (.46, .085, -.032, .024), (.52, .035, -.018, .010)], 'colher', p, n=8)
    return p


def caneta(cor='caneta1'):
    p = vazio('caneta'); t = tubo('n1', .024, .024, cor, p); t.location.z = -.44; t.scale = (1, 1, .60); t = tubo('n2', .022, .004, 'aro', p); t.location.z = .16; t.scale = (1, 1, .085)
    bloco('n3', .012, .014, .15, 'aro', p, (0, .030, -.34), ch=.004); return p


def lupa():
    """Cabo em baixo, aro em z=.58, vidro no plano XZ."""
    p = vazio('lupa'); t = tubo('u2', .040, .050, 'quadro', p); t.location.z = -.20; t.scale = (1, 1, .42); t = tubo('u4', .026, .022, 'dourado', p); t.location.z = .20; t.scale = (1, 1, .11)
    fio('u1', [(.27 * math.cos(i * math.pi / 8), 0, .58 + .27 * math.sin(i * math.pi / 8)) for i in range(16)], .034, 'aro', p, True)
    fio('u5', [(.245 * math.cos(i * math.pi / 8), -.012, .58 + .245 * math.sin(i * math.pi / 8)) for i in range(16)], .014, 'dourado', p, True)
    obj('u3', malha('u3', [(.25 * math.cos(i * math.pi / 12), 0, .58 + .25 * math.sin(i * math.pi / 12)) for i in range(24)], [tuple(range(24))]), M['vidro'], p); return p


def pinca():
    """Duas hastes que se fecham na ponta (+Z). abre(x): 0 fechada."""
    p = vazio('pinca'); p.rotation_mode = 'XYZ'
    for sg in (-1, 1):
        h = vazio(f'pc{sg}', p, (0, 0, -.24)); bloco('pa', .012, .045, .30, 'metal', h, (sg * .012, 0, .13), (0, sg * .09, 0), ch=.004); bloco('pb', .012, .030, .24, 'metal', h, (sg * .014, 0, .39), (0, sg * -.10, 0), .6, .004)
    bloco('pd', .035, .046, .05, 'metal', p, (0, 0, -.245), ch=.008); return p


def abre_pinca(p, x):
    for h in p.children:
        if h.name.startswith('pc'): h.rotation_euler = (0, (1 if h.name.startswith('pc1') else -1) * (.02 + .07 * x), 0)


def regua():
    p = vazio('regua'); bloco('r1', .13, .018, 1.10, 'regua', p, (0, 0, .30), ch=.004)
    for i in range(21): bloco('r2', .062 if i % 5 == 0 else .036, .004, .007, 'tinta', p, (.065 - (.031 if i % 5 == 0 else .018), -.0105, -.22 + i * .05), ch=.0)
    return p


def prancheta():
    """Origem no centro; a folha fica do lado -Y; nas costas (+Y), a placa do regimento."""
    p = vazio('prancheta'); bloco('q1', .60, .028, .80, 'quadro', p, ch=.02); bloco('q2', .53, .012, .68, 'papel', p, (0, -.022, -.03), ch=.004); bloco('q3', .24, .055, .09, 'metal', p, (0, -.03, .36), ch=.015)
    letra('q5', 'ATA', .085, p, (0, -.030, .245))
    for k in range(6): bloco('ql', .40 if k % 2 else .30, .006, .014, 'cinza', p, (-.02, -.030, .15 - k * .085), ch=.0)
    bloco('q6', .44, .012, .26, 'papel', p, (0, .020, .10), ch=.01); r = (math.pi / 2, 0, math.pi)
    letra('q7', 'REGIMENTO', .074, p, (0, .0275, .155), r); letra('q8', 'da geladeira', .058, p, (0, .0275, .055), r); return p


def pote(loc=(0, 0, 0), esc=1.):
    p = vazio('pote', None, loc); p.scale = (esc,) * 3; return p
