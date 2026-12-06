# -*- coding: utf-8 -*-
# Fuente latina de Murder Club en castellano: la de 8x11 de Kiss of Murder / Manhattan Requiem
# (fuente_km.py) recortada a 10 filas. El juego dibuja en "modo estrecho" los códigos < A1h juntando
# columnas de dos en dos, así que cada punto se guarda doble en el glifo de 16 puntos de ancho.
# araubi con Claude, 9-11-2026. CC BY-NC-SA 4.0.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuente_km import G

# Glifos que no estaban en la fuente de Kiss of Murder (11 filas como allí).
G['['] = ['.......', '.......', '.###...', '.#.....', '.#.....', '.#.....', '.#.....', '.#.....', '.#.....', '.###...', '.......']
# ñ con la tilde una fila más arriba y separada de la n (si no, a 8 puntos parece una M)
G['ñ'] = ['.......', '.##..#.', '#..##..', '.......', '#.###..', '##...#.', '#....#.', '#....#.', '#....#.', '.......', '.......']
G[']'] = ['.......', '.......', '.###...', '...#...', '...#...', '...#...', '...#...', '...#...', '...#...', '.###...', '.......']

# Códigos: se conservan los del juego para cifras, mayúsculas, a-v y signos; el hueco de hiragana
# (50h-A0h) se usa para el resto.
CODIGOS = {}
for i, c in enumerate('0123456789'): CODIGOS[c] = i
for i, c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'): CODIGOS[c] = 0x10 + i
for i, c in enumerate('abcdefghijklmnopqrstuv'): CODIGOS[c] = 0x30 + i
CODIGOS.update({',': 0x0A, '.': 0x0B, '·': 0x0C, '?': 0x0E, '!': 0x0F, ':': 0x2A, '&': 0x2F,
                '-': 0x46, '…': 0x47, '(': 0x48, ')': 0x49, '«': 0x4A, '»': 0x4B, ' ': 0x4D})
EXTRA = 'wxyzáéíóúüñÁÉÍÓÚÜÑ¡¿“”’;/"\'—#$%*+=@ªº[]'
for i, c in enumerate(EXTRA): CODIGOS[c] = 0x50 + i
CODIGOS['|'] = 0x9F    # salto de línea (lo trata el lector, no tiene glifo)
assert max(CODIGOS.values()) < 0xA1


def glifo10(ch):
    g = G[ch]
    if '#' in g[0]:                       # mayúscula con tilde: juntar filas 0 y 1
        f01 = ''.join('#' if a == '#' or b == '#' else '.' for a, b in zip(g[0], g[1]))
        rows = [f01] + g[2:]
    else:
        rows = g[1:]
    assert len(rows) == 10
    return rows


def bytes_glifo(ch):
    out = bytearray()
    for r in glifo10(ch):
        w = 0
        for x, c in enumerate(r.ljust(8, '.')[:8]):
            if c == '#': w |= 3 << (14 - 2 * x)
        out += bytes([w >> 8, w & 0xFF])
    return bytes(out)


def faltan():
    return [c for c in CODIGOS if c not in G and c != '|']


def codifica(t):
    out = bytearray()
    for c in t:
        if c not in CODIGOS: raise ValueError('carácter sin glifo: %r en %r' % (c, t))
        out.append(CODIGOS[c])
    return bytes(out)


if __name__ == '__main__':
    print('sin glifo:', faltan())
