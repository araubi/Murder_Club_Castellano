; Murder Club (MSX2) en castellano - rutinas añadidas a la ROM.
; araubi con Claude, 9-11-2026. CC BY-NC-SA 4.0. Se ensambla con sjasmplus.
;
; Cada frase japonesa de la ROM se cambia por un aviso del mismo tamaño:
;     FEh  80h+(n>>7)  n&7Fh  [relleno]  FFh      (frase n, n < 8192)
;     FEh  C0h+n  FFh                             (frase n < 64, para cadenas de 2 bytes)
; El lector de texto del juego (0872h) manda el código FEh (palabra del diccionario) a 08E3h, donde
; saltamos a LEE_ES. Si el byte siguiente es >= 80h, copiamos la frase castellana de la ROM a BUF
; cortando por palabras, y el juego la dibuja. Al final de BUF va FEh BFh: volvemos al FFh del aviso.
;
; Todo el texto sale en modo estrecho (8 puntos). Mientras se dibuja una frase castellana se duplican
; las columnas de la ventana (D28Ah = restantes, D28Bh = por línea) y al acabar se dejan como estaban.

TABLA   equ 64          ; banco ASCII8 de la tabla: 3 bytes por frase (banco, dirección 6000h-7FFFh)
ENASLT1 equ 0E56Dh      ; página 1 = cartucho (rutina del propio juego)
RAMSLT1 equ 0E57Bh      ; página 1 = RAM
LECTOR  equ 0872h       ; bucle que lee y dibuja el texto (IX = puntero)
FE_ORIG equ 08E8h       ; resto del tratamiento original de FEh
ANIDA   equ 08FFh       ; operando de 'ld a,n' (1 = estamos dentro de una palabra del diccionario)
COLS    equ 0D28Ah      ; columnas que quedan en la línea (byte bajo) y columnas por línea (alto)
ESP     equ 4Dh         ; código del espacio
SALTO   equ 9Fh         ; código de '|' en las frases castellanas: salto de línea
FIN     equ 0BFh        ; FEh BFh = fin de la frase castellana

        output "mc_es_init.bin"
        org 4BDCh
; Arranque: el cartucho salta aquí en vez de a E003h. Copia el lector a la RAM de la página 3.
INICIO:
        ld hl,RAMSRC
        ld de,RAMDST
        ld bc,RAMLEN
        ldir
        jp 0E003h

RAMSRC:
        disp 0EA80h
RAMDST:
LEE_ES:
        ld a,(ix+0)
        cp 80h
        jr nc,.es
        ld a,1                  ; lo que había en 08E3h: ld a,1 / ld (08FFh),a
        ld (ANIDA),a
        jp FE_ORIG
.es:    cp FIN
        jr z,VUELVE
        cp 0C0h                 ; aviso corto
        jr c,.largo
        sub 0C0h
        ld l,a
        ld h,0
        jr .busca
.largo: and 7Fh
        ld h,a
        ld l,(ix+1)
        sla l
        srl h
        rr l                    ; HL = número de frase
.busca: ld a,(ix+0)             ; saltar el relleno hasta el FFh del aviso
        inc a
        jr z,.fin
        inc ix
        jr .busca
.fin:   ld (VUELTA),ix
        push hl
        ld hl,(COLS)            ; L = restantes, H = por línea
        ld (GUARDA),hl
        sla l
        sla h
        ld (COLS),hl
        ld a,h
        ld (ANCHO),a
        ld a,l
        ld (RESTO),a
        call ENASLT1
        di
        ld a,TABLA
        ld (6800h),a
        pop hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,de               ; HL = n*3
        ld de,6000h
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (6800h),a
        ex de,hl                ; HL = frase en la ROM
        ld de,BUF
        call COPIA
        ld a,0FEh
        ld (de),a
        inc de
        ld a,FIN
        ld (de),a
        call RAMSLT1
        ld ix,BUF
        jp LECTOR

; Fin de la frase castellana: columnas como estaban y vuelta al FFh del aviso.
VUELVE: ld hl,(COLS)
        ld a,l
        inc a
        srl a
        ld l,a
        ld a,(GUARDA+1)
        ld h,a
        ld (COLS),hl
        ld ix,(VUELTA)
        jp LECTOR

; Copia la frase de (HL) a (DE) cortando por palabras. C = columnas que quedan, B = por línea.
COPIA:  ld a,(ANCHO)
        ld b,a
        ld a,(RESTO)
        ld c,a
        ld a,b
        or a
        jr nz,.bucle
.tal:   ld a,(hl)               ; ventana sin cortes (menús): copia tal cual
        inc a
        ret z
        dec a
        ld (de),a
        inc hl
        inc de
        jr .tal
.bucle: ld a,(hl)
        cp 0FFh
        ret z
        cp ESP
        jr nz,.nosp
        inc hl
        ld a,c                  ; espacio al principio de línea: se quita
        cp b
        jr z,.bucle
        ld a,ESP
        call PONE
        jr .bucle
.nosp:  cp SALTO
        jr nz,.palab
        inc hl
        ld a,c
        cp b
        jr z,.bucle
        call RELLENA
        jr .bucle
.palab: push hl                 ; medir la palabra
        xor a
        ld (LCNT),a
.mide:  ld a,(hl)
        cp 0FFh
        jr z,.fmide
        cp ESP
        jr z,.fmide
        cp SALTO
        jr z,.fmide
        inc hl
        ld a,(LCNT)
        inc a
        ld (LCNT),a
        jr .mide
.fmide: pop hl
        ld a,(LCNT)
        cp c                    ; ¿cabe en lo que queda de línea?
        jr c,.cop
        jr z,.cop
        ld a,c                  ; no cabe: si no estamos al principio, rellenar la línea
        cp b
        call nz,RELLENA
.cop:   ld a,(hl)
        inc hl
        call PONE
        ld a,(LCNT)
        dec a
        ld (LCNT),a
        jr nz,.cop
        jr .bucle

PONE:   ld (de),a               ; pone un carácter y cuenta la columna
        inc de
        dec c
        ret nz
        ld c,b
        ret

RELLENA:                        ; espacios hasta el final de la línea
        ld a,ESP
        call PONE
        ld a,c
        cp b
        jr nz,RELLENA
        ret

VUELTA: dw 0
GUARDA: dw 0
ANCHO:  db 0
RESTO:  db 0
LCNT:   db 0
BUF:                            ; hasta 420 bytes
        ent
RAMLEN  equ $-RAMSRC
        assert RAMDST+RAMLEN+420 < 0F000h
        assert $ <= 4E00h
