# -*- coding: utf-8 -*-
# Decodificador del texto de Murder Club (MSX2).
#   00h-F7h  glifo de la fuente 1
#   F8h-FCh  vienen 1-5 kanji de la fuente 2 (un byte cada uno)
#   FDh      abre 「 (al acabar la cadena se cierra con 」)
#   FEh nn   palabra nn+1 del diccionario (RAM 02B1h)
#   FFh      fin de cadena
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tablas import F1, F2

ROM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'orig', 'mc.rom')
MAIN_ROM = 0x7C754      # programa principal: RAM 0100h-38FFh
TABLA_DEST = 0x7F5E6    # = RAM 2F92h (2 bytes por fichero)
TABLA_PARAM = 0x7F726   # = RAM 30D2h (6 bytes por fichero: posicion 3 bytes, 0, longitud 2 bytes)


def ram2rom(a):
    return MAIN_ROM + a - 0x100


def ficheros(r):
    out = {}
    for k in range(0xA0):
        p = r[TABLA_PARAM + 6 * k:TABLA_PARAM + 6 * k + 6]
        d = r[TABLA_DEST + 2 * k] | r[TABLA_DEST + 2 * k + 1] << 8
        out[k + 1] = (d, p[2] << 16 | p[1] << 8 | p[0], p[4] | p[5] << 8)
    return out


def lista(b, i=0, n=None):
    """Cadenas separadas por FFh a partir de i. Devuelve [(desplazamiento, bytes)]."""
    res = []
    while i < len(b) and (n is None or len(res) < n):
        j = b.index(0xFF, i) if 0xFF in b[i:] else len(b)
        res.append((i, b[i:j])); i = j + 1
    return res


def dec(s, dic=None, prof=0):
    out = ''; i = 0; comillas = False
    while i < len(s):
        c = s[i]; i += 1
        if c == 0xFD: out += '「'; comillas = True; continue
        if c == 0xFE:
            n = s[i] if i < len(s) else 0; i += 1
            if dic is not None and n < len(dic) and prof < 3:
                out += '{' + dec(dic[n][1], dic, prof + 1) + '}'
            else:
                out += '{D%02X}' % n
            continue
        if 0xF8 <= c <= 0xFC:
            for k in range(c - 0xF7):
                if i < len(s): out += F2[s[i]]; i += 1
            continue
        out += F1[c] if c < 248 else '[%02X]' % c
    if comillas: out += '」'
    return out


def diccionario(r, n=200):
    base = ram2rom(0x2B1)
    return lista(r[base:base + 0x2000], 0, n)


if __name__ == '__main__':
    r = open(ROM, 'rb').read()
    f = ficheros(r)
    print(f[0x96])
