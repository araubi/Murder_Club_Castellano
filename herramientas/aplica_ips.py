#!/usr/bin/env python3
"""Aplica MurderClub_ES.ips a tu propia ROM japonesa de Murder Club y comprueba las sumas.

Uso:  python3 aplica_ips.py murder_club_jp.rom MurderClub_ES.ips MurderClub_ES.rom

araubi con Claude, 2026. MIT.
"""
import hashlib
import sys

SHA1_JP = "c1923ab5c5dcaf67af3e23fd1ac42e2d4c61aca7"
SHA1_ES = "ffc772f8eb963c8236bb5e74f75f3619b3e39365"


def aplica(orig, ips):
    if ips[:5] != b"PATCH":
        raise ValueError("el fichero no es un IPS")
    r = bytearray(orig)
    k = 5
    while ips[k:k + 3] != b"EOF":
        a = int.from_bytes(ips[k:k + 3], "big")
        n = int.from_bytes(ips[k + 3:k + 5], "big")
        k += 5
        if n == 0:                                   # registro RLE
            n = int.from_bytes(ips[k:k + 2], "big")
            datos = ips[k + 2:k + 3] * n
            k += 3
        else:
            datos = ips[k:k + n]
            k += n
        if len(r) < a + n:
            r += b"\0" * (a + n - len(r))
        r[a:a + n] = datos
    return bytes(r)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    rom = open(sys.argv[1], "rb").read()
    h = hashlib.sha1(rom).hexdigest()
    if h != SHA1_JP:
        sys.exit("ROM desconocida (SHA-1 %s). Se necesita la ROM japonesa de 512 KB con SHA-1 %s." % (h, SHA1_JP))
    nueva = aplica(rom, open(sys.argv[2], "rb").read())
    if hashlib.sha1(nueva).hexdigest() != SHA1_ES:
        sys.exit("El resultado no coincide con la traducción esperada.")
    open(sys.argv[3], "wb").write(nueva)
    print("OK: %s (Murder Club en castellano v1.0)" % sys.argv[3])


if __name__ == "__main__":
    main()
