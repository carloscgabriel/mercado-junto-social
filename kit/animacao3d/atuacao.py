"""Atuação por quadros-chave: tudo é função do tempo, então qualquer quadro pode ser gravado sozinho.

K(t, (t0, v0), (t1, v1, 'curva'), ...)   valor no instante t; números ou tuplas. A curva vale para chegar àquela chave:
    's' suave (padrão), 'o' chega freando, 'i' sai devagar, 'b' passa do ponto e volta, 'l' reta, 'h' pula.
bate(t, t0, dur, f)       impulso que sobe e volta a zero (aceno de cabeça na sílaba forte, tranco)
mola(t, t0, f, w, a)      balanço que morre (gelatina, crachá, objeto que para)
vida(t, s)                tremor lento, para ninguém ficar congelado
atraso(f, t, d, g)        o que vem solto (cabelo, crachá) chega depois do corpo
"""
import math
from mathutils import Matrix, Vector, Euler, Quaternion


def _c(x, k):
    if k == 'h': return 0. if x < 1 else 1.
    x = max(0., min(1., x))
    if k == 'l': return x
    if k == 'o': return 1 - (1 - x) ** 3
    if k == 'i': return x ** 3
    if k == 'b': y = x - 1; return y * y * (2.9 * y + 1.9) + 1
    return x * x * (3 - 2 * x)


def K(t, *ch):
    if t <= ch[0][0]: return ch[0][1]
    for a, b in zip(ch, ch[1:]):
        if t < b[0]:
            x = _c((t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else 's')
            if isinstance(a[1], (tuple, list)): return tuple(p + (q - p) * x for p, q in zip(a[1], b[1]))
            return a[1] + (b[1] - a[1]) * x
    return ch[-1][1]


def bate(t, t0, dur=.28, f=1.):
    x = (t - t0) / dur
    return f * math.sin(math.pi * x) ** 1.4 if 0 < x < 1 else 0.


def mola(t, t0, f=1., w=26., a=7.):
    return f * math.exp(-(t - t0) * a) * math.sin((t - t0) * w) if t > t0 else 0.


def vida(t, s=0, f=.012):
    return tuple(f * (math.sin(t * w + s * 2.1 + i) * .6 + math.sin(t * w * 1.9 + s + i * 2.3) * .4) for i, w in enumerate((1.7, 1.3, 2.1)))


def soma(*v):
    return tuple(sum(x) for x in zip(*v))


def atraso(f, t, d=.09, g=.8):
    """Diferença entre onde o corpo estava há pouco e onde está: f(t) devolve uma tupla."""
    return tuple((a - b) * g for a, b in zip(f(t - d), f(t)))


# ---------------------------------------------------------------- matrizes
def eixos(loc, z, x):
    """Objeto em loc com o eixo Z apontando para z e o X o mais perto possível de x."""
    z = Vector(z).normalized(); x = Vector(x); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
    return Matrix.Translation(loc) @ Matrix((x, y, z)).transposed().to_4x4()


def mao_em(pulso, dedos, palma):
    """Mão solta: posição do pulso, para onde apontam os dedos e para onde olha a palma."""
    z = Vector(dedos).normalized(); y = -Vector(palma); y = (y - z * y.dot(z)).normalized(); x = y.cross(z)
    return Matrix.Translation(pulso) @ Matrix((x, y, z)).transposed().to_4x4()


def entre(A, B, x):
    """Matriz entre A e B (0 a 1)."""
    x = max(0., min(1., x)); la, qa, _ = A.decompose(); lb, qb, _ = B.decompose()
    return Matrix.Translation(la.lerp(lb, x)) @ qa.slerp(qb, x).to_matrix().to_4x4()


def KM(t, *ch):
    """Como o K, para matrizes."""
    if t <= ch[0][0]: return ch[0][1]
    for a, b in zip(ch, ch[1:]):
        if t < b[0]: return entre(a[1], b[1], _c((t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else 's'))
    return ch[-1][1]


def poe(o, M):
    """Põe um objeto sem pai na matriz M, preservando a escala dele."""
    l, q, _ = M.decompose(); o.location = l; o.rotation_mode = 'XYZ'; o.rotation_euler = q.to_euler('XYZ')
