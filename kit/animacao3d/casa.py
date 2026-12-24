"""A cozinha de "Consta em Ata" e os objetos que o elenco segura.

Todo objeto de mão nasce com a origem no meio do cabo e o eixo Z apontando para a ponta útil: é o que Gente.segura() espera.
"""
from facetado import *
from mathutils import Matrix, Euler


def materiais_casa():
    for k, h, r, b in (('mesa', '#b9794a', .5, .35), ('mesa2', '#8a5230', .6, .2), ('parede', '#2f6f78', .8, .15), ('azulejo', '#e9e2cf', .35, .5), ('gelad', '#e7dcc4', .4, .5), ('puxador', '#a9a294', .3, .6),
                       ('madeira', '#a8693a', .6, .25), ('azul_p', '#3f78c2', .4, .4), ('ima', '#d8453b', .4, .4), ('prato', '#f4f1ea', .25, .6), ('metal', '#aeb6bd', .32, .7), ('queimado', '#2a130b', .22, .8),
                       ('cabo', '#c23a34', .4, .4), ('quadro', '#7b4a2c', .6, .3), ('regua', '#e9b93a', .4, .4), ('calda', '#c4571a', .08, .9), ('espuma', '#ffd42e', .9, .1), ('fibra', '#1f9d55', .95, .1), ('poro', '#c98a12', .95, .05), ('bolha', '#ffffff', .12, .8), ('deterg', '#3fae6a', .12, .8), ('pedra', '#8b96a0', .35, .5), ('pedra2', '#6d7882', .4, .4), ('aro', '#2c2a33', .35, .5), ('lamina', '#d5dbe0', .16, .9)):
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


DOBRA = (-.20, .60)          # canto caído da esponja, de onde pinga a gota


def _cai(x, z):
    """Quanto a esponja velha se curva para a frente e para baixo naquele ponto."""
    a = max(0, min(1, (z - .34) / .28)) ** 2; b = max(0, min(1, (.16 - x) / .36)); return a * (.05 + .17 * b), a * b * .10


def ponta_da_esponja(o):
    """Onde a gota nasce, no mundo."""
    x, z = DOBRA; dy, dz = _cai(x, z); return Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4() @ (Vector((x + .02, -.10 - dy, z - dz - .015)) * o.scale.x)


def esponja(loc=(0, 0, 0), esc=1.):
    """Esponja de louça velha, em pé: espuma amarela na frente, fibra verde atrás, um canto caído."""
    p = vazio('esponja', None, loc); p.scale = (esc,) * 3; r = random.Random(9); nx, nz = 5, 7
    def camada(nome, y0, y1, cor, folga, jit):
        v, f = [], []
        for k in range(nz + 1):
            for i in range(nx + 1):
                x, z = (-.21 + .42 * i / nx) * folga, .62 * k / nz; canto = .022 if i in (0, nx) and k in (0, nz) else 0
                for y in (y0, y1):
                    dy, dz = _cai(x, z); jj = lambda: (r.random() - .5) * jit
                    v.append((x * (1 - canto * 3) + jj(), y - dy + (jj() if y == y0 else 0), max(0, z - dz + (canto if k == 0 else -canto) + (jj() if k else 0))))
        q = lambda i, k, l: (k * (nx + 1) + i) * 2 + l
        for k in range(nz):
            for i in range(nx):
                a, b, c, d = (q(i, k, 0), q(i + 1, k, 0), q(i + 1, k + 1, 0), q(i, k + 1, 0)); f += [(a, b, c), (a, c, d)] if (i + k) % 2 else [(a, b, d), (b, c, d)]
                a, b, c, d = (q(i, k, 1), q(i + 1, k, 1), q(i + 1, k + 1, 1), q(i, k + 1, 1)); f += [(d, c, b, a)]
        for k in range(nz): f += [(q(0, k, 1), q(0, k, 0), q(0, k + 1, 0), q(0, k + 1, 1)), (q(nx, k, 0), q(nx, k, 1), q(nx, k + 1, 1), q(nx, k + 1, 0))]
        for i in range(nx): f += [(q(i, 0, 1), q(i + 1, 0, 1), q(i + 1, 0, 0), q(i, 0, 0)), (q(i, nz, 0), q(i + 1, nz, 0), q(i + 1, nz, 1), q(i, nz, 1))]
        faces(obj(nome, malha(nome, v, f), M[cor], p), cor, 3)
    camada('es1', -.10, .11, 'espuma', 1., .008); camada('es2', .108, .205, 'fibra', 1.03, .022)
    for i in range(60):                                                          # poros, na frente e nas laterais
        t = r.choice((.008, .011, .015, .020)); z = r.uniform(.05, .56)
        if i % 2: x = r.uniform(-.18, .18); dy, dz = _cai(x, z); bola('ep', t, 'poro', p, (x, -.1005 - dy, z - dz), (1.15, .25, 1), 0, 0, 8, 5).rotation_euler = (0, 0, 0)
        else: x = r.choice((-.21, .21, .21)); dy, dz = _cai(x, z); bola('ep', t, 'poro', p, (x, r.uniform(-.07, .08) - dy, z - dz), (.25, 1.15, 1), 0, 0, 8, 5).rotation_euler = (0, 0, 0)
    for x, z, t in ((.09, .15, .046), (.14, .21, .024)):                          # calda que nunca saiu
        dy, dz = _cai(x, z); bola('em', t, 'caramelo', p, (x, -.101 - dy, z - dz), (1.3, .20, 1), 2, .1)
    for i in range(22):                                                          # espuma no pé
        a = r.uniform(-3.3, .2); k = r.uniform(.95, 1.25); bola('eb', r.uniform(.012, .034), 'bolha', p, (.25 * k * math.cos(a), .15 * k * math.sin(a) - .02, .012), (1, 1, .85), i, 0, 9, 6)
    return p


def pia():
    """Bancada de pedra com torneira, no lugar da mesa. Quem usa esconde a mesa."""
    p = vazio('pia'); bloco('pi1', 6.6, 3.5, .16, 'pedra', p, (0, -1.12, -.08), ch=.03); bloco('pi2', 6.6, .10, .34, 'pedra2', p, (0, .60, .15), ch=.02)
    r = random.Random(5)
    for i in range(70): bloco('pi3', r.uniform(.015, .04), r.uniform(.015, .04), .004, 'pedra2', p, (r.uniform(-1.3, 1.3), r.uniform(-2.8, .4), .0005), (0, 0, r.uniform(0, 3)), ch=0)
    t = vazio('torneira', p, (.30, .30, 0)); aneis('to1', [(0, .17, -.17, .17), (.05, .17, -.17, .17), (.09, .09, -.09, .09)], 'metal', t, n=9)
    fio('to2', [(0, 0, .05), (0, 0, 1.45), (-.05, -.04, 1.66), (-.18, -.10, 1.80), (-.38, -.18, 1.84), (-.57, -.25, 1.76), (-.66, -.29, 1.60), (-.67, -.30, 1.44)], .070, 'metal', t)
    bola('to3', .085, 'metal', t, (-.67, -.30, 1.44), (1, 1, .7)); bloco('to4', .30, .06, .06, 'metal', t, (.18, -.02, .34), (0, -.35, 0), ch=.02); return p


def detergente(loc=(0, 0, 0), esc=1.):
    p = vazio('detergente', None, loc); p.scale = (esc,) * 3
    aneis('d1', [(0, .15, -.10, .10), (.04, .17, -.115, .115), (.42, .165, -.11, .11), (.58, .11, -.08, .08), (.66, .055, -.05, .05)], 'deterg', p, n=10); aneis('d2', [(.10, .172, -.118, .118), (.34, .169, -.115, .115)], 'papel', p, n=10, fecha=(False, False))
    aneis('d3', [(.66, .06, -.055, .055), (.76, .055, -.05, .05), (.80, .025, -.025, .025), (.86, .02, -.02, .02)], 'ima', p, n=8); return p


def gota(nome='gota', cor='calda'):
    g = bola(nome, .05, cor, None, (0, 0, 0), (.8, .8, 1.35), 1); g.rotation_euler = (0, 0, 0); return g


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
