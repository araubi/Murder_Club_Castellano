# -*- coding: utf-8 -*-
# Monta Murder Club en castellano: python -I -X utf8 es/build_es.py orig/mc.rom salida.rom
# - Amplía la ROM ASCII8 de 512 KB a 1 MB.
# - Cambia la fuente 1 (fichero 94h) por la latina de 8x10 (es/fuente_es.py).
# - Cambia cada frase traducida por un aviso FEh 80h+hi lo ... FFh del mismo tamaño y pone el castellano
#   en los bancos 65 en adelante, con una tabla de 3 bytes por frase en el banco 64.
# - Parchea el programa principal: todo en modo estrecho a 8 puntos, 58 columnas y 6 líneas de 10 puntos.
# araubi con Claude, 9-11-2026. Herramienta: MIT.
import os, sys, subprocess, glob, re
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, '..', 'tools'))
from fuente_es import codifica, bytes_glifo, CODIGOS
from mctexto import ficheros, lista, dec, diccionario, ram2rom
SJASM = os.environ.get('SJASMPLUS') or next((x for x in [r'D:\Juegos\RomVault\Claude\herramientas\sjasmplus\sjasmplus-1.24.0.win\sjasmplus.exe'] if os.path.exists(x)), 'sjasmplus')

COLS, LINEAS = 58, 6           # ventana de diálogo en modo estrecho
TABLA, PRIMER = 64, 65         # bancos ASCII8


def lee_trad():
    t = {}
    for fn in sorted(glob.glob(os.path.join(AQUI, 'trad', '*.txt'))):
        for n, l in enumerate(open(fn, encoding='utf-8'), 1):
            l = l.rstrip('\n')
            if not l or l.startswith('#'): continue
            k, s = l.split('|', 1)
            if k in t: raise SystemExit('%s:%d: %s repetido' % (fn, n, k))
            t[k] = s
    return t


# Letras máximas en menús y listas (medidas en el juego: ancho japonés / 8 puntos).
GRUPOS_A0 = [(1, 37, 20), (38, 60, 16), (61, 93, 15), (94, 130, 15), (131, 177, 18), (178, 204, 14), (205, 215, 16)]
LIM_9C = {6: 58, 7: 58, 8: 58, 9: 58, 10: 58, 11: 44, 12: 44, 13: 44, 14: 44, 15: 44, 16: 44, 17: 44, 18: 58,
          29: 58, 30: 58, 31: 58, 32: 58, 33: 58}


NO_TEXTO = {'A0:0182', 'A0:0216', 'A0:0217', 'A0:0218', '9C:0001', '9C:0002', '9C:0003', '9C:0004',
            '9C:0005', '9C:0035', '9C:0036'}


def limite(k):
    n = int(k[3:])
    if k.startswith('A0'):
        for a, b, m in GRUPOS_A0:
            if a <= n <= b: return m
    if k.startswith('9C'): return LIM_9C.get(n)
    return None


def envuelve(s, cols=COLS):
    """Corta en palabras; '|' fuerza salto. Rellena con espacios hasta el final de cada línea."""
    lineas = []
    for parr in s.split('|'):
        cur = ''
        for w in parr.split(' '):
            if not cur: cur = w
            elif len(cur) + 1 + len(w) <= cols: cur += ' ' + w
            else: lineas.append(cur); cur = w
            while len(cur) > cols: lineas.append(cur[:cols]); cur = cur[cols:]
        lineas.append(cur)
    return lineas


def main(orig, sal):
    r = bytearray(open(orig, 'rb').read())
    assert len(r) == 0x80000
    r += b'\xff' * 0x80000
    F = ficheros(r)
    trad = lee_trad()
    avisos = []

    # 1) fuente latina en el fichero 94h (glifo g en 20*g)
    d, o, l = F[0x94]
    for c, g in CODIGOS.items():
        if c == '|': continue
        r[o + 20 * g:o + 20 * g + 20] = bytes_glifo(c)

    # 2) frases. La traducción va por la clave de la primera aparición; las cadenas japonesas idénticas
    #    de otros sitios reciben la misma frase.
    D = diccionario(bytes(r), 6)
    PARTE = {'A0:0001': 0xFE}      # la cadena 1 de A0h empieza con datos; el texto va desde aquí
    orig_txt = {}                  # texto japonés -> clave traducida
    claves = {}
    for f in (0x96, 0x97, 0x98, 0x99, 0xA0, 0x9C):
        d, o, l = F[f]
        for num, (i, s) in enumerate(lista(bytes(r[o:o + l])), 1):
            k = '%02X:%04d' % (f, num)
            if k in PARTE: i, s = PARTE[k], s[PARTE[k] - i:]
            claves[k] = (f, o + i, s, dec(s, D))
    for k, (f, a, s, t) in claves.items():
        if k in trad: orig_txt.setdefault(t, k)
    frases = []; num_de = {}
    def numero(kt):
        if kt not in num_de:
            es = trad[kt]
            dialogo = kt[:2] in ('96', '97', '98', '99') or (kt[:2] == '9C' and int(kt[3:]) >= 19)
            if dialogo:
                ls = envuelve(es)
                if len(ls) > LINEAS: avisos.append('%s: %d líneas (máx. %d): %s' % (kt, len(ls), LINEAS, es[:60]))
            else:
                lim = limite(kt)
                if lim and len(es) > lim: avisos.append('%s: %d letras (máx. %d): %s' % (kt, len(es), lim, es))
            num_de[kt] = len(frases); frases.append(codifica(es) + b'\xff')
        return num_de[kt]
    usar = []; DUP = []
    for k, (f, a, s, t) in sorted(claves.items()):
        kt = orig_txt.get(t)
        if kt is None or len(t) <= 1: continue
        if len(s) < 2:
            avisos.append('%s: la cadena japonesa tiene %d bytes; no cabe el aviso' % (k, len(s))); continue
        if k in NO_TEXTO: continue
        usar.append((len(s) > 2, k, a, s, kt))
        if k != kt: DUP.append((k, kt, t))
    for largo, k, a, s, kt in sorted(usar):          # primero los avisos cortos: frases 0-63
        n = numero(kt)
        if largo:
            assert n < 0x2000
            r[a:a + len(s)] = bytes([0xFE, 0x80 | n >> 7, n & 0x7F]) + b'\x4d' * (len(s) - 3)
        else:
            assert n < 64, 'demasiadas cadenas de 2 bytes'
            r[a:a + 2] = bytes([0xFE, 0xC0 + n])
    tdir = os.path.join(AQUI, '..', 'trabajo')
    if os.path.isdir(tdir):
        open(os.path.join(tdir, 'duplicados.txt'), 'w', encoding='utf-8').write(''.join('%s <- %s %s\n' % x for x in DUP))
    for k in trad:
        if k not in claves: avisos.append('%s: no existe' % k)

    # 3) tabla y bancos de frases
    banco, pos = PRIMER, 0
    for n, b in enumerate(frases):
        if pos + len(b) > 0x2000: banco += 1; pos = 0
        a = banco * 0x2000 + pos
        r[a:a + len(b)] = b
        t = TABLA * 0x2000 + 3 * n
        r[t:t + 3] = bytes([banco, (0x6000 + pos) & 0xFF, (0x6000 + pos) >> 8])
        pos += len(b)
    assert banco < 128

    # 4) rutinas propias (sjasmplus)
    asm = os.path.join(AQUI, 'rom', 'mc_es.asm')
    subprocess.run([SJASM, '--nologo', 'mc_es.asm'], cwd=os.path.dirname(asm), check=True)
    ini = open(os.path.join(os.path.dirname(asm), 'mc_es_init.bin'), 'rb').read()
    assert 0xBDC + len(ini) <= 0xE00
    r[0xBDC:0xBDC + len(ini)] = ini
    r[0x2D:0x30] = bytes([0xC3, 0xDC, 0x4B])          # jp INICIO en vez de jp E003h

    # 5) parches del programa principal (dirección RAM -> ROM)
    def pp(a, viejo, nuevo):
        x = ram2rom(a)
        assert r[x:x + len(viejo)] == viejo, (hex(a), r[x:x + len(viejo)].hex())
        r[x:x + len(nuevo)] = nuevo
    pp(0x0925, b'\x07', b'\x37')                       # rlca -> scf: siempre modo estrecho
    pp(0x0983, b'\x13', b'\x00')                       # avance de 10 a 8 puntos
    pp(0x096E, b'\xa1', b'\x00')                       # estrecho para todos los códigos de la fuente 1
    # interlineado 11 -> 10 puntos en todas las ventanas (ld hl,0B00h / ld (D28Dh),hl): programa y módulos
    sitios = [m.start() for m in re.finditer(re.escape(b'\x21\x00\x0b\x22\x8d\xd2'), bytes(r[:0x80000]))]
    for x in sitios: r[x + 2] = 0x0A
    print('interlineado cambiado en %d sitios: %s' % (len(sitios), ' '.join('%05X' % x for x in sitios)))
    pp(0x08E3, b'\x3e\x01\x32', b'\xc3\x80\xea')       # FEh -> LEE_ES (EA80h)
    # rótulos del programa en la fuente 1 (RAM 0273h): COMMAND / SELECT / Hit Return KeY!, cada uno en su hueco
    for a, viejo, nuevo in ((0x0273, 'COMMAND', 'OPCIÓN'), (0x027B, 'SELECT', 'ELIGE'), (0x0282, 'Hit Return KeY!', '¡Pulsa Return!')):
        vb = bytes([0x12, 0x1E, 0x1C, 0x1C, 0x10, 0x1D, 0x13]) if viejo == 'COMMAND' else None
        x = ram2rom(a); fin = r.index(0xFF, x)
        assert fin - x == len(viejo), (viejo, fin - x)
        nb = codifica(nuevo) + b'\xff'
        assert len(nb) <= len(viejo) + 1
        r[x:x + len(nb)] = nb

    open(sal, 'wb').write(r)
    print('%d frases, último banco %d (%d bytes en él)' % (len(frases), banco, pos))
    for a in avisos: print('AVISO', a)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
