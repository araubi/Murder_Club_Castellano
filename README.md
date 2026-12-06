# Murder Club (MSX2) en castellano

Traducción no oficial al castellano de **J.B. Harold's Case File #1 – Murder Club** (殺人倶楽部, Riverhill Soft / Microcabin, 1988), la aventura policiaca de MSX2.

El repositorio **no contiene ninguna ROM**, ni la original ni la traducida. Contiene un parche IPS para tu propia copia de la ROM japonesa, una solución completa y una ruta corta.

## Capturas

Versión traducida (v1.0) en openMSX, con un Sony HB-F900.

| | |
|---|---|
| ![Pantalla de título](capturas/01_titulo.png) | ![Introducción: el crimen](capturas/02_introduccion.png) |
| Pantalla de título | Introducción del caso |
| ![Comisaría: órdenes y el rótulo OPCIÓN](capturas/03_comisaria.png) | ![Diálogo en Robbins & Co.](capturas/04_dialogo.png) |
| Comisaría, con Catherine | Diálogo y «¡Pulsa Return!» |
| ![Pantalla final](capturas/05_final.png) | |
| Final del juego | |

## La ROM necesaria

El parche se aplica a esta MegaROM japonesa (ASCII8, 512 KB):

| | |
|---|---|
| tamaño | 524.288 bytes |
| SHA-1 | `c1923ab5c5dcaf67af3e23fd1ac42e2d4c61aca7` |
| SHA-256 | `fdce612bd6ec9215ae216f65ef43640ea01e0890de41e28f3e793cec99613dfd` |
| CRC32 | `fe797d88` |

## Cómo aplicar el parche

1. Descarga `MurderClub_ES.ips` de la [Release v1.0](https://github.com/araubi/Murder_Club_Castellano/releases) o de la carpeta `parche/`.
2. Aplica el parche con una herramienta de IPS (Floating IPS, Lunar IPS) o con el script incluido. El script comprueba las sumas antes y después:

       python3 herramientas/aplica_ips.py murder_club_jp.rom parche/MurderClub_ES.ips MurderClub_ES.rom

El resultado es una MegaROM ASCII8 de 1 MB:

| | |
|---|---|
| tamaño | 1.048.576 bytes |
| SHA-1 | `ffc772f8eb963c8236bb5e74f75f3619b3e39365` |
| SHA-256 | `e64e413662584bd488bab5147e5ee621b92a8852d83482248c4483392286d7b3` |
| CRC32 | `a118e8f6` |

## Cómo jugar

- **Máquina:** MSX2 o superior.
- **openMSX:** `openmsx -machine Sony_HB-F900 -cart MurderClub_ES.rom`. openMSX reconoce el mapper (ASCII8) sin elegirlo a mano.
- **Controles del original:**
  - Las cifras (1-7) eligen las órdenes del menú.
  - Las letras (A, B, C…) eligen en las listas.
  - ESC cierra una lista.
  - RETURN pasa los mensajes que piden «¡Pulsa Return!».
- **Guardar:** en la comisaría, *Descansar (guardar)* guarda en cinta o en la S-RAM de un cartucho. *Cargar partida* recupera la partida.

## Qué está traducido

- Las 1.805 frases del juego: diálogos, interrogatorios, registros y el final.
- El archivo de casos sin resolver y las denuncias de robo.
- Los menús, lugares, personas, preguntas y pruebas.
- La pantalla de descanso: guardar, estado de la investigación y consejos de Jud Gregory.
- Los rótulos del programa: «OPCIÓN», «ELIGE» y «¡Pulsa Return!».
- Los nombres siguen las traducciones de *Manhattan Requiem* y *Kiss of Murder* (Catherine, Jud, Sara Shields, Downhills, Liberty Bank).

Los gráficos con letras (el logotipo «Murder Club», el letrero «ROBINS & Co») no cambian.

Todo el texto sale a 8 puntos de ancho, con 58 letras por línea en el diálogo. Algunos nombres van abreviados en las listas, porque las columnas tienen unos 15 caracteres (por ejemplo «M. Carrington»).

## Guías

- [docs/solucion.pdf](docs/solucion.pdf): solución completa. Explica las órdenes, cómo avanza la investigación y la tabla de los 220 disparadores del juego.
- [docs/ruta_corta.pdf](docs/ruta_corta.pdf): ruta corta de 195 pasos, desde el principio hasta la confesión. Incluye cinco reglas del juego que no están a la vista.
- [docs/notas_tecnicas.md](docs/notas_tecnicas.md): estructura de la ROM, formato del texto y método de la traducción.

## Pruebas

- Un jugador automático jugó la partida completa en openMSX (Sony HB-F900), desde el principio hasta la confesión y la pantalla «End».
- La ruta corta se comprobó en openMSX de la misma forma.
- openMSX reconoce el mapper ASCII8 de la ROM traducida sin elegirlo a mano.

**Sin comprobar:** guardar y cargar en S-RAM o en cinta, y máquinas reales.

## Contenido

- `parche/MurderClub_ES.ips`: el parche, de la ROM japonesa a la traducida.
- `herramientas/aplica_ips.py`: aplica el parche y comprueba las sumas.
- `herramientas/crea_ips.py`: crea el parche a partir de las dos ROM.
- `fuentes/es/build_es.py`: genera la ROM traducida a partir de la original.
- `fuentes/es/trad/*.txt`: la traducción, con el formato `FICHERO:NÚMERO|texto`. El carácter `|` fuerza un salto de línea.
- `fuentes/es/fuente_es.py`, `fuentes/es/fuente_km.py`: la fuente latina de 8×10.
- `fuentes/es/rom/mc_es.asm`: el lector de frases que se añade a la ROM.
- `fuentes/tools/`: el decodificador del texto japonés y las tablas de las fuentes.
- `docs/`: guías y notas técnicas.

## Cómo generar la ROM

Necesitas Python 3 y [sjasmplus](https://github.com/z00m128/sjasmplus). Si sjasmplus no está en el PATH, pon su ruta en la variable de entorno `SJASMPLUS`.

    python3 fuentes/es/build_es.py murder_club_jp.rom MurderClub_ES.rom
    python3 herramientas/crea_ips.py murder_club_jp.rom MurderClub_ES.rom MurderClub_ES.ips

El script avisa si una frase tiene más de 6 líneas o si un nombre es más largo que su columna. El resultado es idéntico byte a byte a la ROM de la tabla anterior.

## Créditos

- **Juego original:** Riverhill Soft (guion de Rika Suzuki), 1986. Conversión a MSX2: Microcabin, 1988.
- **Traducción, fuente, rutinas, guías y herramientas:** araubi, con la ayuda de Claude (Anthropic).
- **Ensamblador:** sjasmplus, de z00m128 y colaboradores.
- **Emulador de pruebas:** openMSX, del equipo de openMSX.

## Licencias y avisos

- **Herramientas** (`herramientas/`, `fuentes/es/build_es.py`, `fuentes/tools/`): [MIT](LICENSE).
- **Traducción, fuente, rutinas, parche y documentación** (este README, `docs/`, `parche/`, `fuentes/es/trad/`, `fuentes/es/fuente_*.py`, `fuentes/es/rom/`): [CC BY-NC-SA 4.0](LICENSE-DOCS).
- **Juego original:** *J.B. Harold's Case File #1 – Murder Club* es obra de Riverhill Soft y Microcabin. Sus derechos pertenecen a sus titulares. Este proyecto no distribuye el juego, ni original ni modificado, y no reclama ningún derecho sobre él. Es un homenaje sin ánimo de lucro, sin relación con los titulares. Se retirará si ellos lo piden.
