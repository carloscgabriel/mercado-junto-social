"""Quadro parado do ensaio de "Dentro da geladeira", episódio 1: a travessa que se apresenta como escondidinho."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..')); sys.path.insert(0, os.path.join(AQUI, '..', 'geladeira'))
import base3d
from base3d import *
import cena as G


def travessa():
    """Travessa de louça com purê gratinado e um bigode de purê (o disfarce)."""
    M['louca'] = massa('louca', (.70, .20, .07), .22, .05, 6, .6); M['louca2'] = massa('louca2', (.86, .80, .68), .25, .05, 6, .6)
    M['pure'] = massa('pure', (.90, .74, .36), .55, .5, 5); M['grat'] = massa('grat', (.55, .25, .05), .5, .5, 7)
    b = Boneco('travessa', -.72, .62, .27, .185, M['louca'], .22, .22, (M['grat'], .16, .042, .27))
    n = 56
    def anel(z, w, d):
        p = []
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); q = (abs(c) ** 3.6 + abs(s) ** 3.6) ** (-1 / 3.6)
            p.append((w * q * c, d * q * s, z))
        return p
    v = anel(0, .98, .62) + anel(.04, 1.0, .64) + anel(.78, 1.10, .70) + anel(.80, 1.17, .77) + anel(.88, 1.17, .77) + anel(.88, 1.06, .66) + anel(.70, 1.04, .64)
    f = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(6) for j in range(n)] + [tuple(range(n - 1, -1, -1))]
    o = obj('tr', malha('tr', v, f), M['louca'], b.corpo); torto(o, .02, 1.1, 3); lisa(o)
    for sg in (-1, 1):
        esfera('alca', .2, M['louca'], b.corpo, (sg * 1.22, 0, .80), (.9, 1.3, .35), 24, 14)
    r = random.Random(6)
    cu = esfera('cu', 1, M['pure'], b.corpo, (0, 0, .80), (1.04, .64, .34), 60, 34); torto(cu, .10, 3.2, 5)
    for i in range(46):                                    # picos gratinados
        a, q = r.uniform(0, 6.28), math.sqrt(r.random()) * .92
        x, y = q * math.cos(a) * 1.0, q * math.sin(a) * .6
        g = esfera('pi', r.uniform(.09, .15), M['grat' if r.random() < .5 else 'pure'], b.corpo, (x, y, .80 + .33 * math.sqrt(max(0, 1 - q * q))), (1.2, 1, .75), 14, 9); torto(g, .05, 5, i)
    b.bigode = bpy.data.objects.new('big', None); bpy.context.scene.collection.objects.link(b.bigode); b.bigode.parent = b.corpo; b.bigode.location = (0, -.80, .385)
    for sg in (-1, 1):
        for i in range(5):
            g = esfera('bg', .095 - i * .013, M['pure'], b.bigode, (sg * (.05 + i * .085), 0, .012 - (i - 1.2) ** 2 * .012 + (.05 if i == 4 else 0)), (1.25, .7, .8), 16, 10); torto(g, .05, 5, i)
    return b


G.monta_velho = G.monta
bpy.ops.wm.read_factory_settings(use_empty=True)
G.monta(); T = travessa()
larg, am = int(sys.argv[1]), int(sys.argv[2])
G.atua(3.0, 72)
esconde(S['novo'].raiz, True); esconde(S['pote'].raiz, True)
S['cebola'].raiz.location = (-.62, .55, 0); S['cebola'].pose((-.78, .10, 0), .45, 0, 0, 1, (.80, .05), .44, .18, (-.05, -.30), None, (.7, .03, -.35), -.25, 0)
for i, (b, x, y) in enumerate(S['velhos']):
    b.pose((x - .25, y + .25, 0), .5, 0, 0, 1, (.75, -.1), .47, .2, (0, 0), None, (.72, .02, -.22), 0, 0)
T.pose((.72, -.55, 0), -.16, 0, 0, 1, (-.30, .10), .36, .06, (.05, .12), (.5, .30), (.6, .2, .2), .30, 0)
c = S['cam']; p, a = Vector((.10, -6.0, 1.15)), Vector((.50, 0, .92)); c.location = p; c.rotation_euler = (a - p).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 44
c.data.dof.focus_distance = 4.75; c.data.dof.aperture_fstop = .8
config(larg, am); os.makedirs(f'{AQUI}/stills', exist_ok=True)
bpy.context.scene.view_settings.exposure = .7
bpy.context.scene.render.filepath = f'{AQUI}/stills/travessa.png'; bpy.ops.render.render(write_still=True)
