"""Dentro da geladeira: amostra técnica de 23/12/2026 (23 s, nove tomadas, seis personagens)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from base3d import *

random.seed(7)
R = roteiro(__file__)
FIM = R['fim']
INTEIRAS = ('abre',)            # a porta, a pessoa e a luz mudam o quadro todo
LARGURAS = {'velhos': 1.9}      # a câmera 2D passeia pelos três leites


# ---------------------------------------------------------------- materiais
def aneis(nome):
    """Face cortada da cebola roxa: anéis a partir do centro."""
    m, n, l = novo_mat(nome)
    b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .38; b.inputs['Specular IOR Level'].default_value = .5
    tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); cx = n.new('ShaderNodeCombineXYZ')
    le = n.new('ShaderNodeVectorMath'); le.operation = 'LENGTH'
    ns = n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 2.2
    ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .09
    mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 9.5
    fr = n.new('ShaderNodeMath'); fr.operation = 'FRACT'
    cr = n.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0; e[0].color = (.42, .06, .22, 1); e[1].position = .16; e[1].color = (.80, .42, .56, 1)
    x = e.new(.34); x.color = (.93, .80, .84, 1); y = e.new(.86); y.color = (.90, .72, .79, 1); z = e.new(1.); z.color = (.5, .09, .28, 1)
    l.new(tc.outputs['Object'], sx.inputs[0]); l.new(sx.outputs[0], cx.inputs[0]); l.new(sx.outputs[2], cx.inputs[2])
    l.new(cx.outputs[0], le.inputs[0]); l.new(tc.outputs['Object'], ns.inputs['Vector'])
    l.new(ns.outputs[0], ad.inputs[0]); l.new(le.outputs['Value'], ad.inputs[2]); l.new(ad.outputs[0], mu.inputs[0])
    l.new(mu.outputs[0], fr.inputs[0]); l.new(fr.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], b.inputs['Base Color'])
    return m


def materiais():
    materiais_rosto()
    M['leite'] = massa('leite', (.90, .90, .87), .5, .22, 7)
    M['leite_v'] = massa('leite_v', (.74, .71, .60), .6, .3, 7)
    M['azul'] = massa('azul', (.035, .20, .62), .5, .2, 8)
    M['azul_v'] = massa('azul_v', (.07, .17, .40), .6, .25, 8)
    M['casca'] = massa('casca', (.20, .025, .11), .42, .35, 6, .5)
    M['aneis'] = aneis('aneis')
    M['filme'] = filme('filme')
    M['pelo'] = massa('pelo', (.80, .78, .74), .9, .6, 22)
    M['creme'] = massa('creme', (.86, .73, .50), .5, .2, 6)
    M['choco'] = massa('choco', (.13, .045, .02), .5, .2, 8)
    M['rosa'] = massa('rosa', (.80, .22, .30), .5, .2, 8)
    M['verm'] = massa('verm', (.62, .035, .045), .4, .18, 8)
    M['feijao'] = massa('feijao', (.10, .025, .012), .22, .1, 6, .6)
    M['parede'] = massa('parede', (.72, .78, .82), .42, 0)
    M['prat'] = massa('prat', (.55, .70, .74), .12, 0, brilho=.7)
    M['ovo'] = massa('ovo', (.74, .43, .25), .55, .15, 14)
    M['alface'] = massa('alface', (.16, .42, .06), .55, 0)
    M['tomate'] = massa('tomate', (.62, .04, .02), .25, 0)
    M['mostarda'] = massa('mostarda', (.82, .50, .02), .4, 0)
    M['tampa'] = massa('tampa', (.10, .30, .12), .45, 0)
    M['porta'] = massa('porta', (.70, .74, .77), .4, 0)
    M['escuro'] = massa('escuro', (.02, .02, .025), .6, 0)


# ---------------------------------------------------------------- personagens
def caixa_leite(nome, novo, sem):
    c1, c2 = (M['leite'], M['azul']) if novo else (M['leite_v'], M['azul_v'])
    b = Boneco(nome, -.445, 1.02, .19, .165 if novo else .155, c1, .17, .66)
    L, H = .86, 1.36
    corpo = caixa(nome + '_corpo', L, L, H, c1, .055, b.corpo, (0, 0, 0), .035 if novo else .05, sem, 5, True)
    faixa = caixa(nome + '_faixa', L + (.025 if novo else .075), L + (.025 if novo else .075), .36, c2, .03, b.corpo, (0, 0, .13), .02, sem, 3, True)
    x, y = L / 2 - .02, L / 2 - .02
    v = [(-x, -y, H - .03), (x, -y, H - .03), (x, y, H - .03), (-x, y, H - .03), (-x, -.03, H + .36), (x, -.03, H + .36), (x, .03, H + .36), (-x, .03, H + .36)]
    f = [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)]
    teto = obj(nome + '_teto', malha('teto', v, f), c1, b.corpo)
    bv = teto.modifiers.new('b', 'BEVEL'); bv.width = .03; bv.segments = 3; bv.limit_method = 'NONE'; aplicar(teto); torto(teto, .03, sem=sem); lisa(teto)
    teto.modifiers.new('w', 'WEIGHTED_NORMAL')
    caixa(nome + '_aba', L - .02, .075, .2, c2, .025, b.corpo, (0, 0, H + .42), .02, sem, 3)
    texto(nome + '_t', 'LEITE', .27, c1, b.corpo, (0, -L / 2 - (.03 if novo else .055), .31), ext=.014)
    if not novo:
        b.corpo.rotation_euler = (0, [.03, -.045, .02][sem % 3], 0)
    return b


def cebola():
    b = Boneco('cebola', -.03, .74, .215, .175, M['casca'], .21, .38, (M['pelo'], .17, .05, .26))
    R = .62
    v, f, seg, an = [], [], 40, 16
    for i in range(an + 1):
        th = (math.pi / 2) * i / an
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            v.append((R * math.sin(th) * math.cos(ph), R * math.cos(th) * .95, R * math.sin(th) * math.sin(ph)))
    for i in range(an):
        for j in range(seg):
            a, c = i * seg + j, i * seg + (j + 1) % seg
            f.append((a, a + seg, c + seg, c))
    o = obj('ceb_casca', malha('cc', v, f), M['casca'], b.corpo, (0, 0, .6)); torto(o, .05, 1.5, 4); lisa(o)
    d = obj('ceb_face', malha('cf', [(0, 0, 0)] + [(R * .985 * math.cos(2 * math.pi * j / seg), .0, R * .985 * math.sin(2 * math.pi * j / seg)) for j in range(seg)],
                              [(0, j + 1, (j + 1) % seg + 1) for j in range(seg)]), M['aneis'], b.corpo, (0, -.012, .6))
    # raiz e pontinha
    for i in range(9):
        a = random.uniform(-.5, .5)
        r = esfera('fio', .014, M['pelo'], b.corpo, (a * .16, .1 + random.random() * .1, -.0), (1, 1, 3 + random.random() * 3), 8, 6)
        r.rotation_euler = (random.uniform(-.5, .5), a, 0)
    esfera('ponta', .07, M['casca'], b.corpo, (.02, .12, 1.23), (1, 1, 1.9), 14, 10)
    fl = esfera('ceb_filme', .74, M['filme'], b.corpo, (0, .06, .61), (1.0, .86, 1.0), 48, 30); torto(fl, .13, 2.4, 8)
    b.filme = fl
    return b


def pote():
    b = Boneco('pote', -.63, .80, .27, .185, M['creme'], .24, .43, (M['choco'], .16, .038, .28))
    v, f = [], []
    n, camadas = 48, [(0, .90), (.06, .95), (.6, 1.0), (1.18, 1.05)]

    def anel(z, k, w=1.82, d=1.22, r=.3):
        p = []
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s_ = math.cos(a), math.sin(a)
            e = 5.
            q = (abs(c) ** e + abs(s_) ** e) ** (-1 / e)
            p.append((w / 2 * k * q * c, d / 2 * k * q * s_, z))
        return p
    for z, k in camadas:
        v += anel(z, k)
    for i in range(len(camadas) - 1):
        for j in range(n):
            a, c = i * n + j, i * n + (j + 1) % n
            f.append((a, c, c + n, a + n))
    f.append(tuple(range(n - 1, -1, -1)))
    base = len(v); v += anel(1.18, .99); v += anel(.95, .97)
    for j in range(n):
        k = (j + 1) % n
        f.append((3 * n + j, 3 * n + k, base + k, base + j)); f.append((base + j, base + k, base + n + k, base + n + j))
    o = obj('pote_c', malha('pc', v, f), M['creme'], b.corpo); torto(o, .03, 1.2, 2); lisa(o)
    # rótulo napolitano em três faixas
    for i, c in enumerate(('choco', 'rosa', 'leite')):
        vv = anel(.07 + i * .065, 1.012 * (.95 + .05 * (.07 + i * .065) / .6)) + anel(.128 + i * .065, 1.012 * (.95 + .05 * (.128 + i * .065) / .6))
        g = obj('faixa', malha('fx', vv, [(j, (j + 1) % n, (j + 1) % n + n, j + n) for j in range(n)]), M[c], b.corpo); torto(g, .03, 1.2, 2); lisa(g)
    b.tampa = bpy.data.objects.new('tampa', None); bpy.context.scene.collection.objects.link(b.tampa); b.tampa.parent = b.corpo; b.tampa.location = (0, .62, 1.17)
    vv = anel(0, 1.09) + anel(.16, 1.09) + anel(.2, 1.05) + anel(.2, .93) + anel(.16, .9)
    ff = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
    ff += [tuple(range(4 * n, 5 * n)), tuple(range(n - 1, -1, -1))]
    t = obj('tampa_m', malha('tp', vv, ff), M['verm'], b.tampa, (0, -.62, 0)); torto(t, .03, 1.2, 5); lisa(t)
    t.modifiers.new('w', 'WEIGHTED_NORMAL')
    b.placa = caixa('placa', 1.12, .03, .27, M['rosa'], .03, b.corpo, (0, -.655, .19), .012, 3, 3)
    texto('sorvete2', 'SORVETE', .235, M['leite'], b.corpo, (0, -.685, .185), ext=.01)
    # feijão lá dentro
    rnd = random.Random(3)
    for i in range(150):
        a, r = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.random())
        g = esfera('fj', .085, M['feijao'], b.corpo, (r * .78 * math.cos(a), r * .5 * math.sin(a), .98 + rnd.random() * .13 + (1 - r) * .08), (1.35, .85, .8), 14, 10)
        g.rotation_euler = (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, 6.28))
    obj('fundo_fj', malha('ff', anel(1.0, .95), [tuple(range(n))]), M['feijao'], b.corpo)
    return b


# ---------------------------------------------------------------- cenário
def cenario():
    # paredes: fundo com nervuras, laterais, teto e chão de vidro
    caixa('fundo', 6.4, .2, 9, M['parede'], .05, None, (0, 2.0, 1.2))
    for i in range(9):
        caixa('nerv', .10, .10, 9, M['parede'], .045, None, (-2.6 + i * .65, 1.9, 1.2))
    for sg in (-1, 1):
        caixa('lat', .3, 5.0, 9, M['parede'], .08, None, (sg * 3.05, -.4, 1.2))
        for z in (-.12, 2.72):
            caixa('trilho', .16, 4.2, .1, M['parede'], .04, None, (sg * 2.86, -.2, z - .06))
    caixa('teto', 6.4, 5, .3, M['parede'], .08, None, (0, -.4, 5.4))
    S['cima'] = []
    for z in (0, 2.85):
        pp = [caixa('prat', 5.7, 3.9, .07, M['prat'], .025, None, (0, -.05, z - .037)),
              caixa('friso', 5.72, .1, .15, M['leite'], .04, None, (0, -2.02, z - .03))]
        if z:
            S['cima'] += pp
    # em cima: ovos na caixinha e um pote de mostarda
    for i in range(4):
        x = -1.75 + i * .62
        S['cima'].append(caixa('berco', .58, .62, .26, M['pelo'], .1, None, (x, -1.0, 2.85), .03, i, 4, True))
    S['ovos'] = []
    for i in range(4):
        x = -1.75 + i * .62
        o = Boneco(f'ovo{i}', -.245, .52, .088, .078, M['ovo'], .06, .33)
        g = esfera('ovo', .29, M['ovo'], o.corpo, (0, 0, .42), (1, 1, 1.28), 32, 22)
        for v in g.data.vertices:
            v.co.x *= 1 - .22 * v.co.z / .29; v.co.y *= 1 - .22 * v.co.z / .29
        S['ovos'].append((o, x)); S['cima'].append(o.raiz)
    S['cima'] += [caixa('most', .62, .62, 1.25, M['mostarda'], .2, None, (1.25, -.7, 2.85), .03, 2, 6, True),
                  esfera('mostt', .17, M['verm'], None, (1.25, -.7, 4.25), (1, 1, 1.7), 20, 14),
                  caixa('most2', .5, .5, .9, M['tampa'], .12, None, (2.1, -.2, 2.85), .03, 5, 5, True)]
    # embaixo: gaveta de verduras
    rnd = random.Random(5)
    for i in range(26):
        a = esfera('alf', .5, M['alface'], None, (rnd.uniform(-2.4, .4), rnd.uniform(-1.2, .8), -1.7 + rnd.random() * .5), (1, .9, .28), 18, 12)
        torto(a, .35, 2.6, i); a.rotation_euler = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 6))
    for i in range(6):
        esfera('tom', .42, M['tomate'], None, (.9 + (i % 3) * .72, -1.0 + (i // 3) * .8, -1.55), (1, 1, .86), 28, 18)
    caixa('gav', 5.6, 3.4, .1, M['prat'], .03, None, (0, 0, -2.0))
    # porta e cozinha (só aparecem na tomada de abertura, vistas de dentro)
    S['porta'] = bpy.data.objects.new('porta', None); bpy.context.scene.collection.objects.link(S['porta']); S['porta'].location = (3.2, -2.95, 0)
    caixa('porta_m', 6.5, .35, 9.2, M['porta'], .1, S['porta'], (-3.25, 0, 1.2))
    for z in (-.6, 1.5, 3.4):
        caixa('porta_p', 5.4, .5, .5, M['prat'], .08, S['porta'], (-3.25, .4, z))
    m, S['coz'] = emissivo('cozinha', (1, .86, .62), 0)
    S['fora'] = []
    p = obj('cozinha', malha('cz', [(-14, -9, -7), (14, -9, -7), (14, -9, 11), (-14, -9, 11)], [(0, 1, 2, 3)]), m); S['fora'].append(p)
    for x, z, w, h, c in ((-4.5, 4.4, 3.2, 3.0, (.55, .30, .14)), (.5, 5.0, 4, 2.2, (.50, .28, .13)), (4.4, 1.2, 2.2, 5.4, (.35, .42, .40)), (-2.6, -.6, 5.6, 1.2, (.62, .55, .46))):
        mm, e = emissivo('mov', c, 0); S.setdefault('moveis', []).append(e)
        S['fora'].append(obj('mov', malha('mv', [(x - w / 2, -8.8, z - h / 2), (x + w / 2, -8.8, z - h / 2), (x + w / 2, -8.8, z + h / 2), (x - w / 2, -8.8, z + h / 2)], [(0, 1, 2, 3)]), mm))


def pessoa():
    """Alguém de pé na cozinha, grande e desfocado (a cabeça fica fora do quadro), com a mão segurando o leite pelos lados."""
    M['pele'] = massa('pele', (.50, .25, .15), .6, .12, 6)
    M['camisa'] = massa('camisa', (.72, .30, .06), .8, .3, 7)
    S['pessoa'] = bpy.data.objects.new('pessoa', None); bpy.context.scene.collection.objects.link(S['pessoa'])
    tr = caixa('tronco', 3.5, 1.7, 7.6, M['camisa'], .75, S['pessoa'], (1.75, -5.9, 1.5), 0, 0, 8); torto(tr, .16, .7, 2)
    esfera('ombro', .85, M['camisa'], S['pessoa'], (.15, -5.4, 3.6), (1, 1, 1.15), 24, 16)
    S['braco'] = bpy.data.objects.new('braco', None); bpy.context.scene.collection.objects.link(S['braco'])
    S['manga'] = esfera('manga', 1, M['camisa'], None, (0, 0, 0), (.5, .5, 1), 24, 16)
    S['ante'] = esfera('ante', 1, M['pele'], None, (0, 0, 0), (.24, .24, 1.6), 24, 16)
    esfera('palma', .34, M['pele'], S['braco'], (0, -.10, 0), (1.4, .5, .95), 24, 16)
    for i in range(4):
        esfera('dedo', .095, M['pele'], S['braco'], (-.50, .22 - abs(i - 1.3) * .03, .30 - i * .185), (1, 3.4, .98), 16, 12)
    esfera('polegar', .11, M['pele'], S['braco'], (.50, .20, .16), (1, 3.0, 1.05), 16, 12)


def luzes():
    S['lamp'] = area('lamp', (0, .7, 5.0), (0, -.2, 0), 2.2, (.92, .97, 1.0))           # lâmpada da geladeira
    S['key'] = area('key', (-3.4, -5.0, 4.6), (0, 0, .7), 2.4, (.80, .90, 1.0))           # "luar" principal
    S['fill'] = area('fill', (3.6, -5.2, 1.2), (0, 0, .7), 3.6, (.36, .52, 1.0))
    S['rim'] = area('rim', (2.4, 1.6, 3.9), (0, -.3, .8), 1.4, (.30, .72, 1.0))
    S['rim2'] = area('rim2', (-2.6, 1.6, 2.4), (0, -.3, .8), 1.0, (.55, .45, 1.0))
    S['porta_luz'] = area('porta_luz', (-1.0, -8.0, 3.2), (0, 0, .8), 4.5, (1, .84, .60))
    mundo()


# ---------------------------------------------------------------- câmera por tomada
TOMADAS_3D = {
    'abre': dict(pos=(0.8, 1.78, 1.92), alvo=(0.52, -3.0, 0.62), lente=21, pos2=(0.78, 1.7, 1.86), foco=2.1, fstop=.30),
    'leite': dict(pos=(1.05, -4.25, 0.84), alvo=(0.62, 0, 0.99), lente=45),
    'velhos': dict(pos=(-1.3, -3.5, 0.95), alvo=(-1.3, 0.5, 0.97), lente=43),
    'ceb1': dict(pos=(-0.98, -3.15, 0.32), alvo=(-1.2, -0.9, 0.73), lente=37, inclina=0.06),
    'ceb2': dict(pos=(2.35, -2.75, 2.05), alvo=(-0.42, -0.25, 0.62), lente=31),
    'pote1': dict(pos=(2.42, -3.55, 1.02), alvo=(1.9, 0.45, 0.7), lente=42),
    'leite2': dict(pos=(0.12, -2.55, 0.72), alvo=(0.62, 0, 1.03), lente=36, inclina=-0.13),
    'pote2': dict(pos=(1.98, -2.55, 0.84), alvo=(1.95, 0.3, 0.72), lente=47),
    'pote3': dict(pos=(1.72, -1.95, 2.55), alvo=(1.95, 0.3, 0.88), lente=33, inclina=0.04),
}


# ---------------------------------------------------------------- atuação
def atua(t, q):
    nome, x = enquadra(t, TOMADAS_3D)
    # porta: abre em 0,25 s, fecha em 1,55 s
    ab = ease((t - .12) / .36) if t < 1.15 else 1 - ease((t - 1.28) / .30)
    ab = max(0, min(1, ab))
    S['porta'].rotation_euler = (0, 0, ab * 1.75)
    abre = nome == 'abre'
    for o in S['porta'].children:
        o.hide_render = not abre
    for o in S['fora']:
        o.hide_render = not abre
    S['coz'].inputs[1].default_value = 1.7 * ab if abre else 0
    for e in S['moveis']:
        e.inputs[1].default_value = 1.5 * ab if abre else 0
    S['porta_luz'].data.energy = 620 * ab if abre else 0
    S['lamp'].data.energy = 260 * ab if abre else 0
    noite = 0.0 if abre else 1.0
    S['key'].data.energy = 330 * noite; S['fill'].data.energy = 75 * noite
    S['rim'].data.energy = 230 * noite + 6; S['rim2'].data.energy = 90 * noite + 4
    if nome in ('pote1', 'pote2'):   # o pote fica mais na sombra: confissão
        S['key'].data.energy = 235; S['fill'].data.energy = 60; S['rim'].data.energy = 330
    if nome == 'pote3':
        S['key'].data.energy = 300; S['fill'].data.energy = 90

    esconde(S['cebola'].raiz, nome == 'velhos')
    for o in S['cima']:
        esconde(o, nome in ('pote3', 'abre', 'ceb2'))
    for n_ in ('lamp', 'rim2'):
        S[n_].hide_render = S[n_].data.energy < 1
    # leite novo: desliza para dentro, freia e balança
    d = back_out((t - .52) / .45, 1.2)
    lx, ly = .62, lerp(-3.4, -.05, d) - 3.2 * (1 - ease((t - .10) / .34))   # longe enquanto a porta está fechada
    bal = math.sin((t - .85) * 17) * .10 * math.exp(-(t - .85) * 3.2) if t > .85 else -.05 * (1 - d)
    # a mão põe o leite, solta e volta
    solta = ease((t - .98) / .26)
    mao = Vector((lx + lerp(0, .30, solta), min(ly, .1) - .50 - solta * 3.0, .80 + solta * .35)); ombro = Vector((.15, -5.4, 3.6))
    S['braco'].location = mao; S['braco'].rotation_euler = (0, 0, 0)
    pul = mao + Vector((0, -.22, .02)); cot = pul.lerp(ombro, .55); cot.z -= .35
    for o, p, f, r in ((S['ante'], pul, cot, .20), (S['manga'], cot, ombro, .46)):
        d = f - p; o.location = (p + f) / 2; o.scale = (r, r, d.length / 2 + r * .8); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for o in list(S['pessoa'].children) + list(S['braco'].children) + [S['ante'], S['manga']]:
        o.hide_render = nome != 'abre'
    b1 = visema('l1', t); b5 = visema('l5', t)
    am, rz, palp, olhar, sb = 1., .0, .10, (0, 0), (0, 0)
    fala1 = FALAS['l1'][0]
    if nome == 'leite':
        u = t - fala1
        for ini in (.12, 1.0, 2.5):        # um pulinho por frase
            if 0 <= u - ini < .42:
                k = (u - ini) / .42; am *= 1 + .13 * math.sin(k * math.pi * 2) * (1 - k * .4)
        rz = math.sin(u * 5.2) * .09; olhar = (math.sin(u * 2.3) * .35, .05)
        palp = .02
        if 1.72 <= u < 2.45:               # risadinha: olhos fechados
            palp = .92; am *= 1 + .035 * math.sin(u * 42)
        if t < 1.92:
            palp = .95 if t < 1.85 else .4
    elif nome == 'leite2':
        rz = .34; olhar = (.62, .02); palp = .03; am = 1 + (.05 * math.sin((t - 16.3) * 9) if t < 16.75 else 0)
    elif nome in ('pote1', 'pote3', 'pote2'):
        rz = .5; olhar = (.8, 0)
    elif nome in ('velhos', 'ceb1', 'ceb2'):
        rz = -.55; olhar = (-.7, -.05); palp = .08
    S['novo'].pose((lx, ly, 0), rz, bal, 0, am, olhar, 1 if pisca(t, (2.75, 18.3, 12.1)) else palp, .55 if palp > .9 else 0, sb,
                   b1 if b1 and nome == 'leite' else (b5 if b5 and nome == 'leite2' else None),
                   (1.0, .5, .85) if nome == 'leite' else ((.34, .3, 0) if nome == 'leite2' else (.8, .04, .3)), .55 if nome == 'leite' else .1, q)

    # leites velhos: tédio, piscam juntos, viram devagar
    b2 = visema('l2', t)
    for i, (b, x0, y0) in enumerate(S['velhos']):
        olh = .75 if nome not in ('ceb1', 'ceb2') else -.2
        fecha = pisca(t, (7.18, 7.26))
        meio = i == 1
        yy = y0 + (.0 if t > 1.2 else 0)
        choque = .05 * math.exp(-(t - .9) * 5) * math.sin((t - .9) * 30) if t > .9 else 0
        b.pose((x0, yy, 0), .42 - i * .07, 0, choque, 1., (olh, -.05), 1 if fecha else (.47 if not (meio and b2) else .40), .2, (0, 0),
               b2 if meio and b2 else None, (.72, .02, -.22), -.18, q)

    # cebola: resmunga, suspira, fala com o corpo todo
    b3 = visema('l3', t); u = t - FALAS['l3'][0]
    rx, amc, palp, olh, sb, rzc = 0, 1., .46, (.25, .0), (-.05, -.30), .28
    if 0 <= u < 5.6:
        env = 1 if b3 else 0
        if .35 < u < 1.0: sb = (.05, -.48); palp = .2; amc *= 1.05      # QUARTO
        if 2.55 < u < 3.25:                                            # suspiro
            k = math.sin((u - 2.55) / .7 * math.pi); amc = 1 + .10 * k if u < 2.9 else 1 - .07 * k; palp = .8; sb = (.04, .30)
        if u >= 3.25: olh = (-.1 + .5 * math.sin(int(u * 2.5) * 1.3), .05); rzc = [.30, .12, .34, .02][int((u - 3.25) / .55) % 4]; sb = (.0, -.38); palp = .3
    S['cebola'].pose((-1.18, -.95, 0), rzc, rx, .0, amc, olh, 1 if pisca(t, (9.2, 12.5)) else palp, .18, sb, b3, (.7, .03, -.35), -.25, q)

    # pote de sorvete
    b4 = visema('l4', t); b6 = visema('l6', t); v = t - FALAS['l6'][0]
    olh, palp, sb, rzp, amp = (-.55, -.35), .42, (.0, .42), -.10, 1.
    if nome == 'pote1':
        k = ease((t - 14.2) / .5); olh = (lerp(-.7, .05, k), lerp(-.1, -.55, k)); palp = .40
    if nome == 'pote2':
        olh = ((-.7 if v < .5 else .55) if v < 1.0 else 0, -.05); palp = .16 if v < 1.0 else .5; rzp = -.12
    abre_t = 0
    if nome == 'pote3':
        abre_t = back_out((t - 20.74) / .40, 1.6) * 1.25; olh = (-.25, .75); palp = .14; rzp = -.12; sb = (.05, .60)
        if t > 22.0: olh = (0, .5); palp = .3
    S['pote'].pose((1.95, .45, 0), rzp, 0, 0, amp, olh, 1 if pisca(t, (13.9, 15.9, 19.7, 21.95)) else palp, .12, sb,
                   b4 if b4 and nome == 'pote1' else (b6 if b6 and nome in ('pote2', 'pote3') else None), (.62, .03, -.55), -.35, q)
    S['pote'].tampa.rotation_euler = (-abre_t, 0, 0)

    # ovos: figurantes, só acompanham com os olhos
    for i, (o, x) in enumerate(S['ovos']):
        alvo = {'abre': (.4, -.3), 'leite': (.8, -.8), 'velhos': (-.1, -.9), 'ceb1': (-.2, -.9), 'ceb2': (-.2, -.9)}.get(nome, (.9, -.8))
        o.pose((x, -1.0, 2.93), alvo[0] * .25, .12, 0, 1., alvo, 1 if pisca(t, (3 + i * .4, 9 + i * .3, 16 + i * .5, 12.2 + i * .1)) else .1, 0, (0, 0), None, (.5, .25 if nome == 'pote3' and t > 21.2 else .03, 0), 0, q)


def monta():
    materiais(); cenario(); pessoa(); luzes(); camera()
    S['novo'] = caixa_leite('novo', True, 9)
    S['velhos'] = [(caixa_leite(f'velho{i}', False, i), x, y) for i, (x, y) in enumerate(((-2.25, .62), (-1.30, .72), (-.36, .60)))]
    S['cebola'] = cebola(); S['pote'] = pote()


if __name__ == '__main__':
    rodar(globals())
