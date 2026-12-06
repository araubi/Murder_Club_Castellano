# Murder Club (MSX2): notas técnicas

Estructura de la MegaROM japonesa y método de la traducción. Las direcciones son de la ROM de 512 KB indicada en el README.

## 1. La ROM

La ROM es un **juego de disco metido en un cartucho**:

1. El cartucho (INIT en 4010h) busca la RAM, copia 2.683 bytes a **E000h** y salta allí.
2. El código de E000h imita el entorno de Disk BASIC: un BDOS falso, rutinas entre slots y una rutina de interrupción propia.
3. El juego no lee sectores: carga **ficheros** con `CARGA` (E58Dh). Cada fichero tiene un bloque de 6 bytes: posición de 24 bits en la ROM, un cero y la longitud. `LEE_ROM` (E5ABh) pone el banco en **6800h** (ventana 6000h-7FFFh) y copia a la RAM o a la VRAM.
4. Hay **160 ficheros**. Las tablas están en el programa principal: destinos en ROM 7F5E6h (RAM 2F92h), posiciones en ROM 7F726h (RAM 30D2h).

| Ficheros | Destino | Contenido |
|---|---|---|
| 01h-56h | VRAM | Imágenes de lugares y personas, comprimidas |
| 58h-77h | A092h | Caras y datos de cada persona |
| 7Ch-8Dh | BE6Ah | Datos de las escenas |
| 8Eh-93h | VRAM | Presentación y logotipos |
| 94h | VRAM D800h | Fuente 1: 248 glifos de 16×10 |
| 95h | VRAM EB7Ch | Fuente 2: 256 kanji de 16×10 |
| 96h-99h | 69DDh | Bancos de texto de la investigación |
| 9Ch, 9Dh | C770h | Módulos: descanso, guardar y cargar, órdenes de la comisaría |
| A0h | A9FDh | Menús, lugares, personas, preguntas y pruebas |
| (sin número) | 0100h-38FFh | Programa principal (ROM 7C754h) |

Las imágenes usan dos compresores: RLE (23D8h) y otro con árbol de Huffman (248Ah/24B2h).

## 2. El texto

| Código | Significado |
|---|---|
| 00h-F7h | Glifo de la fuente 1: cifras, signos, A-Z, a-v, hiragana, katakana |
| F8h-FCh | Vienen 1-5 kanji de la fuente 2 |
| FDh | Abre 「; al final de la cadena se cierra con 」 |
| FEh nn | Palabra nn+1 del diccionario (6 palabras, RAM 02B1h) |
| FFh | Fin de cadena |

- Los glifos tienen 16×10 puntos (20 bytes). El juego los dibuja en SCREEN 7.
- Un **modo estrecho** dibuja los katakana de las listas a 8 puntos: junta las columnas de dos en dos.
- La ventana de diálogo tiene 29 columnas y no corta por palabras.
- El juego tiene 3.764 cadenas (1.825 distintas).

## 3. Cómo avanza la investigación

- Una tabla de **220 disparadores** (RAM B208h, 15 bytes cada uno) controla el avance. Cada disparador tiene hasta seis frases. Cuando J.B. ha oído todas, el disparador abre algo: un sitio, un tema, una prueba, una detención o un nivel de interrogatorio.
- Los objetos y las personas tienen registros de 8 bytes en RAM 1B3Eh.
- El módulo 9Dh tiene reglas que no están en la tabla:
  1. La lista «Sobre otros» solo incluye a las personas con las que J.B. ya ha hablado.
  2. El fiscal solo da la orden de arresto si el sospechoso ha contestado «Sobre él o ella».
  3. Una prueba solo se puede enseñar después de entregarla al laboratorio.
  4. Las declaraciones van por niveles: la 2.ª y la 3.ª salen juntas con el nivel 1; la 4.ª necesita los cuatro niveles.
  5. Joe confiesa cuando los otros once sospechosos han hecho su última declaración.

## 4. La traducción

- La ROM pasa de 512 KB a **1 MB** (ASCII8). openMSX reconoce el mapper sin elegirlo a mano.
- Cada frase japonesa se cambia por un aviso del mismo tamaño: `FEh 80h+hi lo … FFh`, o `FEh C0h+n` en las cadenas de 2 bytes. Así ninguna dirección del juego se mueve.
- El castellano está en los bancos 65-77. El banco 64 tiene una tabla de 3 bytes por frase (banco y dirección).
- El juego envía el código FEh a 08E3h. Un parche salta desde allí a un **lector propio en EA80h** (`fuentes/es/rom/mc_es.asm`), copiado a la RAM al arrancar. El lector copia la frase y la corta por palabras según la anchura de la ventana.
- Todo el texto sale en modo estrecho, a 8 puntos: 58 letras por línea en el diálogo. El interlineado pasa de 11 a 10 puntos en seis ventanas, para que quepan seis líneas.
- La fuente 1 es una fuente latina de 8×10 con acentos, ñ, ü, ¡, ¿, « » y “ ”. Los códigos de los hiragana (50h-A0h) contienen las letras que faltaban.
- Los rótulos «COMMAND», «SELECT» y «Hit Return KeY!» del programa principal (RAM 0273h) cambian a «OPCIÓN», «ELIGE» y «¡Pulsa Return!».
- Un punto de observación en EA80h-EFFFh durante el arranque, los menús, un interrogatorio y el descanso muestra que solo el lector propio escribe en esa zona.

## 5. Curiosidades

- **Un disco en un cartucho.** Entre 403Dh y 4060h quedan dos mensajes del cargador de disco que el juego no muestra: «waiting disk stop» y «waiting a few».
- **Guardar en cinta o en S-RAM.** El programa busca en un cartucho la firma de 16 bytes «S.RMAMMICROCABIN» (ROM 7F505h).
- **Personas sin papel.** La lista de personas tiene a David Campbell, Marilyn Dennis, Linda Thompson, Mark Bread y Ed Tracy, pero ninguno tiene frases. Las pruebas «Pasaporte», «Desaparecido» y «Hombre A/B» tampoco se usan.
- **Erratas del original.** «Robbins» se escribe de dos formas en katakana, y el letrero dibujado de la empresa dice «ROBINS & Co», con una sola B. La traducción conserva el letrero porque es un gráfico.
- **Jud Gregory**, el mismo de *Manhattan Requiem*, da diez consejos distintos en la pantalla de descanso, según el avance.
