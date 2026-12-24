"""Elenco de "Consta em Ata", em 3D facetado: Valdir, Bel, Cida e a formiga. Da cintura para cima.

Rosto: o Boneco do base3d.py (olhos com pálpebra, sobrancelhas, boca por fonema).
Mão: palma, quatro dedos de três falanges e polegar que alcança um ponto. As pegadas estão em POSES e PEGAS.
Braço: quem manda é a mão, ou o objeto que ela segura; o cotovelo se resolve sozinho.

    v = valdir()
    v.pose(loc, inclina=, cabeca=, ombros=, olhar=, palp=, sobr=, boca=, repouso=, curva=, bochecha=, gole=, solto=)
    v.mao(0, mao_em(pulso, dedos, palma), 'aberta', dobra)          # mão livre (0: à esquerda da tela, 1: à direita)
    v.segura(1, matriz_do_objeto, 'cabo', altura_no_cabo, giro)     # a mão vai até o objeto e fecha em volta dele
"""
from facetado import *
from atuacao import *

# ---------------------------------------------------------------- mãos
# dobra de cada falange (rad): indicador, médio, anelar, mínimo · ab: dedos abertos · pol: ponta do polegar (x positivo = lado dele)
POSES = {
    'solta':  dict(c=((.28, .38, .25), (.36, .45, .3), (.44, .5, .32), (.52, .55, .35)), ab=.05, pol=(.125, -.10, .20)),
    'mesa':   dict(c=((.06, .20, .16), (.05, .20, .16), (.07, .22, .18), (.11, .25, .2)), ab=.10, pol=(.215, -.045, .195)),
    'aberta': dict(c=((-.05, .08, .06), (-.08, .08, .06), (-.05, .1, .08), (.0, .12, .1)), ab=.17, pol=(.235, -.035, .185)),
    'cabo':   dict(c=((1.05, 1.25, .75), (1.15, 1.30, .80), (1.20, 1.35, .85), (1.25, 1.40, .90)), ab=.0, pol=(.03, -.145, .20)),
    'pinca':  dict(c=((.75, .95, .50), (.82, 1.0, .55), (1.25, 1.35, .80), (1.35, 1.45, .90)), ab=.0, pol=(.062, -.180, .212)),
    'aponta': dict(c=((-.02, .06, .05), (1.40, 1.45, .90), (1.45, 1.5, .95), (1.5, 1.5, .95)), ab=.0, pol=(.015, -.120, .175)),
    'punho':  dict(c=((1.40, 1.45, .9), (1.45, 1.5, .95), (1.45, 1.5, .95), (1.5, 1.5, .95)), ab=.0, pol=(.015, -.125, .185)),
    'placa':  dict(c=((.16, .20, .16), (.14, .20, .16), (.16, .22, .18), (.22, .26, .2)), ab=.09, pol=(.075, -.155, .20)),
    'concha': dict(c=((.35, .30, .2), (.38, .32, .22), (.42, .34, .24), (.48, .36, .26)), ab=.04, pol=(.20, -.09, .18)),
}
# por onde o cabo passa na mão: ponto, direção (para a ponta útil do objeto) e referência de giro, com x positivo = lado do polegar
PEGAS = {'cabo': ((0, -.084, .178), (1, 0, 0), (0, -1, 0)), 'pinca': ((.058, -.186, .222), (-.12, -.97, .20), (0, 0, 1))}
_X, _E, _FAL, _RD = (.075, .026, -.023, -.068), (.92, 1., .95, .78), (.105, .078, .052), .031


class Mao:
    def __init__(s, nome, pele, sg, unha=None):
        s.sg = sg; s.raiz = vazio(nome)
        aneis(nome + '_pa', [(-.035, .062, -.048, .046), (.045, .088, -.058, .050), (.125, .110, -.050, .044), (.200, .112, -.040, .036), (.225, .098, -.028, .026)], pele, s.raiz, n=8, sem=2)
        bola(nome + '_te', .062, pele, s.raiz, (-sg * .068, -.040, .075), (.9, .85, 1.35), 1)
        s.dedos = []
        for i in range(4):
            j = [vazio(f'{nome}_j{i}', s.raiz, (-sg * _X[i], -.002, .205 - abs(i - 1.2) * .008))]
            for k in range(3):
                L = _FAL[k] * _E[i]; r = _RD * (1 - .1 * k) * (.92 + .08 * _E[i])
                t = tubo(nome + '_f', r, r * .90, pele, j[k]); t.scale = (1, 1, L); bola(nome + '_n', r * .99, pele, j[k], sem=i + k)
                if k < 2: j.append(vazio(f'{nome}_k{i}{k}', j[k], (0, 0, L)))
                else:
                    bola(nome + '_p', r * .90, pele, j[k], (0, 0, L), sem=i)
                    if unha: bloco(nome + '_u', r * 1.25, .010, L * .62, unha, j[k], (0, r * .86, L * .72), ch=.003)
            s.dedos.append(j)
        s.po = [tubo(nome + '_o1', .040, .034, pele, s.raiz), tubo(nome + '_o2', .034, .028, pele, s.raiz)]
        s.pj = [bola(nome + '_q', .038, pele, s.raiz, sem=3), bola(nome + '_q', .034, pele, s.raiz, sem=4), bola(nome + '_q', .0285, pele, s.raiz, sem=5)]

    def pose(s, a, b=None, x=0., treme=0.):
        """Pose a, ou a mistura de a para b."""
        A, B = POSES[a], POSES[b or a]; mi = lambda p, q: p + (q - p) * x
        ab = mi(A['ab'], B['ab'])
        for i, j in enumerate(s.dedos):
            c = [mi(p, q) for p, q in zip(A['c'][i], B['c'][i])]
            j[0].rotation_euler = (c[0] + treme * (i - 1.5), -s.sg * ab * (1.35 - i) * .62, 0)
            j[1].rotation_euler = (c[1], 0, 0); j[2].rotation_euler = (c[2], 0, 0)
        p = [mi(u, v) for u, v in zip(A['pol'], B['pol'])]; p[0] *= -s.sg
        o = Vector((-s.sg * .074, -.045, .060)); e, h = dois_ossos(o, p, .108, .100, (-s.sg * 1., -.15, .25))
        ligar(s.po[0], o, e); ligar(s.po[1], e, h); s.pj[0].location = o; s.pj[1].location = e; s.pj[2].location = h


def pega(O, sg, pose, alt=0., giro=0.):
    """Matriz da mão que segura o objeto de matriz O pela altura alt do eixo Z dele, com o giro em volta do cabo."""
    g, a, u = (Vector((-sg * v[0], v[1], v[2])) for v in PEGAS[pose])
    F = eixos(g, a, u); G = O @ Matrix.Translation((0, 0, alt)) @ Matrix.Rotation(giro, 4, 'Z')
    return G @ F.inverted()


# ---------------------------------------------------------------- gente
class Gente:
    def __init__(s, nome, pele, manga, rosto, zcab, ombro=(.52, -.14), curta=False, comp=.72, unha=None):
        s.nome, s.ombro, s.comp, s.curta, s.zcab = nome, ombro, comp, curta, zcab
        s.raiz = vazio(nome); s.tronco = vazio(nome + '_t', s.raiz)
        s.cab = Boneco(nome + 'c', *rosto); s.cab.raiz.parent = s.tronco
        s.b = []
        for sg in (-1, 1):
            omb = bola(nome + '_om', .175, manga, s.tronco, (sg * ombro[0], .02, ombro[1]), (1, .95, 1), 2)
            up = tubo(nome + '_up', .115 if curta else .152, .092 if curta else .122, pele if curta else manga, bojo=.06)
            fo = tubo(nome + '_fo', .095 if curta else .122, .062 if curta else .098, pele if curta else manga, bojo=.10)
            cot = bola(nome + '_co', .094 if curta else .122, pele if curta else manga, sem=1)
            mg = tubo(nome + '_mg', .172, .165, manga, n=7) if curta else None
            m = Mao(f'{nome}_m{sg}', pele, sg, unha)
            pun = None if curta else tubo(nome + '_pu', .100, .088, manga, m.raiz, n=7)
            if pun: pun.scale = (1, 1, .07); pun.location = (0, 0, -.055)
            s.b.append(dict(sg=sg, om=omb, up=up, fo=fo, co=cot, mg=mg, m=m))
        s.ombros = (0, 0); s.T = Matrix(); s.aviso = []

    def pose(s, loc, inclina=(0, 0, 0), cabeca=(0, 0, 0), ombros=(0, 0), solto=(0, 0, 0), bochecha=(0, 0), gole=None, pupila=1., **k):
        s.raiz.location = loc; s.tronco.rotation_euler = inclina; s.ombros = ombros
        s.T = Matrix.Translation(loc) @ Euler(inclina).to_matrix().to_4x4()
        s.cab.pose((0, 0, s.zcab), cabeca[2], cabeca[0], cabeca[1], **k)
        s.C = s.T @ Matrix.Translation((0, 0, s.zcab)) @ Euler(cabeca).to_matrix().to_4x4()       # matriz da cabeça: a boca está em C @ (0, yf, zb)
        for b, o in zip(s.b, ombros): b['om'].location.z = s.ombro[1] + o
        for _, piv, _, _ in s.cab.olhos: piv.scale = (pupila, 1 + (1 - pupila) * .30, pupila)
        s.detalhes(k.get('boca'), solto, bochecha, gole)

    def detalhes(s, boca, solto, bochecha, gole):
        for o, g in getattr(s, 'soltos', ()): o.rotation_euler = tuple(x * g for x in solto)
        if hasattr(s, 'boch'):
            for o, sg, b in zip(s.boch, (-1, 1), bochecha): o.scale = tuple(.6 + .62 * b for _ in range(3)); o.location.x = sg * (.235 + .055 * b)
        if hasattr(s, 'bigode'): s.bigode.location.z = .022 * (boca[1] if boca else 0)
        if hasattr(s, 'caroco'):
            g = -1 if gole is None else gole; s.caroco.location = (0, -.10 - .055 * math.sin(math.pi * max(0, min(1, g))), .20 - .24 * max(0, min(1, g)))

    def boca_em(s, d=0.):
        """Ponto da boca no mundo, d à frente dela."""
        return s.C @ Vector((0, s.cab.yf - d, s.cab.zb))

    def mao(s, i, H, pose='solta', dobra=None, para=None, x=0., treme=0.):
        b = s.b[i]; sg = b['sg']; m = b['m']; m.pose(pose, para, x, treme)
        S_ = s.T @ Vector((sg * s.ombro[0], .02, s.ombro[1] + s.ombros[i])); P = H.translation
        db = dobra or (sg * 1., .25, -.9); E, Q = dois_ossos(S_, P, s.comp, s.comp, db)
        falta = (P - Q).length
        dir_ = (Q - E).normalized(); tor = dir_.angle(H.to_3x3() @ Vector((0, 0, 1)))
        s.aviso.append((i, round(falta, 3), round(math.degrees(tor))))
        poe(m.raiz, H); m.raiz.location = Q
        ligar(b['up'], S_, E); ligar(b['fo'], E, Q); b['co'].location = E
        if b['mg']: ligar(b['mg'], S_, S_ + (E - S_) * .62)

    def segura(s, i, O, pose, alt=0., giro=0., dobra=None, treme=0.):
        H = pega(O, s.b[i]['sg'], pose, alt, giro); s.mao(i, H, pose, dobra, treme=treme); return H

    def melhor_giro(s, i, O, pose, alt=0., dobra=None):
        """Para achar o giro em que o punho fica mais natural: devolve os três melhores (graus de torção, distância que falta, giro)."""
        out = []
        for k in range(36):
            g = k * math.pi / 18; s.aviso.clear(); s.segura(i, O, pose, alt, g, dobra); _, f, t = s.aviso[-1]; out.append((t + f * 400, t, f, round(g, 2)))
        return [o[1:] for o in sorted(out)[:3]]

    def some(s, sim=True):
        esconde(s.raiz, sim)
        for b in s.b:
            for o in (b['up'], b['fo'], b['co'], b['mg'], b['m'].raiz):
                if o: esconde(o, sim)


def oculos(pai, y, z, dx, w, h, cor, r=.018):
    for sg in (-1, 1):
        fio('oc', [(sg * dx + a * w, y, z + b * h) for a, b in ((-1, .8), (-.8, 1), (.8, 1), (1, .8), (1, -.7), (.8, -1), (-.8, -1), (-1, -.7))], r, cor, pai, True)
        fio('oh', [(sg * (dx + w), y, z + h * .5), (sg * (dx + w + .05), y + .12, z + h * .5), (sg * (dx + w + .03), y + .45, z + h * .4)], r, cor, pai)
    fio('op', [(-(dx - w), y, z + h * .35), (0, y - .02, z + h * .5), (dx - w, y, z + h * .35)], r, cor, pai)


def _nariz(nome, v, cor, c):
    faces(obj(nome, malha(nome, v, [(0, 2, 4), (0, 4, 1), (1, 4, 3), (2, 5, 4), (5, 3, 4)]), M[cor], c), cor, 2)


# -------- Valdir: a casa é uma repartição. Crachá de "Morador", prancheta da ata, camisa abotoada até em cima
def valdir():
    g = Gente('valdir', 'pele_v', 'camisa_v', (-.40, .70, .155, .118, M['palp_v'], .13, .29, (M['cab_v'], .135, .042, .20)), .10, (.56, -.16), True, .84)
    c, t = g.cab.corpo, g.tronco
    aneis('v_tr', [(-1.9, .56, -.30, .30), (-1.0, .56, -.33, .30), (-.5, .60, -.31, .30), (-.2, .60, -.25, .27), (-.05, .40, -.19, .21), (.03, .20, -.17, .17)], 'camisa_v', t, sem=3, jit=.02)
    aneis('v_pe', [(-.1, .16, -.15, .15), (.28, .15, -.17, .15)], 'pele_v', t, n=7)
    for sg in (-1, 1): bloco('v_go', .20, .035, .12, 'camisa_v', t, (sg * .10, -.20, .02), (-.35, sg * .28, sg * .35))
    bloco('v_g1', .10, .05, .09, 'gravata', t, (0, -.24, -.05), (-.2, 0, 0), .75)
    aneis('v_g2', [(-.78, .015, -.375, -.355), (-.68, .10, -.385, -.35), (-.1, .045, -.27, -.235)], 'gravata', t, n=6)
    for sg in (-1, 1): fio('v_co', [(sg * .20, -.13, .03), (sg * .17, -.30, -.22), (.17 + sg * .02, -.36, -.58)], .014, 'cordao', t)
    cr = vazio('cracha', t, (.19, -.37, -.57))                                  # gira pelo cordão
    bloco('v_cr', .25, .02, .31, 'papel', cr, (0, 0, -.15), ch=.012); bloco('v_ca', .25, .022, .075, 'cordao', cr, (0, -.002, -.03), ch=.01)
    letra('v_ct', 'MORADOR', .052, cr, (0, -.0145, -.032), cor='papel')
    bloco('v_cf', .10, .022, .11, 'cinza', cr, (0, -.003, -.13), ch=.01); letra('v_cn', 'VALDIR', .066, cr, (0, -.0125, -.245))
    bloco('v_bo', .17, .03, .17, 'camisa_v', t, (-.27, -.325, -.42), ch=.01)
    for i, k in enumerate(('caneta1', 'caneta2')): bloco('v_cn', .026, .03, .15, k, t, (-.31 + i * .06, -.335, -.31), ch=.008)
    aneis('v_cb', [(.0, .13, -.35, .05), (.10, .245, -.385, .20), (.30, .31, -.39, .30), (.50, .335, -.385, .35), (.72, .345, -.365, .38), (.90, .35, -.385, .39), (1.06, .335, -.34, .37), (1.20, .25, -.21, .27), (1.26, .10, -.05, .12)], 'pele_v', c, jit=.018, sem=11)
    n = malha('nz', [(-.035, -.39, .80), (.035, -.39, .80), (-.10, -.39, .47), (.10, -.39, .47), (0, -.62, .50), (0, -.44, .80), (0, -.40, .43)], [(0, 2, 4, 5), (1, 5, 4, 3), (2, 6, 4), (6, 3, 4)])
    faces(obj('v_nz', n, M['pele_v'], c), 'pele_v', 2)
    g.bigode = vazio('v_big', c)
    for sg in (-1, 1):
        bloco('v_or', .06, .13, .24, 'pele_v', c, (sg * .37, .03, .66), (0, sg * .15, sg * .3), 1.15)
        bloco('v_bg', .19, .10, .095, 'cab_v', g.bigode, (sg * .085, -.435, .395), (0, sg * .32, sg * -.18), .75)
        bloco('v_la', .075, .40, .30, 'cab_g', c, (sg * .35, .13, .87), (0, sg * -.06, 0), .9)
        bloco('v_l2', .07, .22, .22, 'cab_g', c, (sg * .345, .20, .64), (0, 0, 0), 1.1)
    for i in range(5):                                                          # fios penteados de um lado ao outro
        z = 1.255 - abs(i - 2) * .012
        fio('v_fi', [(-.34, -.10 + i * .085, 1.04), (-.22, -.13 + i * .085, 1.21), (0, -.15 + i * .085, z + .035), (.2, -.13 + i * .085, 1.215), (.32, -.08 + i * .085, 1.06)], .024, 'cab_v', c)
    oculos(c, -.515, .70, .162, .135, .105, 'armacao')
    m = g.b[0]['m'].raiz; aneis('v_re', [(-.085, .074, -.062, .060), (-.045, .076, -.063, .061)], 'armacao', m, n=8); bloco('v_r2', .085, .03, .085, 'dourado', m, (0, .070, -.065), ch=.012); bloco('v_r3', .062, .012, .062, 'papel', m, (0, .086, -.065), ch=.004)      # relógio
    g.soltos = [(cr, 1.)]; g.caroco = bola('v_gl', .062, 'pele_v', t, sem=2); g.cracha = cr
    g.suor = bola('v_su', .030, 'gota', c, (.31, -.27, .98), (1, .8, 1.5), 1)
    return g


# -------- Bel: nunca mente, tecnicamente. Camisetão, coque desmanchado, pálpebra a meio pau, esmalte descascado
def bel():
    g = Gente('bel', 'pele_b', 'camisa_b', (-.41, .60, .175, .135, M['palp_b'], .13, .255, (M['cab_b'], .115, .034, .205)), .07, (.54, -.18), False, .74, 'esmalte')
    c, t = g.cab.corpo, g.tronco
    aneis('b_tr', [(-1.9, .70, -.40, .34), (-1.0, .68, -.41, .34), (-.5, .64, -.36, .32), (-.22, .58, -.27, .27), (-.06, .36, -.19, .2), (.0, .25, -.17, .18)], 'camisa_b', t, sem=5, jit=.03)
    aneis('b_pe', [(-.1, .14, -.13, .13), (.26, .13, -.14, .13)], 'pele_b', t, n=7)
    aneis('b_go', [(-.035, .29, -.215, .21), (.03, .235, -.19, .19)], 'camisa_b2', t)
    bola('b_ma', .070, 'caramelo', t, (-.19, -.315, -.37), (1.2, .30, 1.), 4); bola('b_m2', .032, 'caramelo', t, (-.10, -.338, -.47), (1, .4, 1.3), 2)
    aneis('b_cb', [(.0, .16, -.33, .03), (.09, .30, -.385, .18), (.28, .40, -.42, .32), (.50, .425, -.40, .37), (.72, .41, -.40, .38), (.92, .34, -.33, .34), (1.05, .18, -.16, .2)], 'pele_b', c, jit=.02, sem=21)
    _nariz('b_nz', [(-.03, -.40, .57), (.03, -.40, .57), (-.07, -.41, .42), (.07, -.41, .42), (0, -.52, .455), (0, -.42, .39)], 'pele_b', c)
    g.boch = [bola('b_bo', .17, 'pele_b', c, (sg * .235, -.27, .255), sem=3 + sg) for sg in (-1, 1)]
    aneis('b_cu', [(.28, .40, -.02, .42), (.55, .47, -.08, .50), (.80, .47, -.20, .49), (.98, .40, -.32, .43), (1.12, .24, -.24, .28), (1.17, .08, -.07, .1)], 'cab_b', c, jit=.05, sem=8)
    for x, z in ((-.27, .985), (-.09, 1.02), (.10, 1.015), (.28, .97)):           # franja
        bloco('b_fr', .20, .10, .20, 'cab_b', c, (x, -.36 + abs(x) * .22, z - .05), (.2, -x * 1.6, -x * .9), .6)
    cq = vazio('b_coque', c, (0, .03, 1.16))
    for i, (x, y, z, r) in enumerate(((0, .01, .20, .21), (-.15, -.03, .14, .14), (.16, .02, .17, .15), (.03, -.11, .31, .13), (.1, .07, .34, .11))):
        bola('b_co', r, 'cab_b', cq, (x, y, z), (1, 1, .9), i + 1, .12)
    fio('b_ar', [(.20 * math.cos(a), .20 * math.sin(a), .035) for a in [i * .7 for i in range(9)]], .035, 'elastico', cq, True)
    mc = vazio('b_mechas', c, (0, 0, .78))
    for sg, y, l in ((-1, -.2, .30), (1, -.17, .36), (1, -.05, .30)):
        fio('b_me', [(sg * .40, y, 0), (sg * .47, y - .04, -.16), (sg * .455, y - .06, -l)], .026, 'cab_b', mc)
    for sg in (-1, 1):                                                            # sardas
        for a, b in ((.23, .43), (.29, .46), (.26, .39), (.33, .42)):
            bola('b_sa', .013, 'sarda', c, (sg * a, -.405 + (a - .2) * .35, b), (1, .5, 1), 1)
    g.mancha = bola('b_mc', .030, 'caramelo', c, (.115, -.415, .20), (1.3, .5, .8), 2)      # calda no canto da boca
    g.soltos = [(cq, 1.), (mc, .7)]; g.caroco = bola('b_gl', .055, 'pele_b', t, sem=2)
    return g


# -------- Cida: "vai que alguém precisa". Cardigã de bolsos cheios, cabelo enorme, colar de chaves
def cida():
    g = Gente('cida', 'pele_c', 'casaco_c', (-.40, .62, .165, .135, M['palp_c'], .15, .265, (M['cab_c'], .115, .034, .215)), .08, (.55, -.18), False, .74, 'brinco')
    c, t = g.cab.corpo, g.tronco
    aneis('c_tr', [(-1.9, .66, -.36, .34), (-1.0, .66, -.38, .34), (-.5, .64, -.34, .32), (-.2, .58, -.26, .27), (-.05, .38, -.2, .2), (.02, .22, -.17, .17)], 'casaco_c', t, sem=6, jit=.03)
    aneis('c_bl', [(-1.9, .17, -.41, -.2), (-.9, .16, -.425, -.2), (-.45, .15, -.375, -.2), (-.12, .13, -.27, -.1), (-.02, .06, -.2, -.1)], 'blusa_c', t, n=8)
    aneis('c_pe', [(-.1, .14, -.13, .13), (.26, .135, -.14, .13)], 'pele_c', t, n=7)
    for sg in (-1, 1):
        fio('c_ba', [(sg * .10, -.19, .02), (sg * .17, -.33, -.3), (sg * .20, -.42, -.75), (sg * .20, -.42, -1.6)], .035, 'casaco_c2', t)
        b = vazio('c_bolso', t, (sg * .42, -.36, -.86), (0, 0, sg * .25)); bloco('c_bo', .36, .13, .30, 'casaco_c2', b, ch=.03)
        for k, x, y, z, px, r in ([('colher', .035, .035, .34, -.10, .1), ('pilha', .07, .07, .17, .02, -.12), ('sacola', .16, .09, .20, .09, .2)] if sg > 0 else [('sacola', .17, .1, .22, -.06, -.15), ('cinza', .08, .05, .30, .09, .08), ('caneta1', .03, .03, .26, .0, .25)]):
            bloco('c_it', x, y, z, k, b, (px, 0, .15 + z * .3), (0, r, 0))
        bola('c_br', .055, 'brinco', c, (sg * .435, -.02, .33), sem=2)
    fio('c_cl', [(.19 * math.cos(a) * 1.05, -.03 + .22 * math.sin(a) - .08, -.02 - .13 * (1 - math.sin(a))) for a in [math.pi + i * math.pi / 8 for i in range(9)]], .012, 'dourado', t)
    ch = vazio('c_chaves', t, (0, -.335, -.29))
    for x in (-.045, 0, .045): bloco('c_ch', .028, .015, .13, 'dourado', ch, (x, -.01, -.07 + abs(x) * .3), (.1, x * 6, 0), ch=.004)
    aneis('c_cb', [(.0, .14, -.33, .04), (.09, .27, -.375, .18), (.28, .365, -.40, .31), (.52, .385, -.38, .36), (.75, .37, -.38, .37), (.95, .32, -.32, .33), (1.06, .18, -.16, .2)], 'pele_c', c, jit=.02, sem=31)
    _nariz('c_nz', [(-.03, -.39, .60), (.03, -.39, .60), (-.085, -.40, .42), (.085, -.40, .42), (0, -.55, .45), (0, -.41, .385)], 'pele_c', c)
    cach = random.Random(17); k = 0; baixo, topo = vazio('c_ca1', c, (0, .08, .60)), vazio('c_ca2', c, (0, .04, .95))
    for z, w, d, n, r in ((.32, .52, .30, 9, .20), (.58, .60, .36, 11, .23), (.84, .58, .36, 12, .24), (1.08, .43, .30, 10, .24), (1.25, .2, .14, 5, .22)):
        pai, z0, y0 = (topo, .95, .04) if z > 1 else (baixo, .60, .08)
        for i in range(n):
            a = -.18 * math.pi + 1.36 * math.pi * i / (n - 1) if z < 1.0 else 2 * math.pi * i / n; k += 1
            bola('c_ca', r * cach.uniform(.85, 1.1), 'cab_cg' if k in (34, 43) else 'cab_c', pai, (w * math.cos(a), (.04 if z >= 1 else .08) + d * math.sin(a) - y0, z + cach.uniform(-.05, .05) - z0), sem=k % 9, amp=.2)
    g.soltos = [(baixo, .55), (topo, 1.), (ch, 1.2)]; g.caroco = bola('c_gl', .055, 'pele_c', t, sem=2)
    return g


# -------- a formiga que leva o farelo
class Formiga(Boneco):
    def __init__(s):
        super().__init__('formiga', -.135, .47, .095, .088, M['formiga'], .06, .29)
        c = s.corpo; s.pernas = []
        bola('fo1', .17, 'formiga', c, (0, 0, .40), (1.05, .95, .95), 1); bola('fo2', .10, 'formiga', c, (0, .20, .27), (1, 1.1, 1), 2); bola('fo3', .20, 'formiga', c, (0, .48, .30), (1, 1.35, .95), 3)
        s.ant = []
        for sg in (-1, 1):
            a = vazio('fan', c, (sg * .06, -.02, .54)); fio('fan_f', [(0, 0, 0), (sg * .07, -.04, .16), (sg * .15, -.12, .20)], .013, 'formiga', a); s.ant.append(a)
            for i in range(3):
                s.pernas.append((sg, i, tubo('fpe', .017, .015, 'formiga'), tubo('fpe', .015, .010, 'formiga')))
        s.carga = vazio('carga', c, (0, -.02, .80)); s.farelo = bloco('migalha', .20, .20, .20, 'pudim', s.carga, (0, 0, .02), (.1, .2, .4), .9, .03); bloco('migalha2', .185, .185, .04, 'caramelo', s.carga, (.02, .035, .128), (.1, .2, .4), 1, .01)

    def anda(s, loc, rumo, esc, fase, passo=.16, cabeca=0., antena=(0, 0), **k):
        """rumo: para onde anda (rad; 0 = para a câmera); fase: passos dados (os pés ficam no chão e avançam em trios)."""
        s.pose(loc, rumo, cabeca, 0, 1., k.pop('olhar', (0, 0)), k.pop('palp', 0), 0, (0, 0), None, k.pop('repouso', (.7, .03, .2)), 0)
        s.raiz.scale = (esc,) * 3; B = Matrix.Translation(loc) @ Matrix.Rotation(rumo, 4, 'Z') @ Matrix.Scale(esc, 4)
        for a, sg, v in zip(s.ant, (-1, 1), antena): a.rotation_euler = (v, sg * .1, 0)
        for sg, i, p1, p2 in s.pernas:
            f = (fase + (.5 if (i + (sg > 0)) % 2 else 0)) % 1; no_chao = f < .5; u = f * 2 if no_chao else (f - .5) * 2
            dy = (-.5 + u if no_chao else .5 - ease(u)) * passo; dz = 0 if no_chao else .09 * math.sin(math.pi * u)
            y = .12 + i * .09; a = B @ Vector((sg * .07, y, .26)); m = B @ Vector((sg * .23, y + (i - 1) * .1 + dy * .5, .33 + dz * .6)); q = B @ Vector((sg * .32, y + (i - 1) * .19 + dy, dz))
            ligar(p1, a, m, esc); ligar(p2, m, q, esc)

    def some(s, sim=True):
        esconde(s.raiz, sim)
        for _, _, a, b in s.pernas: esconde(a, sim); esconde(b, sim)


def materiais():
    materiais_rosto()
    for k, h in dict(pele_v='#8a5638', palp_v='#6f422a', pele_b='#f0b894', palp_b='#d9926e', pele_c='#b9774c', palp_c='#94592f',
                     camisa_v='#bcd6ea', gravata='#d99a2b', cordao='#c23b3b', cab_v='#1d1a20', cab_g='#a9a9b2', armacao='#23202a',
                     camisa_b='#8f7ad6', camisa_b2='#7460bd', cab_b='#e2652b', elastico='#2fb39b', sarda='#b8683f',
                     casaco_c='#3f8f5a', casaco_c2='#2f7348', blusa_c='#f2c84b', cab_c='#33211c', cab_cg='#77706f', dourado='#e0b04a', brinco='#e8504f').items():
        tinta(k, h)
    for k, h, r, b in (('esmalte', '#2fb39b', .3, .5), ('gota', '#a9dcf2', .08, .9), ('papel', '#f6f1e4', .7, .2), ('cinza', '#9aa1a8', .5, .3), ('tinta', '#26262c', .6, .2), ('caneta1', '#d23c3c', .35, .5), ('caneta2', '#2c5fb8', .35, .5),
                       ('colher', '#c9ced3', .3, .6), ('pilha', '#d9822b', .35, .5), ('sacola', '#efeae0', .4, .4), ('caramelo', '#7a2f0c', .12, .8), ('pudim', '#f1c86a', .35, .5), ('formiga', '#3a1510', .25, .7)):
        tinta(k, h, r, b)
