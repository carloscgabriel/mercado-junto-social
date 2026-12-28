"""Rosto de cada morador de "Consta em Ata" em quadro quadrado, para conversa simulada e capa.

Uso: python3 avatares.py <pasta de saída> [lado em pixels, padrão 480]     -> valdir.png, bel.png, cida.png
"""
import os, sys
from elenco import *
from casa import *
FUNDO = {'valdir': (.10, .28, .46), 'bel': (.42, .20, .50), 'cida': (.62, .34, .06)}


def main(saida, lado):
    bpy.ops.wm.read_factory_settings(use_empty=True); materiais(); materiais_casa(); luzes(); camera(); os.makedirs(saida, exist_ok=True)
    G = dict(valdir=valdir(), bel=bel(), cida=cida()); m, e = emissivo('fundo_av', (1, 1, 1), .8)
    obj('fundo_av', malha('fundo_av', [(-6, 2.4, -5), (6, 2.4, -5), (6, 2.4, 6), (-6, 2.4, 6)], [(0, 1, 2, 3)]), m)
    P = dict(valdir=dict(loc=(0, 0, 0), cabeca=(.02, 0, -.10), olhar=(.10, .02), palp=.30, sobr=(.02, -.12), repouso=(.52, .03, -.20)),
             bel=dict(loc=(0, 0, 0), cabeca=(.02, .10, .14), olhar=(-.10, .02), palp=.50, sobr=(.0, .06), repouso=(.52, .03, .22)),
             cida=dict(loc=(0, 0, 0), cabeca=(.0, -.08, -.08), olhar=(.0, .05), palp=.03, sobr=(.05, .22), repouso=(.62, .30, .42)))
    for k, e_ in (('key', 520), ('fill', 170), ('rim', 330), ('rim2', 190), ('mesa_luz', 0)): S[k].data.energy = e_
    for n, g in G.items():
        for x, y in G.items(): y.some(x != n)
        g.pose(**P[n]); e.inputs[0].default_value = (*FUNDO[n], 1); z = g.zcab + {'valdir': .60, 'bel': .60, 'cida': .56}[n]
        for i, sg in enumerate((-1, 1)): g.mao(i, mao_em((sg * .7, -.2, -1.6), (0, -.1, -1), (-sg, 0, 0)), 'solta')
        c = S['cam']; c.location = (0, -6.2, z + .10); c.rotation_euler = (Vector((0, 0, z)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = {'valdir': 122, 'bel': 112, 'cida': 98}[n]; c.data.dof.use_dof = False
        config(lado, 32); r = bpy.context.scene.render; r.resolution_y = lado; r.filepath = f'{saida}/{n}.png'; bpy.ops.render.render(write_still=True); print('>>', n, flush=True)


if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 480)
