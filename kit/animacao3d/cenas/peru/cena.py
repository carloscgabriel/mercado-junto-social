"""Dentro da geladeira, episódio 1: "Boa noite, peru" (14,1 s, seis tomadas).

O cenário, a luz, a cebola, os leites e o pote vêm de cenas/geladeira/cena.py. A Travessa (o peru da ceia) mora aqui:
travessa() devolve o Boneco com .bigode (solto do corpo, para escorregar e cair) e as duas coxas que entregam o disfarce.
"""
import importlib.util, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..', '..'))
import base3d
from base3d import *
from mathutils import Matrix
from atuacao import K, bate, mola, vida
_e = importlib.util.spec_from_file_location('geladeira', os.path.join(AQUI, '..', 'geladeira', 'cena.py')); G = importlib.util.module_from_spec(_e); _e.loader.exec_module(G)
for x in (CUES, FALAS, TOMADAS): x.clear()          # o que a cena da geladeira carregou do roteiro dela
R = roteiro(__file__); FIM = R['fim']


# ---------------------------------------------------------------- a Travessa
def varrido(nome, pts, raios, mat, pai, loc=(0, 0, 0), seg=16, achata=.8):
    """Tubo de grossura variável por uma curva no plano da tela (x, z), com pontas fechadas."""
    P = [Vector((x, 0, z)) for x, z in pts]; fino = []
    n = len(P)
    for i in range(n - 1):                          # curva suave entre os pontos (Catmull-Rom)
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for k in range(6):
            u = k / 6; q = .5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3); fino.append((q, lerp(raios[i], raios[i + 1], u)))
    fino.append((P[-1], raios[-1])); v, f = [], []; m = len(fino)
    for i, (p, r) in enumerate(fino):
        tg = (fino[min(m - 1, i + 1)][0] - fino[max(0, i - 1)][0]).normalized(); no = Vector((-tg.z, 0, tg.x))
        for j in range(seg):
            a = 2 * math.pi * j / seg; v.append(p + no * (r * math.cos(a)) + Vector((0, 1, 0)) * (r * achata * math.sin(a)))
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(m - 1) for j in range(seg)] + [tuple(range(seg)), tuple(range((m - 1) * seg, m * seg))[::-1]]
    o = obj(nome, malha(nome, v, f), mat, pai, loc); lisa(o); return o


def vazio(nome, pai=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(nome, None); bpy.context.scene.collection.objects.link(e); e.parent = pai; e.location = loc; return e


def coxa(nome, pai, loc, rot):
    """Coxa de peru assada, com o osso à mostra."""
    c = vazio(nome, pai, loc); c.rotation_euler = rot
    v, f, seg = [], [], 28; perfil = [(-.10, .16), (.02, .235), (.16, .255), (.30, .225), (.44, .165), (.56, .115), (.64, .085)]
    for z, r in perfil: v += [(r * math.cos(2 * math.pi * j / seg), r * .9 * math.sin(2 * math.pi * j / seg), z) for j in range(seg)]
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(perfil) - 1) for j in range(seg)] + [tuple(range((len(perfil) - 1) * seg, len(perfil) * seg))]
    o = obj(nome + '_c', malha(nome, v, f), M['assado'], c); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; aplicar(o); torto(o, .035, 3.2, 4); lisa(o)
    varrido(nome + '_o', [(0, .56), (0, .70), (0, .84)], [.066, .052, .060], M['osso'], c, seg=14, achata=1.)
    for sg in (-1, 1): esfera(nome + '_no', .088, M['osso'], c, (sg * .062, 0, .895), (1, .9, .95), 18, 12)
    return c


def travessa():
    M['louca'] = massa('louca', (.70, .17, .05), .22, .05, 6, .6)
    M['pure'] = massa('pure', (.93, .80, .46), .55, .5, 5); M['grat'] = massa('grat', (.55, .25, .05), .5, .5, 7); M['sobr'] = massa('sobr', (.16, .055, .015), .7, .5, 16)
    M['assado'] = massa('assado', (.27, .062, .012), .26, .45, 8, .7); M['osso'] = massa('osso', (.90, .80, .62), .4, .1, 8);
    b = Boneco('travessa', -.700, .82, .30, .215, M['louca'], .29, .272, (M['sobr'], .215, .058, .355)); n = 56
    def anel(z, w, d):
        p = []
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); q = (abs(c) ** 3.6 + abs(s) ** 3.6) ** (-1 / 3.6); p.append((w * q * c, d * q * s, z))
        return p
    v = anel(0, .98, .62) + anel(.04, 1.0, .64) + anel(.92, 1.10, .70) + anel(.94, 1.17, .77) + anel(1.02, 1.17, .77) + anel(1.02, 1.06, .66) + anel(.84, 1.04, .64)
    f = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(6) for j in range(n)] + [tuple(range(n - 1, -1, -1))]
    o = obj('tr', malha('tr', v, f), M['louca'], b.corpo); torto(o, .02, 1.1, 3); lisa(o)
    for sg in (-1, 1): esfera('alca', .2, M['louca'], b.corpo, (sg * 1.22, 0, .94), (.9, 1.3, .35), 24, 14)
    r = random.Random(6); cu = esfera('cu', 1, M['pure'], b.corpo, (0, 0, .94), (1.04, .64, .34), 60, 34); torto(cu, .10, 3.2, 5)
    for i in range(46):                                    # picos gratinados
        a, q = r.uniform(0, 6.28), math.sqrt(r.random()) * .92; x, y = q * math.cos(a), q * math.sin(a) * .6
        g = esfera('pi', r.uniform(.09, .15), M['grat' if r.random() < .5 else 'pure'], b.corpo, (x, y, .94 + .33 * math.sqrt(max(0, 1 - q * q))), (1.2, 1, .75), 14, 9); torto(g, .05, 5, i)
    b.coxas = [coxa(f'coxa{sg}', b.corpo, (sg * .50, .10, 1.13), (.06, sg * .36, 0)) for sg in (-1, 1)]
    b.bigode = vazio('big'); pts = [(-.02, .0), (.10, .035), (.23, .02), (.35, -.045), (.46, -.055), (.545, .0), (.565, .085), (.51, .135)]
    for sg in (-1, 1):
        g = varrido(f'bg{sg}', [(sg * x, z) for x, z in pts], [.070, .102, .106, .085, .062, .046, .034, .018], M['pure'], b.bigode); torto(g, .018, 6, 3 + sg)
    for x, z, k in ((.16, .10, .05), (-.21, .09, .045), (.30, -.10, .035), (-.12, -.075, .04)): esfera('bgp', k, M['pure'], b.bigode, (x, -.05, z), (1.3, .8, .8), 12, 8)
    b.resto = vazio('bresto', b.corpo)                     # o que fica grudado no rosto quando o bigode cai
    for x, z, k in ((-.40, .50, .050), (-.33, .53, .030), (-.05, .485, .042), (.05, .515, .026), (.22, .47, .032), (-.44, .455, .024)):
        g = esfera('bgr', k, M['pure'], b.resto, (x, -.695, z), (1.5, .5, .75), 12, 8); torto(g, .012, 9, int(k * 1000))
    return b


BIG = Vector((0, -.775, .495))      # onde o bigode fica colado


PRESO = Vector((-.42, 0, -.03))     # a ponta que continua colada quando ele escorrega


CHAO = Vector((.60, -1.78, .105))   # onde ele cai, na prateleira (no mundo: não se mexe mais com a Travessa)


def bigode(b, gira=0., cai=0., amassa=0., mexe=0.):
    """gira: escorrega, pendurado pela ponta esquerda; cai (0 a 1): do rosto à prateleira, onde esparrama (amassa). Chamar depois de b.pose()."""
    x = cai; r = b.raiz; W = Matrix.LocRotScale(r.location, r.rotation_euler, r.scale)
    p = W @ (BIG + PRESO - Matrix.Rotation(gira, 3, 'Y') @ PRESO + Vector((0, -.01, mexe))); e = r.rotation_euler
    b.bigode.location = (lerp(p.x, CHAO.x, x), lerp(p.y, CHAO.y, min(1, x * 1.5)), lerp(p.z, CHAO.z, x * x))
    b.bigode.rotation_euler = (lerp(e.x, -.75, ease(x)), lerp(gira + e.y, .06, x), lerp(e.z, .08, x)); k = r.scale; u = 1 - x
    b.bigode.scale = (1 + (k.x - 1) * u + .14 * amassa, 1 + .25 * amassa, 1 + (k.z - 1) * u - .22 * amassa)


# ---------------------------------------------------------------- câmera
TOMADAS_3D = {
    'trav1':  dict(pos=(.55, -6.0, .66), alvo=(.55, -.5, 1.22), lente=43, foco=4.75, fstop=1.1),
    'ceb':    dict(pos=(-1.00, -4.95, .78), alvo=(-.66, 0, 1.06), lente=42, foco=3.62, fstop=.55),
    'trav2':  dict(pos=(.50, -4.8, .72), alvo=(.55, -.5, .92), lente=42, foco=3.55, fstop=.9),
    'geral':  dict(pos=(.36, -9.4, 3.2), alvo=(.36, 0, 1.46), lente=43, foco=8.5, fstop=1.6),
    'leites': dict(pos=(-.02, -4.1, .80), alvo=(-.02, .6, 1.14), lente=33, foco=4.2, fstop=1.0),
    'trav3':  dict(pos=(.46, -4.95, 1.30), alvo=(.54, -.6, .72), lente=43, foco=3.75, fstop=1.1),
}


def fala(k, t, w=1., h=1.):
    v = visema(k, t); return (v[0] * w, v[1] * h) if v else None


def sorriso(b, w, h, curva):
    """Sorriso de apresentador: fileira de dentes de ponta a ponta, sem língua."""
    y = b.yf - .022; b._elipse(b.boca, w, h * .30, h * .85, 0, b.zb, curva, y); b.lingua.hide_render = True; b.dentes.hide_render = False
    b._elipse(b.dentes, w * .88, h * .22, h * .50, 0, b.zb - .004, curva, y - .006)


def piscada(t, *mom):
    """0 a 1: fecha devagar e abre devagar (duração em segundos no segundo item)."""
    return max([0.] + [math.sin(math.pi * (t - m) / d) ** .7 for m, d in mom if 0 < t - m < d])


# ---------------------------------------------------------------- atuação
def atua(t, q):
    nome, x = enquadra(t, TOMADAS_3D); T, C, P = S['trav'], S['cebola'], S['pote']; n = nome
    palco = 1. if n == 'trav1' else 0.
    luz = {'trav1': (110, 45, 190, 90), 'ceb': (270, 65, 230, 95), 'trav2': (330, 85, 240, 95), 'geral': (330, 110, 250, 110), 'leites': (380, 110, 230, 90), 'trav3': (320, 80, 240, 95)}[n]
    for k, e in zip(('key', 'fill', 'rim', 'rim2'), luz): S[k].data.energy = e
    S['lamp'].data.energy = 0; S['porta_luz'].data.energy = 0; S['palco'].data.energy = 520 * palco; S['palco'].hide_render = not palco
    S['frente'].data.energy = {'trav1': 30, 'geral': 60, 'leites': 60}.get(n, 42)
    for k in ('lamp', 'porta_luz'): S[k].hide_render = True
    esconde(C.raiz, n in ('trav1', 'leites', 'trav2', 'trav3')); esconde(P.raiz, n != 'geral'); esconde(T.raiz, n == 'leites'); esconde(T.bigode, n == 'leites')
    for o in S['cima']: esconde(o, False)
    for b, _, _ in S['velhos']: esconde(b.raiz, n in ('ceb', 'trav3'))

    # ------------------------------------------------ Travessa
    loc, rx, rz, ry, am = (.55, -.5, 0), 0, 0, 0, 1.; olhar, pal, palb, sb = (0, 0), .20, .05, (0, 0); boca, rep, curva = None, (.7, .05, .3), .25; riso = None; big = dict()
    T.zb = .232 if n == 'trav2' else .272                       # a boca desce um pouco, para o bigode torto não cobrir a fala
    if n == 'trav1':
        b1 = fala('t1', t, .95, .95); v = t - .03
        incl = K(t, (0, .02), (1.05, .03), (1.75, .17, 'o'), (2.3, .15), (2.65, .13))                       # inclina-se para a câmera em "escondidinho"
        rx = incl; ry = math.sin(t * 2.6) * .022; rz = K(t, (0, -.12), (.9, .02), (1.7, -.05), (2.6, .0))
        am = 1 + bate(t, .10, .30, .035) + bate(t, 1.68, .30, .045) + bate(t, 2.12, .30, .035)
        olhar = (K(t, (0, .22), (.8, .0)), K(t, (0, .02), (1.6, .05))); pal = K(t, (0, .34), (.75, .32), (1.0, .24), (1.7, .36))
        sb = (K(t, (0, .055), (.35, .03), (1.0, .03), (1.55, .10, 'o'), (2.3, .075)), .10)
        if b1: boca, curva = b1, .32
        else: riso = (.27, .175, .40)
        T.uma = K(t, (0, .06), (.8, .03), (1.6, .09), (2.6, .07))                                           # a sobrancelha direita sobe mais: charme
        big = dict(gira=math.sin(t * 9) * .02 * (1 if b1 else .3))
    elif n == 'ceb':
        loc = (.50, .55, 0); rz = -.40; olhar = (K(t, (3.45, .1), (3.6, -.75, 'o')), 0); pal = .16; sb = (K(t, (3.4, .04), (3.62, .11, 'o')), K(t, (3.4, .1), (3.62, .42, 'o'))); riso = (.26, .19, .40); T.uma = 0
        if t > 5.35: olhar = (K(t, (5.4, -.75), (5.52, .5, 'o')), .05)                                       # "salpicão": desvia os olhos
        big = dict(gira=.0)
    elif n == 'trav2':
        u = t - 6.35; b2 = fala('t2', t, .9, .8); tre = math.sin(t * 47) * .5 + math.sin(t * 31) * .5
        big = dict(gira=K(t, (6.44, 0), (6.92, .215, 'i'), (6.99, .195), (8.12, .21), (8.24, .37, 'o')) + mola(t, 6.92, .05, 30, 7) + mola(t, 8.24, .06, 30, 7))
        olhar = (tre * .012, .02); pal = K(t, (6.35, .22), (6.9, .06, 'o'), (8.1, .08), (8.3, -.02)); palb = .0                                # olhos fixos na câmera, sem piscar
        sb = (K(t, (6.40, .02), (6.95, .10, 'o')) + tre * .003, K(t, (6.4, .06), (6.95, .40, 'o'))); T.uma = 0
        rx = .02; rz = tre * .006; am = 1 + tre * .0035
        if b2 and t < 8.24: boca, curva = b2, .30                                                           # depois da fala, o sorriso volta e treme
        else: riso = (.27 + tre * .010, .175 + tre * .012, .40 + tre * .05)
    elif n == 'geral':
        loc = (.36, -1.20, 0); olhar = (0, .03); pal = .02; sb = (.10, .42); riso = (.27, .18, .38); T.uma = 0; big = dict(gira=.37)
    elif n == 'trav3':
        ploc = 11.47; b3 = fala('t3', t, .85, .85)
        cai = K(t, (11.20, 0), (ploc, 1, 'i')); am_ = K(t, (ploc - .02, 0), (ploc + .06, 1, 'o')); big = dict(gira=.37, cai=cai, amassa=am_ + mola(t, ploc + .05, .25, 32, 9))
        mur = K(t, (11.55, 0), (12.05, 1.)); dig = K(t, (12.72, 0), (13.10, 1., 'o'))                       # murcha com o suspiro; recupera a pose em "risoto"
        am = 1 + bate(t, 11.55, .36, .05) - .085 * mur + .055 * dig; rx = .10 * mur - .10 * dig
        olhar = (K(t, (11.3, 0), (11.42, 0), (12.75, 0)), K(t, (11.22, .02), (ploc, -.78, 'o'), (12.62, -.70), (12.90, .04, 'o')))
        pal = K(t, (11.2, .02), (11.5, .10), (11.95, .52), (12.62, .50), (12.95, .30)); palb = .04
        sb = (K(t, (11.2, .09), (12.0, -.01), (12.7, -.01), (13.1, .055, 'o')), K(t, (11.2, .42), (11.95, .52), (13.1, .30))); T.uma = K(t, (12.7, 0), (13.15, .05))
        curva = K(t, (11.5, -.18), (12.9, -.12), (13.3, .06)); rep = (.52, .05, curva)
        if t < ploc: riso = (.26, .17, .3 - .5 * cai)
        elif b3: boca = b3
        else: rep = (.50, .05, K(t, (13.6, -.10), (13.9, -.26)))
        if t > 13.72: pal = K(t, (13.72, .30), (13.95, .42))
    v = vida(t, 3, .006 if n != 'geral' else 0)
    pal = lerp(pal, 1.0, piscada(t, (11.62, .30)) if n == 'trav3' else 0.)                                  # só pisca quando para de mentir
    lz = math.sin(abs(rx)) * .55 * (rx > 0)
    T.pose((loc[0] + v[0], loc[1], lz), rz + v[1], rx, ry + v[2], am, olhar, pal, palb, sb, boca, rep, curva, q); bigode(T, **big)
    b, sg, dx, z = T.sobr[1]; b.location.z += getattr(T, 'uma', 0)
    if riso and not boca: sorriso(T, *riso)
    esconde(T.resto, not (n == 'trav3' and t > 11.24))

    # ------------------------------------------------ Cebola: só os olhos se mexem
    bc = visema('c1', t); olh, pc, sbc, amc = (.0, 0), .44, (-.05, -.30), 1.
    if n == 'ceb':
        olh = (K(t, (2.65, .10), (2.86, .10), (2.98, .82, 'o'), (4.50, .82), (4.62, .15, 'o'), (4.78, .15), (4.90, .80, 'o'), (6.0, .80), (6.12, .05, 'o')), K(t, (2.86, 0), (2.98, .10), (6.0, .1), (6.12, -.05)))
        pc = lerp(.42, 1., piscada(t, (3.86, .42), (5.72, .46)))                                            # pisca devagar em cada prato
        sbc = (K(t, (3.6, -.05), (3.75, .02, 'o'), (4.4, -.05), (5.5, -.05), (5.65, .02, 'o'), (6.2, -.05)), -.34); amc = 1 + bate(t, 3.70, .30, .03) + bate(t, 5.62, .32, .035)
        C.pose((-1.06, -1.35, 0), .06, 0, 0, amc, olh, pc, .20, sbc, bc, (.7, .03, -.35), -.25, q)
    else: C.pose((-1.18, -1.05, 0), .62, 0, 0, 1, (.80, .02), .36, .18, (-.03, -.36), None, (.62, .03, -.35), -.25, 0)

    # ------------------------------------------------ Leites velhos, pote e ovos: encaram
    XG = ((-1.02, .85), (.36, .95), (1.74, .85)); XL = ((-1.0, .62), (-.02, .70), (.96, .62))
    for i, (b, x0, y0) in enumerate(S['velhos']):
        if n == 'leites':
            bl = visema('l1', t - i * .035); fe = piscada(t - i * .02, (10.62, .34))
            b.pose((XL[i][0], XL[i][1], 0), (.14, 0, -.14)[i], 0, vida(t, i, .004)[0], 1 + bate(t, 9.68 + i * .035, .3, .012) + bate(t, 10.62 + i * .035, .3, .016), ((.12, 0, -.12)[i], -.12), lerp(.47, 1., fe), .20, (0, 0), (bl[0] * (1.02, .9, .98)[i], bl[1] * (.80, 1.0, .88)[i]) if bl else None, (.72, .02, -.22), -.18, q)
        else:
            px, py = XG[i] if n == 'geral' else ((-1.55, .9), (.55, 1.25), (2.6, .9))[i]
            b.pose((px, py, .50 if n == 'geral' else 0), (.38, 0, -.38)[i] if n == 'geral' else (.4, 0, -.4)[i], 0, 0, 1, ((.45, 0, -.45)[i], -.42), .44, .2, (0, 0), None, (.72, .02, -.22), 0, 0)
    P.pose((2.42, -.25, 0), -.62, 0, 0, 1, (-.72, -.05), .26, .12, (.02, .42), None, (.42, .10, -.3), -.35, 0)
    for i, (o, ex) in enumerate(S['ovos']): o.pose((ex + .72, -1.42, 2.98), (.30, .12, -.10, -.32)[i], .20, 0, 1., ((.35, .12, -.12, -.35)[i], -.95), .05, 0, (0, 0), None, (.5, .26, 0), 0, 0)


def monta():
    G.materiais(); G.cenario(); G.luzes(); camera(); random.seed(7)
    S['palco'] = area('palco', (-.2, -4.6, 4.2), (.55, -.6, .7), .7, (1., .80, .52)); S['frente'] = area('frente', (.8, -6.4, 1.6), (.4, -.5, .8), 2.6, (.95, .93, 1.0))
    S['velhos'] = [(G.caixa_leite(f'velho{i}', False, i), 0, 0) for i in range(3)]; S['cebola'] = G.cebola(); S['pote'] = G.pote(); S['trav'] = travessa()
    M['papelao'] = massa('papelao', (.36, .30, .25), .9, .5, 14); bcs = [o for o in S['cima'] if o.name.startswith('berco')]
    S['cima'] = [o for o in S['cima'] if o not in bcs]
    for o in bcs: bpy.data.objects.remove(o)
    bx = caixa('bandeja', 2.62, .74, .30, M['papelao'], .07, None, (-.10, -1.42, 2.852), .02, 3, 4, True); S['cima'].append(bx)
    for i in range(5): S['cima'].append(esfera('pico', .10, M['papelao'], None, (-1.34 + i * .62, -1.74, 3.15), (.8, .6, 1.1), 14, 10))
    for o in list(S['porta'].children) + S['fora']: o.hide_render = True


if __name__ == '__main__':
    rodar(globals())
