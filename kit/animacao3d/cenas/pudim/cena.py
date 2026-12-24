"""Consta em Ata, episódio 1: "O último pudim" (24,6 s, treze tomadas, três personagens e uma formiga)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from elenco import *
from casa import *

R = roteiro(__file__); FIM = R['fim']; O = {}
INTEIRAS = ('prato', 'quarto', 'formiga', 'gentil')      # muita sombra se mexendo: redesenha o quadro todo
TOMADAS_3D = {
    'prato':   dict(pos=(.10, -4.05, 1.95), alvo=(0, -.75, .62), lente=50, foco=3.05, fstop=1.6),
    'bel':     dict(pos=(.42, -3.75, 1.42), alvo=(.03, -.05, 1.10), lente=52, foco=3.45, fstop=1.0),
    'valdir':  dict(pos=(-.30, -4.0, 1.95), alvo=(.13, .6, 2.02), lente=48, foco=4.2, fstop=.9),
    'esponja': dict(pos=(-.35, -4.75, .36), alvo=(.06, -1.0, .66), lente=52, foco=3.0, fstop=1.4),
    'trio':    dict(pos=(0, -6.9, 2.25), alvo=(0, 0, 1.46), lente=52, foco=6.7, fstop=1.6),
    'cida':    dict(pos=(-.30, -4.5, 1.75), alvo=(.02, -.2, .98), lente=50, foco=4.2, fstop=1.6),
    'quarto':  dict(pos=(.05, -2.75, 2.75), alvo=(.0, -1.20, .12), lente=50, foco=2.95, fstop=1.6),
    'oitavo':  dict(pos=(.22, -3.4, 2.10), alvo=(.0, .5, 2.00), lente=52, foco=3.6, fstop=.9),
    'avos':    dict(pos=(-.10, -2.85, .42), alvo=(.04, -1.0, .52), lente=52, foco=1.62, fstop=.9),
    'lupa':    dict(pos=(0, -5.9, 2.0), alvo=(.02, -.2, 1.26), lente=48, foco=5.0, fstop=2.0),
    'ata':     dict(pos=(-.26, -4.6, 1.85), alvo=(-.02, -.1, 1.42), lente=50, foco=4.35, fstop=1.4),
    'formiga': dict(pos=(0, -4.45, .62), alvo=(0, -1.0, .62), lente=48, foco=2.42, fstop=1.6),
    'gentil':  dict(pos=(-.30, -2.75, .48), alvo=(.08, 0, 1.42), lente=38, foco=2.75, fstop=1.0),
    'fim':     dict(pos=(-.10, -4.35, .30), alvo=(.06, -1.0, .62), lente=46, foco=2.3, fstop=1.6),
}
PE = (0, -1.25, 0)           # onde o prato fica
TEC = {}                     # segundos dos golpes, também usados pelos efeitos
TCHAC = (.30, 10.72, 11.88)
D = .45                      # as três últimas tomadas foram escritas 0,45 s antes de onde ficaram
RO = .55                     # a fatia fica de viés no prato, para a lâmina aparecer de lado


def monta():
    materiais(); materiais_casa(); cozinha(); luzes(); camera()
    O.update(V=valdir(), B=bel(), C=cida(), FG=Formiga(), pr=prato(PE), es=esponja(), de=detergente(), pi_=pia(), pa=prancheta(), fa=faca(), co=colher(), lu=lupa(), ca=caneta(), pi=pinca(), re=regua(), go=gota('gota', 'gota'))
    O['m1'] = fatia('m1', .42); O['m2'] = fatia('m2', .42); O['q1'] = fatia('q1', .24); O['q2'] = fatia('q2', .24); O['r1'] = fatia('r1', .16, None, 2, 2); O['r2'] = fatia('r2', .16, None, 2, 2)
    O['far'] = vazio('far'); bloco('fa1', .085, .08, .075, 'pudim', O['far'], (0, 0, .037), (0, 0, .4), .9, .012); bloco('fa2', .080, .074, .018, 'caramelo', O['far'], (0, 0, .080), (0, 0, .4), 1, .004)
    O['far2'] = vazio('far2'); bloco('fb1', .045, .045, .045, 'pudim', O['far2'], (0, 0, 0), (.3, .2, .4), .9, .008); bloco('fb2', .042, .042, .012, 'caramelo', O['far2'], (.006, .007, .027), (.3, .2, .4), 1, .003)
    O['fag'] = vazio('fag'); bloco('fg1', .24, .16, .21, 'pudim', O['fag'], (0, 0, 0), (.05, .1, .35), .9, .03); bloco('fg2', .225, .15, .045, 'caramelo', O['fag'], (.01, 0, .115), (.05, .1, .35), 1, .01)
    O['poca'] = aneis('poca', [(0, .13, -.12, .13), (.008, .10, -.10, .10)], 'gota', None, n=9)


# ---------------------------------------------------------------- ajudas de atuação
def fala(k, t, w=1., h=1.):
    v = visema(k, t); return (v[0] * w, v[1] * h) if v else None


def piscada(t, *mom):
    """0 a 1: fecha rápido, abre um pouco mais devagar."""
    return max([0.] + [math.sin(math.pi * ((t - m) / .20) ** .8) for m in mom if 0 < t - m < .20])


def palp(base, t, *mom):
    return base + (1.02 - base) * piscada(t, *mom)


def mostra(*nomes):
    O['pr'].location = PE
    for o in bpy.data.objects:                                                   # na pia não há mesa
        if o.type == 'MESH' and o.name.split('.')[0] in ('mesa', 'tabua'): esconde(o, 'pi_' in nomes)
    for k, o in O.items():
        sim = k not in nomes
        if hasattr(o, 'some'): o.some(sim)
        else: esconde(o, sim)


def colher_em(ponta, rumo, cima=(0, 0, 1)):
    z = Vector(rumo).normalized(); return eixos(Vector(ponta) - z * .36, z, (-Vector(cima)).cross(z))


def prancheta_em(loc, costas, cima):
    y = Vector(costas).normalized(); return eixos(loc, cima, y.cross(Vector(cima)))


def prende(g, B, x=.40, z=-.14):
    """Mão da esquerda da tela segurando a prancheta pela borda."""
    g.mao(0, B @ mao_em((x, .062, z), (-1, 0, .14), (0, -1, 0)), 'placa', (-1., .1, -.7))


def luz(key=560, fill=120, rim=330, rim2=190, mesa=60, amb=.42):
    for k, e in (('key', key), ('fill', fill), ('rim', rim), ('rim2', rim2), ('mesa_luz', mesa)): S[k].data.energy = e
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = amb


def corte(rot, recuo, z, bico=0., x=0.):
    """Faca no plano do corte da fatia: recuo é a distância do cabo ao meio do pedaço."""
    d = Vector((math.sin(rot), -math.cos(rot), 0)); l = Vector((math.cos(rot), math.sin(rot), 0))
    return eixos(Vector(PE) - d * recuo + l * x + Vector((0, 0, z)), d + Vector((0, 0, bico)), (0, 0, -1))


def treme_pudim(o, t, t0, f=1.):
    """Balanço de gelatina."""
    b = mola(t, t0, .07 * f, 30, 6); o.scale = (1 - b * .6, 1 + b * .3, 1 + b); return mola(t, t0 + .02, .10 * f, 26, 5.5)


# ---------------------------------------------------------------- tomadas
BL = (0, .02, .70)           # Bel, largada na mesa


def bel_mao_no_rosto(B, aperta=0.):
    B.mao(0, mao_em(B.C @ Vector((-.50, -.16, .06 + aperta)), (.30, .10, 1), (.45, .9, -.1)), 'punho', (-.8, -.5, -.6))


def prato_(t):
    mostra('B', 'pr', 'm1', 'm2', 'fa', 'co'); luz(mesa=110)
    B = O['B']; tc = TCHAC[0]
    abre = K(t, (.62, 0), (.98, 1, 'o'))
    v = vida(t, 1)
    B.pose((BL[0], BL[1], BL[2] + bate(t, tc - .06, .3, -.03)), (.10 + v[0] + K(t, (.5, 0), (1.0, .07)), 0, 0), (K(t, (0, .20), (.55, .20), (1.05, -.06)), .05, v[1]), ombros=(K(t, (0, .05), (tc, 0, 'i')), K(t, (.5, 0), (1, .05))),
           olhar=(K(t, (0, 0), (.45, .1), (1.05, .05)), K(t, (0, -.8), (.55, -.75), (1.05, -.55))), palp=K(t, (0, .42), (.6, .36), (1., .22)), sobr=(K(t, (0, .02), (1., .10)), .08),
           boca=(.55 + .40 * abre, .12 + 1.05 * abre), repouso=(.5, .04, .1), curva=0)
    # faca: já encostada; desce de uma vez e sai
    kz = K(t, (0, .57), (.17, .61), (tc, .155, 'i'), (.52, .155), (.95, .62))
    F = corte(RO, .50 + K(t, (.52, 0), (.95, .10)), kz + mola(t, tc, .012, 60, 14), K(t, (0, .12), (tc, -.02), (.52, -.02), (.95, .30)), K(t, (.52, 0), (.95, -.42)))
    poe(O['fa'], F); B.segura(0, F, 'cabo', 0, GI['faca0'], (-1, .2, -.35))
    # as duas metades se separam e balançam
    ab = K(t, (tc, 0), (tc + .12, .035, 'o'))
    for k, sg in (('m1', -1), ('m2', 1)):
        g = treme_pudim(O[k], t, tc); arruma(O[k], (PE[0], PE[1], .05), RO, sg * .21, ab, sg * ab * .9 + g * .6)
    # colher: entra por baixo da metade da direita e sobe até a boca
    pt = Vector((.20, PE[1] + .02, .055)); bo = B.boca_em(.06)
    def co(t):
        p = K(t, (0, (.62, -1.05, .42)), (.36, (.55, -1.12, .11)), (.54, tuple(pt)), (.66, (pt.x, pt.y + .02, .20)), (1.10, (bo.x + .02, bo.y - .34, bo.z - .22), 's'))
        return colher_em(p, K(t, (0, (-.75, -.30, -.42)), (.5, (-.88, -.25, -.16)), (.66, (-.85, .0, -.05)), (1.10, (-.45, .85, .06))), (0, 0, 1))
    C = co(t); poe(O['co'], C); B.segura(1, C, 'pinca', -.05, K(t, (0, GI['co_a']), (.6, GI['co_a']), (1.1, GI['co_b'])), (1, .1, -.5))
    if t > .54:
        T0 = arruma(O['m2'], (PE[0], PE[1], .05), RO, .21, .035, .03); w = mola(t, .56, .10, 24, 4)
        poe(O['m2'], C @ co(.54).inverted() @ T0 @ Matrix.Rotation(w, 4, 'Y')); O['m2'].scale = (K(t, (.7, 1), (1.1, .72)),) * 3


def bel_(t):
    mostra('B', 'co', 'pr', 'm1'); luz(); B = O['B']
    arruma(O['m1'], (PE[0], PE[1], .05), RO, -.21, .035, -.03); O['m1'].scale = (1,) * 3
    v = vida(t, 2); mast = math.sin((t - 1.1) * 15.5) * K(t, (1.1, 1), (1.7, .7), (2.35, 1))      # mastiga
    f = fala('b1', t, .62, .75); ac = bate(t, 1.52, .26) + bate(t, 2.08, .34)
    if f is None: f = (.50 + .05 * mast, .05 + .05 * abs(mast)) if t < 1.28 or t > 2.70 else (.55, .06)
    bo = K(t, (1.1, .95), (1.9, .9), (2.6, .75))
    B.pose((BL[0] + v[0] * .5, BL[1], BL[2] + v[1] * .4 - .015 * abs(mast)), (.05, K(t, (1.1, 0), (1.45, -.07)), .06), (K(t, (1.1, -.05), (1.35, .02)) + .05 * ac + .018 * mast, K(t, (1.1, .02), (1.5, -.17), (2.85, -.15)) + v[2], K(t, (1.1, 0), (1.5, .10), (2.35, .10), (2.62, .22))),
           ombros=(.09, .02 + .05 * ac), solto=atraso(lambda x: (K(x, (1.1, -.05), (1.35, .02)) + .05 * bate(x, 2.08, .34), K(x, (1.1, .02), (1.5, -.17)), 0), t, .09, 2.2),
           bochecha=(bo + .10 * mast, bo - .10 * mast), olhar=(K(t, (1.1, .0), (1.3, .18), (2.38, .18), (2.55, .80, 'o')), K(t, (1.1, -.35), (1.35, .06), (2.38, .02), (2.55, .30))),
           palp=palp(K(t, (1.1, .62), (1.4, .46), (2.4, .46), (2.6, .30)), t, 1.80), sobr=(K(t, (1.1, .0), (1.5, .07), (2.4, .05), (2.6, .13)), .10), boca=f, curva=.12)
    B.mancha.scale = (1.3, .5, .8)
    bel_mao_no_rosto(B, .012 * mast)
    # a colher sai limpa da boca, espeta o ar em "Deixei" e aponta a metade que ficou em "metade"
    b0 = B.boca_em(-.02)
    p = K(t, (1.1, tuple(b0)), (1.18, tuple(b0)), (1.30, (b0.x + .10, b0.y - .32, b0.z - .04)), (1.50, (b0.x + .60, b0.y - .34, b0.z + .02), 'o'), (1.90, (b0.x + .58, b0.y - .36, b0.z - .01)), (2.12, (b0.x + .22, b0.y - .56, b0.z - .40), 'b'), (2.85, (b0.x + .24, b0.y - .54, b0.z - .38)))
    C = colher_em(p, K(t, (1.1, (-.42, .85, .10)), (1.18, (-.42, .85, .10)), (1.50, (.10, .05, 1.0)), (1.90, (.06, .0, 1.0)), (2.12, (-.55, -.50, -.35), 'b'), (2.85, (-.55, -.48, -.30))), K(t, (1.18, (0, 0, 1)), (1.50, (-.4, -1, .1)), (1.9, (-.4, -1, .1)), (2.12, (0, -.6, .8))))
    poe(O['co'], C); B.segura(1, C, 'pinca', -.05, K(t, (1.18, GI['co_b']), (1.50, GI['co_c']), (1.9, GI['co_c']), (2.12, GI['co_d'])), (1, .1, -.6), .012 * mast)


def valdir_(t):
    mostra('V', 'pa'); luz(rim=420); V = O['V']
    sobe = lambda x: K(x, (2.85, -.85), (3.12, 0, 'b'))
    v = vida(t, 3); f = fala('v1', t, .95, .95); ac = bate(t, 3.22, .24) + bate(t, 3.62, .34) * 1.2 + bate(t, 5.05, .26) + bate(t, 5.55, .34) * 1.3
    aponta = K(t, (4.35, 0), (4.95, .85), (5.06, 1, 'o'))
    cab = lambda x: (K(x, (2.85, .12), (3.15, -.07, 'b'), (4.3, -.05), (4.95, .05), (5.9, .09)), K(x, (4.2, 0), (4.9, .05)), K(x, (2.85, .0), (3.3, -.06), (4.3, -.06), (4.9, .13), (6.1, .11)))
    c = cab(t); z = 1.48 + sobe(t)
    V.pose((.02 + v[0] * .5, .95, z + v[1] * .3 + K(t, (3.95, 0), (4.35, .045), (5.0, .0)) - .02 * ac), (K(t, (2.85, .10), (3.15, -.03, 'b'), (4.35, -.05), (5.05, .09), (6.1, .11)) + .02 * ac, 0, K(t, (4.35, -.04), (5.0, .07))), (c[0] + .085 * ac, c[1] + v[2] + .03 * bate(t, 3.62, .5), c[2]),
           ombros=(K(t, (3.95, 0), (4.35, .035), (5., 0)), .06 + K(t, (3.95, 0), (4.35, .035), (5., -.03))),
           solto=(mola(t, 3.02, .75, 13, 2.6) + mola(t, 5.05, -.18, 13, 3), mola(t, 3.08, .30, 11, 2.4), 0),
           olhar=(K(t, (3.0, -.10), (4.40, -.10), (4.56, .72, 'o'), (5.00, .74), (5.10, -.05, 'o')), K(t, (3.0, .0), (4.4, .0), (4.56, -.52, 'o'), (5.0, -.5), (5.1, .0, 'o'))),
           palp=palp(K(t, (2.85, .22), (3.3, .30), (4.2, .40), (4.6, .26), (5.08, .34), (6.0, .42)), t, 3.16, 4.40, 5.90), sobr=(K(t, (2.85, .10), (3.3, .04), (4.3, .02), (5.0, .0), (5.5, .045)), K(t, (3.0, -.12), (4.3, -.20), (5.05, -.34))), boca=f, curva=-.10, repouso=(.56, .03, -.24))
    B = prancheta_em(V.T @ Vector((-.40, -.56, -.44 + v[2])), (-.12, -1, .16), (.05, .16, 1)); poe(O['pa'], B); prende(V, B)
    # dedo erguido, como quem jura; na pausa desce e aponta a esponja
    al = V.T @ Vector((.60, -.48, .30)); sac = .075 * bate(t, 3.62, .34) + .045 * bate(t, 3.24, .26)
    H = KM(t, (2.85, mao_em(al - Vector((0, 0, .25)), (0, -.1, 1), (-.25, -1, 0))), (3.18, mao_em(al, (-.06, -.12, 1), (-.30, -1, 0)), 'b'), (4.0, mao_em(al, (-.05, -.10, 1), (-.30, -1, 0))), (4.35, mao_em(al + Vector((.02, .06, .07)), (.02, .05, 1), (-.30, -1, 0))),
           (5.05, mao_em(V.T @ Vector((.46, -.86, -.22)), (.62, -.62, -.42), (-.55, -.1, -.9)), 'o'), (6.1, mao_em(V.T @ Vector((.47, -.88, -.25)), (.62, -.62, -.47), (-.55, -.1, -.9))))
    H = Matrix.Translation((0, -sac, sac)) @ H; V.mao(1, H, 'aponta', KM_dobra(t))


def KM_dobra(t):
    return K(t, (4.35, (1, .1, -.75)), (5.05, (1, .5, -.55)))


def pinga(t, t0, t1, chao=.02, k=.85):
    """Gota que engorda no canto da esponja, cai em t1 e vira uma pocinha. Devolve quando bate no chão."""
    p = ponta_da_esponja(O['es']); k *= O['es'].scale.x; g = O['go']; cr = K(t, (t0, .45), (t1, 1.2)); q = max(0, t - t1); z = p.z - .05 * cr * k - 5.2 * q * q
    e = 1 + min(.55, q * 3.2); g.location = (p.x, p.y, z if z > chao else -.4); g.scale = (.8 * cr * k / e ** .5, .8 * cr * k / e ** .5, 1.35 * cr * k * e)
    tb = t1 + math.sqrt((p.z - .1) / 5.2); s = K(t, (tb, .01), (tb + .09, .8, 'o'), (tb + .4, 1)); O['poca'].location = (p.x, p.y - .02, 0 if t > tb else -.1); O['poca'].scale = (s, s, 1); return tb


def esponja_(t):
    mostra('es', 'de', 'go', 'poca', 'pi_'); luz(key=430, fill=260, rim=1300, rim2=900, mesa=120, amb=.08); O['es'].location = (.02, -1.2, 0); O['es'].rotation_euler = (0, 0, -.98); O['es'].scale = (1.7,) * 3; O['de'].location = (.86, -.45, 0); O['de'].scale = (1.5,) * 3
    pinga(t, 6.10, 6.55, k=.6)


def trio_(t):
    mostra('V', 'B', 'C', 'pr', 'm1', 'co', 'pa', 'fa'); luz(); poe(O['fa'], eixos((.20, -.88, .03), (-.75, -.62, 0), (.6, -.8, 0))); V, B, C = O['V'], O['B'], O['C']
    O['pr'].location = (-.36, -1.45, 0); arruma(O['m1'], (-.36, -1.45, .05), RO, -.21, .035, -.03); O['m1'].scale = (1,) * 3
    def vira(t, a): return K(t, (8.02 + a, 0), (8.30 + a, 1, 's'))              # da pia, fora do quadro, para o prato, um atrás do outro
    v1, v2, v3 = vida(t, 1), vida(t, 2), vida(t, 3)
    a = vira(t, .0); ol = lambda f, p, x: tuple(m + (n - m) * K(x, (0, 0), (.7, 1)) for m, n in zip(f, p))
    V.pose((-.06, .90, 1.86), (.10, 0, .04), (.20, 0, lerp(.42, -.10, a) + v3[0]), ombros=(0, .04), olhar=ol((.55, -.50), (-.10, -.80), a), palp=palp(.34, t, 8.10), sobr=(.02, -.26), repouso=(.52, .03, -.24), solto=(0, mola(t, 8.2, .2, 11, 2.5), 0))
    P = prancheta_em(V.T @ Vector((-.36, -.56, -.46)), (-.12, -1, .16), (.05, .16, 1)); poe(O['pa'], P); prende(V, P)
    V.mao(1, mao_em(V.T @ Vector((.72, -.80, -.46)), KM_v(t, (.30, -.80, -.50), (.12, -.75, -.62), 8.5, 8.9), (-.6, .1, -.85)), 'aponta', (1, .4, -.6), 'solta', K(t, (8.5, 0), (8.9, 1)))
    a = vira(t, .05); g = K(t, (8.42, 0), (8.76, 1))
    B.pose((-.84, .15, .76), (.06, .04, .16), (.12 + .10 * bate(t, 8.42, .36), lerp(.05, -.03, a), lerp(.50, .30, a) + v2[1]), ombros=(.03, .05 + .05 * bate(t, 8.42, .36)), olhar=ol((.60, -.35), (.45, -.62), a), palp=palp(K(t, (8.0, .30), (8.4, .20), (8.9, .12)), t, 8.16, 8.62), sobr=(K(t, (8.3, .05), (8.6, .13)), .16),
           boca=(K(t, (8.4, .52), (8.55, .36), (8.8, .45)), .05), curva=-.1, bochecha=(K(t, (7.6, .75), (8.42, .75), (8.62, .1)),) * 2, gole=g if 0 < g < 1 else None)
    C_ = colher_em((-.55, -.95, .34), (.45, -.45, -.40), (0, 0, 1)); poe(O['co'], C_); B.segura(1, C_, 'pinca', -.05, GI['co_t'], (.2, .5, -1)); B.mao(0, mao_em((-1.32, -.62, .10), (.25, -1, -.12), (0, -.1, -1)), 'mesa', (-1, .2, .1))
    a = vira(t, .10)
    C.pose((.92, .20, .72), (.05, -.03, -.10), (.10, lerp(-.04, -.10, a), lerp(-.05, -.30, a) + v1[1]), ombros=(.05, .05), olhar=ol((.10, -.70), (-.62, -.55), a), palp=palp(.05, t, 8.24), sobr=(K(t, (7.6, .05), (8.6, .10)), .36), repouso=(K(t, (8.3, .34), (8.9, .6)), K(t, (8.3, .20), (8.9, .05)), K(t, (8.3, -.1), (8.9, .22))))
    C.mao(0, mao_em((.70, -.42, .62), (.50, -.10, .85), (.55, .75, .1)), 'concha', (-.6, .2, -1)); C.mao(1, mao_em((1.06, -.44, .64), (-.55, -.20, .80), (-.35, .92, .1)), 'solta', (1, .2, -.8))


def KM_v(t, a, b, t0, t1):
    return tuple(p + (q - p) * K(t, (t0, 0), (t1, 1)) for p, q in zip(a, b))


def cida_(t):
    mostra('C', 'pr', 'm1', 'q1', 'q2', 'fa'); luz(mesa=90); C = O['C']; tc = TCHAC[1]; O['pr'].location = PE
    esconde(O['m1'], True); v = vida(t, 4); f = fala('c1', t, .95, .95)
    ac = bate(t, 9.30, .24) + bate(t, 9.92, .26) + 1.3 * bate(t, 10.32, .42); sor = K(t, (10.45, 0), (10.9, 1))
    cb = lambda x: (K(x, (9.0, .22), (9.30, .02, 'o'), (10.3, -.06), (10.72, .02)), K(x, (9.0, .0), (9.35, -.10), (9.95, .08), (10.4, .15), (10.72, .12)), K(x, (9.0, -.10), (9.30, -.10), (10.4, -.18)))
    c = cb(t)
    C.pose((.06 + v[0] * .5, .08, .74 + .03 * ac - bate(t, tc - .05, .22, .045)), (.07 + .03 * bate(t, tc - .05, .25), K(t, (9.2, 0), (10.4, .04)), 0), (c[0] - .05 * ac, c[1] + v[1], c[2]), solto=tuple(1.3 * x for x in atraso(cb, t, .10, 1.4)),
           ombros=(K(t, (9.3, 0), (9.6, .05), (10.3, .13, 'o'), (11.1, .10)), K(t, (9.3, .03), (10.3, .12, 'o'), (10.62, .14), (tc, .0, 'i'), (10.95, .09))), olhar=(K(t, (9.0, 0), (9.22, -.12, 'o'), (9.85, -.12), (9.95, .30, 'o'), (10.3, .30), (10.4, -.10, 'o')), K(t, (9.0, -.8), (9.22, .02, 'o'), (10.0, .35), (10.4, .06))),
           palp=palp(K(t, (9.0, .22), (9.3, .02), (10.6, .02), (10.95, .16)), t, 9.12, 10.82), sobr=(K(t, (9.0, .04), (9.4, .11), (10.35, .16), (11, .11)), .38), boca=f, curva=.30, repouso=(K(t, (9.0, .5), (10.7, .7), (10.95, .98)), .05, K(t, (9.0, .1), (10.9, .42))))
    # corta sem olhar
    kz = K(t, (9.0, .58), (9.9, .62), (10.60, .70), (tc, .155, 'i'), (11.1, .155)); F = corte(-RO, .50, kz + mola(t, tc, .012, 60, 14), K(t, (10.6, .16), (tc, -.02, 'i')))
    poe(O['fa'], F); C.segura(1, F, 'cabo', 0, GI['faca1'], (1, .3, -.3))
    ab = K(t, (tc, 0), (tc + .12, .030, 'o'))
    for k, sg in (('q1', -1), ('q2', 1)):
        g = treme_pudim(O[k], t, tc); arruma(O[k], (PE[0], PE[1], .05), -RO, sg * .12, ab, sg * ab * .9 + g * .6)
    # a outra mão: "vai que..." com a palma para cima
    H = KM(t, (9.0, mao_em((-.48, -.50, .42), (.05, -1, .1), (.2, -.1, -1))), (9.35, mao_em((-.50, -.60, .62), (-.12, -.65, .70), (.35, -.25, .9)), 'b'), (9.95, mao_em((-.53, -.60, .66), (-.15, -.60, .72), (.35, -.25, .9))), (10.40, mao_em((-.60, -.60, .80), (-.34, -.42, .80), (.40, -.30, .85)), 'b'), (11.1, mao_em((-.59, -.60, .77), (-.33, -.42, .80), (.40, -.30, .85))))
    C.mao(0, H, 'solta', (-1, .3, -.7), 'aberta', K(t, (9.1, 0), (9.4, .7), (10.0, .7), (10.4, 1)))


def quarto_(t):
    mostra('V', 'B', 'pr', 'r1', 'r2', 're', 'fa', 'co'); luz(key=520, mesa=120); V, B = O['V'], O['B']; tc = TCHAC[2]; O['pr'].location = PE
    V.pose((0, .30, 1.10), (.30, 0, 0), (.3, 0, 0), olhar=(0, -.8)); B.pose((-1.35, -.45, .74), (.1, 0, .5), (.2, 0, .3))
    y = PE[1]; R_ = eixos((-.40 + K(t, (11.1, -.10), (11.32, 0, 'o')), y + .22, .10), (.10, -1, 0), (-1, 0, 0)); poe(O['re'], R_); V.mao(0, mao_em((-.52, y + .60, .24), (.16, -1, -.20), (.10, -.15, -1)), 'mesa', (-1, .4, .2))
    kz = K(t, (11.1, .62), (11.55, .60), (11.76, .68), (tc, .155, 'i'), (12.02, .155), (12.2, .5)); F = corte(-RO, .50, kz, K(t, (11.7, .14), (tc, -.02, 'i')), K(t, (11.1, .12), (11.35, 0))); poe(O['fa'], F); V.segura(1, F, 'cabo', 0, GI['faca2'], (1, .4, .2))
    ab = K(t, (tc, 0), (tc + .10, .024, 'o'))
    for k, sg in (('r1', -1), ('r2', 1)):
        g = treme_pudim(O[k], t, tc); T0 = arruma(O[k], (PE[0], y, .05), -RO, sg * .08, ab, sg * ab * .9 + g * .6)
        if k == 'r1': T1 = T0
    # a colher da Bel leva a outra parte assim que a faca encosta no prato
    def co(t): return colher_em(K(t, (11.80, (-.72, y - .62, .20)), (12.00, (-.05, y - .14, .06), 'o'), (12.06, (-.05, y - .14, .10)), (12.25, (-.62, y - .45, .40), 'i')), (.92, .35, -.10), (0, 0, 1))
    C = co(t); poe(O['co'], C); B.segura(1, C, 'pinca', -.05, GI['co_q'], (0, .6, -1))
    if t > 12.0: poe(O['r1'], C @ co(12.0).inverted() @ T1)


def oitavo_(t):
    mostra('V', 'pa', 'ca'); luz(rim=420); V = O['V']; v = vida(t, 5); f = fala('v3', t, .85, .9); ac = bate(t, 12.50, .24) + bate(t, 12.98, .3)
    esc = math.sin(t * 27) * K(t, (12.25, 1), (12.52, 1), (12.62, 0), (13.15, 0), (13.22, 1))                     # escreve, para, olha, escreve
    V.pose((.02, .95, 1.50 + v[1] * .3), (.06, 0, .03), (K(t, (12.25, .20), (12.45, .20), (12.62, .05), (13.1, .04), (13.3, .20)) + .04 * ac, .03 + v[2], K(t, (12.25, .06), (12.6, -.04), (13.3, .06))), ombros=(.03, .05 + .006 * esc),
           olhar=(K(t, (12.45, .12), (12.60, .02, 'o'), (13.12, .02), (13.24, .12)), K(t, (12.45, -.80), (12.60, .02, 'o'), (13.12, .0), (13.24, -.8))), palp=palp(K(t, (12.4, .42), (12.6, .16), (13.1, .20), (13.3, .42)), t, 12.42), sobr=(K(t, (12.25, .0), (12.6, -.02), (13.0, .02)), -.36), boca=f, curva=-.12, repouso=(.50, .03, -.2), solto=(mola(t, 12.3, .1, 12, 2), 0, 0))
    V.suor.location = (.31, K(t, (12.25, -.275), (13.5, -.33)), K(t, (12.25, 1.02), (12.8, .96), (13.1, .72, 'i'), (13.5, .60)))
    B = prancheta_em(V.T @ Vector((-.06, -.66, -.42)), (0, -.62, -.78), (0, -.80, .60)); poe(O['pa'], B); prende(V, B, .42, -.10)
    # caneta na folha: a ponta corre a linha
    pt = B @ Vector((-.02 - .10 * K(t, (12.25, -1), (12.55, .4), (13.2, .4), (13.5, 1)) + .008 * esc, -.034, .02 + .014 * esc)); z = (B.to_3x3() @ Vector((.30, .90, .35))).normalized(); lev = K(t, (12.55, 0), (12.68, .05), (13.12, .05), (13.2, 0))
    N = eixos(pt - z * .245 + Vector((0, 0, lev)), z, (1, 0, 0)); poe(O['ca'], N); V.segura(1, N, 'pinca', .06, GI['caneta'], (1, .3, -.6))


def avos_(t):
    mostra('V', 'pr', 'pi', 'far', 'far2'); luz(key=430, fill=90, rim=520, mesa=130, amb=.32); V = O['V']; O['pr'].location = PE; f = fala('v4', t, .7, .8); v = vida(t, 6)
    tr = tuple(.0045 * math.sin(t * w + i) for i, w in enumerate((71, 83, 64)))
    V.pose((.06, .22, .29), (.22, 0, 0), (.10 + .03 * bate(t, 14.0, .3), K(t, (13.5, -.03), (15.2, .05)), v[1]), olhar=(K(t, (13.5, -.05), (14.6, -.1), (15.2, .05)), K(t, (13.5, -.62), (14.35, -.60), (15.1, -.18))), palp=K(t, (13.5, .10), (14.4, .02), (15.2, .02)), sobr=(K(t, (13.5, .02), (15.1, .13)), -.12), boca=f, curva=-.05, repouso=(.42, .05, 0), pupila=K(t, (13.5, 1), (15, .80)))
    V.suor.location = (.31, -.30, K(t, (13.5, .95), (15.2, .74)))
    O['far'].location = (PE[0], PE[1] - .10, .052); O['far'].rotation_euler = (0, 0, .2)
    p = K(t, (13.5, (.10, PE[1] - .12, .42)), (13.98, (.012, PE[1] - .125, .175)), (14.22, (.012, PE[1] - .125, .150)), (14.40, (.012, PE[1] - .125, .150)), (15.25, (.06, PE[1] - .14, .40)))
    p = Vector(p) + Vector(tr) * K(t, (13.5, .5), (14.4, 1.4), (15.2, 1.6)); z = Vector((-.42, .10, -.80)).normalized(); P = eixos(p - z * .265, z, (.2, 1, 0)); poe(O['pi'], P); abre_pinca(O['pi'], K(t, (13.9, 1), (14.12, 1), (14.32, .22, 'o')))
    q = Vector((.012, PE[1] - .125, .142)); O['far2'].location = q if t < 14.40 else Vector(p) + Vector((0, 0, -.008)); O['far2'].rotation_euler = (0, mola(t, 14.42, .3, 30, 5), .2)
    V.segura(1, P, 'pinca', .02, GI['pinca'], (1, .4, -.2)); V.mao(0, mao_em((-.86, -.55, .10), (.45, -1, -.12), (0, -.1, -1)), 'mesa', (-1, .2, .1))


def lupa_(t):
    mostra('V', 'B', 'C', 'pr', 'lu', 'pa', 'fag'); luz(mesa=110); V, B, C = O['V'], O['B'], O['C']; O['pr'].location = (-.17, -.98, 0); O['far'].location = (-.17, -1.02, .052); O['far'].rotation_euler = (0, 0, .2)
    v1, v2, v3 = vida(t, 1), vida(t, 2), vida(t, 3); junto = K(t, (15.25, 0), (15.7, 1, 'o')); ata = 1 if t >= 17.45 else 0      # de perto, as duas abrem espaço para ele
    # Valdir: segura a lupa; em "Consta em ata" fecha os olhos e assente
    f = fala('v5', t, .85, .85); ac = bate(t, 17.90, .30) + 1.4 * bate(t, 18.52, .5); sol = K(t, (17.45, 0), (17.75, 1), (18.9, 1))
    V.pose((-.10, .30 - .06 * junto, 1.24 - .05 * junto + v3[0] * .3), (.24, 0, -.12), (.24 - .16 * sol + .09 * ac, .03 * math.sin(t), K(t, (15.3, 0), (16.9, 0), (17.2, -.16), (17.5, -.12), (17.8, 0)) + v3[1]), ombros=(0, .04), solto=(.04 * math.sin(t * 3), 0, 0),
           olhar=(K(t, (16.9, 0), (17.05, -.55, 'o'), (17.45, -.5), (17.6, 0)), K(t, (16.9, -.8), (17.05, -.45, 'o'), (17.45, -.4), (17.65, .05))), palp=palp(K(t, (15.3, .26), (17.0, .30), (17.5, .34), (17.85, .98), (18.75, .98), (18.95, .40)), t, 15.9), sobr=(K(t, (15.3, .0), (17.0, .10), (17.7, .05), (18.5, .09)), K(t, (15.3, -.28), (17.05, -.05), (17.8, -.12))), boca=f, curva=-.12, repouso=(.50, .03, -.22))
    lc = Vector((-.155 + v3[2] * .8, -1.42 + v3[0] * .5, K(t, (15.25, .50), (15.65, .36, 'o'), (17.7, .36), (18.1, .39)) + v3[1] * .6))      # centro do vidro, entre a câmera e o farelo
    L = eixos(lc + Vector((.575, .06, .0)), (-1, -.10, .0), (0, -.36, .93)); poe(O['lu'], L); V.segura(1, L, 'cabo', .0, GI['lupa'], (.0, .2, -1))
    O['fag'].location = lc + Vector((-v3[2] * .8, .10, -.01 - v3[1])); O['fag'].rotation_euler = (.30, 0, .1); O['fag'].scale = (K(t, (15.25, .8), (15.65, 1.12, 'o'), (16, 1.05)),) * 3
    P = prancheta_em(V.T @ Vector((-.34, -.52, -.52)), (-.1, -1, .2), (.05, .2, 1)); poe(O['pa'], P); prende(V, P)
    # Bel: cochicha para o lado, sem tirar os olhos do farelo; em "ainda tem" encara o Valdir
    f = fala('b2', t, .85, .8); ac = bate(t, 15.58, .25) + bate(t, 16.05, .3) + 1.2 * bate(t, 17.42, .35)
    cb = lambda x: (K(x, (15.25, .20), (16.5, .18), (16.85, .02), (17.8, .10), (18.4, .20)), K(x, (15.25, .02), (15.7, .10), (16.8, -.04), (17.5, -.06), (18.4, .10)), K(x, (15.25, .30), (16.5, .32), (16.85, .50), (17.6, .50), (18.3, .32)))
    c = cb(t)
    B.pose((-.86 + .05 * junto - .20 * ata, .06, .56 + v1[0] * .4 - .10 * ata), (.10, .02 - .10 * ata, .16), (c[0] + .05 * ac, c[1], c[2] + v1[1]), solto=atraso(cb, t, .1, 1.6), ombros=(.02, .04 + K(t, (16.9, 0), (17.3, .07), (17.8, .0))), olhar=(K(t, (16.5, .42), (16.7, .62, 'o'), (17.9, .60), (18.3, .42)), K(t, (15.3, -.62), (16.5, -.62), (16.7, .42, 'o'), (17.9, .4), (18.3, -.6))),
           palp=palp(K(t, (15.3, .44), (16.7, .40), (17.4, .52), (18.3, .44)), t, 16.55, 18.1), sobr=(K(t, (15.3, .04), (16.9, .13), (17.8, .06)), K(t, (15.3, .10), (16.9, -.04), (17.8, .1))), boca=f, curva=.16, repouso=(K(t, (17.6, .7), (18.0, .82)), .04, K(t, (15.3, .15), (17.7, .34))))
    B.mao(0, mao_em((-1.22, -.60, .10), (.30, -1, -.12), (0, -.1, -1)), 'mesa', (-1, .2, .1)); B.mao(1, KM(t, (16.7, mao_em((-.72, -.50, .10), (.35, -1, -.12), (0, -.1, -1))), (17.0, mao_em((-.66, -.56, .26), (.40, -.85, .30), (.1, -.2, 1)), 'b'), (17.8, mao_em((-.66, -.56, .24), (.40, -.85, .28), (.1, -.2, 1))), (18.2, mao_em((-.72, -.50, .10), (.35, -1, -.12), (0, -.1, -1)))), 'mesa', (.2, .6, -1), 'aberta', K(t, (16.7, 0), (17.0, 1), (17.8, 1), (18.2, 0)))
    # Cida: esperança; assente rápido depois de "ainda tem"
    sim = sum(bate(t, 17.55 + i * .22, .22) for i in range(3)); cc = lambda x: (.20 + .09 * sum(bate(x, 17.55 + i * .22, .22) for i in range(3)), K(x, (15.25, .04), (15.8, -.02)), K(x, (15.25, -.24), (16.6, -.26), (17.0, -.44), (17.5, -.34), (18.4, -.26)))
    c = cc(t)
    C.pose((1.05 - .05 * junto - .06 * ata, .10, .52 + v2[0] * .4), (.10, .02, -.16), (c[0], c[1], c[2] + v2[1]), solto=atraso(cc, t, .1, 2.2), ombros=(K(t, (17.3, .03), (17.6, .10)), K(t, (17.3, .03), (17.6, .10))), olhar=(K(t, (16.75, -.50), (16.9, -.72, 'o'), (17.5, -.70), (17.7, -.5)), K(t, (16.75, -.62), (16.9, .10, 'o'), (17.5, .1), (17.7, -.60))), palp=palp(.05, t, 16.2, 17.5, 18.6), sobr=(K(t, (15.3, .07), (17.0, .08), (17.5, .15)), .38), repouso=(K(t, (15.3, .42), (17.3, .45), (17.6, .85)), K(t, (15.3, .20), (17.6, .10)), K(t, (15.3, -.05), (17.6, .36))))
    C.mao(0, mao_em((.76, -.50, .10), (-.30, -1, -.12), (0, -.1, -1)), 'mesa', (-.2, .6, -1)); C.mao(1, mao_em((1.32, -.55, .10), (-.30, -1, -.12), (0, -.1, -1)), 'mesa', (1, .2, .1))


def formiga_(t):
    mostra('V', 'B', 'C', 'FG', 'pr'); luz(mesa=60); V, B, C, G = O['V'], O['B'], O['C'], O['FG']; O['pr'].location = (-1.05, -1.75, 0)
    # a formiga ergue o farelo, faz força e parte
    x = K(t, (19.60, -.30), (20.0, -.18, 'i'), (21.55, .82, 'l')); up = K(t, (19.10, 0), (19.22, -.10), (19.42, .06, 'b'), (19.55, 0)); fase = (x + .30) / (.16 * .46 * 2) ; r = K(t, (19.45, .25), (19.75, 1.15))
    G.anda((x, -2.05, .012 * abs(math.sin(fase * 2 * math.pi)) + max(0, up) * .3), r, .46, fase, olhar=(K(t, (19.4, 0), (19.6, .3)), K(t, (19.1, .8), (19.5, .75), (19.7, .1))), antena=(.12 * math.sin(t * 19), .12 * math.sin(t * 17 + 1)), palp=palp(.10, t, 19.52, 20.6), repouso=(.75, .04, .30))
    G.carga.location.z = .685 + up * .5; G.carga.rotation_euler = (.10 * math.sin(fase * 12.6), .12 * math.sin(fase * 6.3), 0)
    def seg(a): return K(t - a, (19.60, -.20), (20.0, -.13, 'i'), (21.55, .80, 'l'))
    for g, a, loc, base, sob, pal, rep, s in ((V, .05, (.0, .50, .92), 0, (.05, -.12), .20, (.48, .04, -.15), 3), (B, .0, (-.86, .22, .38), .34, (.09, .12), .28, (.5, .05, 0), 1), (C, .10, (.94, .22, .36), -.34, (.12, .36), .02, (.36, .22, -.1), 2)):
        k = seg(a); v = vida(t, s); g.pose(loc, (.10, .02 * k, base * .4), (.14, .10 * k, base * .55 + (k - loc[0] * .35) * .50 + v[1]), olhar=(max(-.8, min(.8, (k - loc[0] * .8) * .75)), -.55), palp=palp(pal, t, 20.05 + a), sobr=sob, repouso=rep, solto=(0, .1 * (seg(a + .1) - k), 0))
    B.mao(0, mao_em((-1.30, -.55, .10), (.3, -1, -.12), (0, -.1, -1)), 'mesa', (-1, .2, .3)); B.mao(1, mao_em((-.52, -.70, .10), (.2, -1, -.12), (0, -.1, -1)), 'mesa', (.1, .8, -.6))
    C.mao(0, mao_em((.54, -.70, .10), (-.2, -1, -.12), (0, -.1, -1)), 'mesa', (-.1, .8, -.6)); C.mao(1, mao_em((1.32, -.55, .10), (-.3, -1, -.12), (0, -.1, -1)), 'mesa', (1, .2, .3))
    V.mao(0, mao_em((-1.75, .2, .2), (0, -1, 0), (0, 0, -1)), 'mesa', (-1, .2, .3)); V.mao(1, mao_em((1.75, .2, .2), (0, -1, 0), (0, 0, -1)), 'mesa', (1, .2, .3))


def gentil_(t):
    mostra('V'); luz(key=600, rim=380); V = O['V']; v = vida(t, 7); f = fala('v6', t + D, .9, .9); d = K(t, (21.55, 0), (22.0, 1), (23.05, 1.25)); ac = bate(t, 21.95, .28) + bate(t, 22.20, .4)
    V.pose((.02 + v[0] * .4, .70 - .12 * d, 1.16 - .10 * d), (.16 + .12 * d, .03, 0), (.10 + .05 * d + .04 * ac, K(t, (21.55, 0), (22.1, .13)) + v[2], K(t, (21.55, 0), (22.40, .02), (22.75, .20))), ombros=(.02, .04), solto=(-.35 - .1 * d + mola(t, 21.9, .25, 10, 2), 0, 0),
           olhar=(K(t, (22.40, -.02), (22.55, .60, 'o'), (22.90, .60), (23.0, .0)), K(t, (21.55, -.55), (22.40, -.55), (22.55, -.40, 'o'), (22.9, -.4), (23.0, -.55))), palp=palp(K(t, (21.55, .22), (22.1, .32)), t, 21.72, 22.44), sobr=(K(t, (21.55, .04), (22.0, .11), (22.7, .15)), K(t, (21.55, -.05), (22.0, .20))), boca=f, curva=.10, repouso=(.74, .035, .26))
    V.mao(0, mao_em(V.T @ Vector((-.24, -.52, -.50)), (.80, .12, .45), (.05, 1, .1)), 'mesa', (-1, .2, -.4))
    a, b = V.T @ Vector((.46, -.72, -.42)), V.T @ Vector((.50, -.84, -.30))
    V.mao(1, KM(t, (21.55, mao_em(a, (-.1, -.8, .3), (-.3, -.2, .9))), (22.25, mao_em(a, (.0, -.8, .35), (-.3, -.25, .9))), (22.75, mao_em(b, (.62, -.60, .26), (-.25, -.45, .85)), 'b'), (23.05, mao_em(b, (.64, -.60, .24), (-.25, -.45, .85)))), 'solta', (1, .3, -.6), 'aberta', K(t, (22.2, .3), (22.75, 1)))


def fim_(t):
    mostra('es', 'FG', 'go', 'poca', 'pi_'); luz(key=420, fill=260, rim=1200, rim2=900, mesa=60, amb=.14); G = O['FG']; O['es'].location = (.36, -.45, 0); O['es'].rotation_euler = (0, 0, -.98); O['es'].scale = (2.35,) * 3
    # olha a esponja lá em cima, a gota cai, o farelo escorrega, e ela encara a câmera
    s = K(t, (23.25, 0), (23.62, 1), (24.26, 1), (24.42, 0)); cam = K(t, (24.26, 0), (24.42, 1, 'b')); G.anda((-.12, -2.05, .02 * bate(t, 24.26, .18)), K(t, (23.05, .85), (23.25, .85), (23.62, 1.15), (24.26, 1.15), (24.42, .12, 'b')), .50, .1, cabeca=-.24 * s, olhar=(.40 * s, .85 * s - .05 * cam),
        antena=(K(t, (23.5, 0), (23.8, .5), (24.4, .5), (24.6, -.35)), K(t, (23.5, 0), (23.8, .55), (24.45, .55), (24.7, -.4))), palp=palp(K(t, (23.2, .15), (23.6, 0), (24.4, .0), (24.7, .10)), t, 23.28, 24.27), repouso=(K(t, (23.25, .7), (23.7, .42), (24.42, .55)), K(t, (23.25, .04), (23.7, .22), (24.26, .22), (24.42, .03)), K(t, (23.25, .2), (23.7, -.4), (24.42, -.5))))
    c = K(t, (23.82, 0), (24.02, 1, 'i')); q = max(0, t - 24.02); G.carga.location = (-.20 * c, .16 * c, .685 - .06 * c - 9 * q * q); G.carga.rotation_euler = (.5 * c, -.9 * c - 3 * q, 0); G.raiz.location.z += .012 * mola(t, 24.02, 1, 30, 8)
    if .685 - .06 * c - 9 * q * q < .05: G.carga.location = (-.34, .22, .07); G.carga.rotation_euler = (.2, .1, .4)
    pinga(t, 23.05, 23.42, k=.40)


# giro do punho em volta de cada cabo (Gente.melhor_giro ajuda a achar)
GI = dict(faca0=3.32, faca1=3.0, faca2=3.6, co_a=3.3, co_b=3.6, co_c=4.1, co_d=5.24, co_t=5.35, co_q=0., caneta=2.5, pinca=3.3, lupa=3.6)
CENAS = dict(prato=prato_, bel=bel_, valdir=valdir_, esponja=esponja_, trio=trio_, cida=cida_, quarto=quarto_, oitavo=oitavo_, avos=avos_, lupa=lupa_, ata=lupa_, formiga=lambda t: formiga_(t - D), gentil=lambda t: gentil_(t - D), fim=lambda t: fim_(t - D))


def atua(t, q):
    nome = tomada(t)[0]
    for g in ('V', 'B', 'C'): O[g].aviso.clear()
    CENAS[nome](t); O['V'].suor.scale = (1, .8, 1.5) if nome in ('oitavo', 'avos') else (.001,) * 3; enquadra(t, TOMADAS_3D); bpy.context.scene.view_settings.exposure = dict(esponja=.10, fim=.30).get(nome, .55)


if __name__ == '__main__': rodar(globals())
