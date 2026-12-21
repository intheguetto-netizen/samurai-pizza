# Samurai Pizza: guía del proyecto para Claude

Juego educativo de fracciones para 3.º de primaria, en español, inglés, japonés e italiano (dos a la vez), creado por **Xavi** (maestro) con Claude. Lo juegan sus alumnos en **Chromebooks** y se publica con **GitHub Pages**. Xavi crea el arte con **Nano Banana 3** a partir de prompts que le escribe Claude.

## Cómo trabajar con Xavi

- Responde siempre en **español**.
- Cuando haga falta arte nuevo, dale los prompts en una **tabla al final** de la respuesta: columnas #, Archivo, Para qué, Prompt. Los prompts van en inglés y siguen la guía de `docs/prompts-arte.md`. La última numeración usada es la 66.
- Antes de entregar, prueba el juego con Playwright: escritorio 1100×720 y móvil 390×760, sin errores de consola.
- Cada cambio que se publica en GitHub es un commit con un mensaje claro en español. Normalmente solo cambian `index.html` e imágenes nuevas.

## Estructura

```
index.html          Todo el juego: HTML + CSS + JS en un solo archivo, sin build ni dependencias
img/                Arte en .webp (sprites con transparencia), iconos .png, vídeo intro.mp4
music/              19 pistas .mp3 a 96 kbps, volumen igualado a unos −12 LUFS (CC BY y el pack gratuito de MOMIZizm MUSiC; ver README y Créditos)
tools/arte/         Scripts de Python para recortar sprites sobre fondo magenta
docs/prompts-arte.md  Guía de estilo y lista de prompts de arte
fonts/              ABeeZee, Shantell Sans y Zen Maru Gothic (japonés, recortada) en woff2 (SIL OFL), incrustadas: el juego no pide nada a Google
LICENSE.md          CC BY-NC-SA 4.0 para código, textos y arte; la música y las fuentes, con las suyas
.nojekyll           Para que GitHub Pages sirva los archivos tal cual
```

No hay servidor ni base de datos. El progreso se guarda en `localStorage`, en la clave `samuraiPizza1` (migra desde la antigua `ninjaPizzero2`), y solo existe en el navegador de cada alumno. `save()` guarda además la versión anterior en `samuraiPizza1_bak`, y al cargar, si la principal está dañada, se recupera la copia (`readSave`). El maestro puede descargar una copia JSON de todos los alumnos y cargar copias de otros Chromebooks (`backupFile`, `mergeBackup`: por id, se queda la versión con más progreso; la contraseña no viaja en la copia).

## Arquitectura de `index.html` (busca estos nombres)

**Estado**
- `S`: ajustes globales (`lp` idioma principal y `ls` segundo idioma o `''`, que sustituyen al antiguo `lang`; `sound`, `music`, `voice`, `teacher`, `profiles[]`, `cur`, `a11y{big,cb,calm,kbd}`, `classes[{code,name}]`, `lastCls`).
- `P`: perfil del alumno actual, creado con `PDEF()`. Campos: `done` (cinturones ganados, de 0 a 11), `sel`, `stripe` (rayas 0–2 del cinturón en curso), `coins`, `ings`, `decor`, `katanas`, `katana`, `scrolls`, `medals`, `lessons`, `stats`/`errs` (panel del maestro), `blackDate`.
- `save()` guarda todo.
- Al abrir el juego no hay ningún alumno elegido (`P=null`): cada uno entra con «Cargar partida» y su nombre, para que no se vea ni se juegue la partida de otro.

**Progresión**
- `BELTS` tiene 11 entradas: 8 kyu (de blanco a negro) y 3 Dan, con `dan:1..3`. Cada cinturón define `dens`, `ninja` (tipos de ronda), `focus` (técnica de su lección), `wholes`, `eq`, `line{max,ticks}`, `shapes`, `ops` (solo Dan: `sum`/`sub`) y `spd`.
- Constantes: `NB=11`, `NK=8`.
- Rayas: cada cinturón pide 2 turnos de entrenamiento (`stripePhases`) antes del examen (`shiftPhases`). Qué pruebas hay en cada uno lo decide `PLAN[b]` = [raya 1, raya 2, examen]: la raya 1 estrena la prueba nueva del cinturón, la raya 2 repasa la del anterior y el examen junta ambas. Siempre hay masa (`toss`) al principio y reparto (`deliv`) al final; desde el verde, duelo con el Ronin Rúcula (`boss`). El naranja tiene dos pruebas propias (memory y `wholes`) y el 3.er Dan la suya (`measure`). Ganar el negro lanza el gran final (`showFinale`) y el diploma (`showDiploma`).
- `GAMES` indica en qué cinturón se desbloquea cada prueba (una nueva por cinturón). `MIDS` son las pruebas centrales. `MODS` asocia cada clave de fase con su módulo.
- `LESSONS[b]`: lección del Sensei Capi de cada cinturón; da un pergamino. `usesFocus()` decide la etiqueta «Técnica en juego».

**Pruebas**
- Cada módulo de fase (`Toss`, `Chef`, `Ninja`, `Deliv`, `Quiz`, `Memo`, `Oven`, `Share`, `Topping`, `Phone`, `Bento`, `Puzzle`, `Whole`) implementa `start/update/draw/down/move/up/hud/cleanup` y termina llamando a `endPhase({stars,perfect})`.
- Pruebas nuevas (dic. 2026): `Topping` (Ingredientes, verde: poner ingrediente en n/d trozos, con equivalentes y formas), `Phone` (Pedido por teléfono, marrón: escuchar y elegir; si no hay voces muestra el texto), `Bento` (Bento samurái, negro: fracción de un grupo, categoría `set`), `Puzzle` (Rompecabezas, 1.er Dan: completar el entero con trozos, en 24avos) y `Whole` (¿Cómo era la pizza entera?, 2.º Dan: de la parte al todo con pizzas rectangulares, `taglio()`).
- `Wholes` (Pizzas enteras del horno, naranja, 3.NF.3c: 12/4 = 3, 3 = 3/1; en «¿cuántas enteras?» el horno sale cerrado hasta responder) y `Measure` (Mide el panini o la piadina, 3.er Dan, 3.MD.4: categoría `meas`; `qtxt()` escribe medidas mixtas). El panini sale en un sitio al azar (`fOff`) y la regla descolocada (`rOff`, límites `rLim`): hay que arrastrarla hasta alinear su primera raya (se engancha a menos de 0,07 pulgadas) y tocar el final. En 4 de cada 10 rondas la regla está rota y empieza en el 1 (`broken`, `base=4`): la X del diagrama va en la medida real.
- `#undoBtn`/`#serveBtn` (barra `#chefBar`) llaman a `PH.undo`/`PH.serve`; `useBar(serve)` y `dropBar()` la muestran u ocultan.
- Repetir prueba: en carrera, una prueba con menos de 2 estrellas se repite (hasta 2 veces; `RUN.retry`, `RUN.redo`, texto `redoMsg`). Las monedas del intento fallido se pierden; la práctica da la mitad de monedas.
- Masas al vuelo (`Toss`): la bandeja de ingredientes (`Toss.tray`, `buildTray`) es fija: todos los del alumno, en el orden de `ING_ORDER`, y la selección (`Toss.sel`) se conserva entre pedidos hasta que el alumno la cambia (clic o teclas 1–9 y 0). Con más de 7 ingredientes la barra se compacta (`.bar.many`; en móvil, dos filas de 6).
- Corte del chef (`Chef`): se corta deslizando, como al principio. Tras 2 fallos en el mismo pedido (`easy`) se puede cortar con un clic en el borde y se ve una línea de vista previa; tras 3 (`help`) aparecen las marcas guía.
- `Puzzle`: el pedido dice siempre cuántos trozos usar (`need`) y hay señuelos que también caben. Los trozos se colocan aunque no quepan; al pasarse, o al llegar a `need` sin completar la pizza, cuenta como error. Modo `sum` (1.er Dan en adelante): trozos del mismo denominador que solo muestran el número. Por debajo, modo `unit` con dibujos.
- `Quiz` se usa para el duelo (`boss`) y la `kata`; sus tipos de pregunta están en `QUIZ_OLD.types/gen`.
- `ticket({...})`: tarjeta del pedido. Acepta `f` (fracción), `ex` (expresión `{a,b,op}`), `parts` (pedido doble) y textos bilingües.

**Textos y fracciones**
- Todo texto está en `T.es`/`T.en`. Para usarlo: `tr(l,k,v)`, `trJ(k,v)` (ambos idiomas), `setBi(el,k)`, `prim(k)`.
- Fracciones: `fw` (en palabras), `ft` (como texto), `ew`/`et`/`eres` (expresiones), `fracC`/`exprC` (en canvas), `fracEl` (en HTML).

**Dibujo**
- Pizzas: `renderFull`, `renderFrac`, `renderShape`, `shapeGeo` (formas cuadrada, rectangular y triangular), `burst` (pizza cortada), `picCanvas` (tarjetas de respuesta).

**Arte**
- `IMGN` es la lista de precarga. `I(nombre)` devuelve la imagen o `null`, y casi todo dibujo tiene un **plan B dibujado por código** si la imagen falta.
- Helpers: `sprite()`, `cover()`.
- Personaje del alumno: `drawKid`/`HEADP` (cabeza y cinta). Unión cabeza-cuerpo: las cabezas `head*` **traen cuello** y se usan en los retratos (insignia del duelo y la kata, masas, final, barra superior). Para ponerlas sobre el cuerpo hay copias sin cuello `headn*` (borrado por debajo de la barbilla); `drawKid(...,nn)` las usa con `nn=1` y, si faltan, vuelve a `head*`. **No borres el cuello de `head*`**. `drawPizzero` dibuja primero el cuello del cuerpo (color `NECKC`, contorno `NECKO`, ancho `NKL`/`NKR`, sombra bajo la barbilla) y el hueco entre las solapas (`HOLE`), luego el gi y **encima la cabeza**, centrada sobre el hueco del cuello del gi (`hdx`) y bajada hasta que su barbilla (`CHIN`, fracción del alto de cada cabeza) queda `NLEN` por encima. Por eso el pelo largo cae sobre los hombros. Revisado en las 8 caras y las 3 poses. La piel del cuerpo se colorea con la base en grises (`bodyCanvas`), para que coincida con la cara. En el local, el cuerpo se dibuja con `drawPizzero`/`BODY`: es un sprite cuya piel y cinturón se recolorean con las capas `_sk` y `_bl`, la piel según `SKIN[face]` y el cinturón según su color. La posición en cada local está en `KIDP`.
- La katana equipada se dibuja con `drawKatana`. En las pruebas de cortar es el cursor (`drawKat`); en las de tocar, cada toque hace un tajo (`kswing`) y cada acierto (`statOk`) un destello (`katFlash`), todo dibujado en `drawSwings`. El icono de la katana sale en `#beltChip`.
- Clientes (`CUST`): gata, oso, rana, mapache, lechuza, panda y mono; cada uno con `cu_<id>` (cuerpo) y `cf_<id>_n/h/a` (caras). `avatar()` usa las caras `cf_*` si existen. Decoración del local: `drawDecor`.

**Sonido**
- Música real en mp3: `Mus`, `musWant()`. Grupos `MPOOL` (menu, play, action, boss y calm para lecciones y libro; `MACT` dice qué pruebas son de acción): la pista cambia en cada prueba y al terminar (ya no hay bucle), y el punto de partida depende del cinturón. Para añadir música: mp3 en `music/`, su nombre en `MPOOL` y la atribución en `MUSIC_CR` y el README. `PHM` ya no se usa.
- Efectos sintetizados: `SFX`, `Snd.motor`.

**Idiomas**
- `LANGS=['es','en','ja','it']`, `LNAME`, `LOC`. `PL()` es el idioma principal y `L()` la lista que se muestra (uno o dos). `tr` usa el inglés si falta una clave.
- Textos: `T.es`/`T.en` y `Object.assign(T.ja,…)`/`Object.assign(T.it,…)` (bloque «IDIOMAS»). Toda clave nueva necesita los 4 idiomas; en italiano usa ’ dentro de cadenas con comillas simples.
- Listas (`BELTS`, `VENUES`, `INGS`, `DECOR`, `CUST`, `RIVAL`, `SENSEI`, `LESSONS`, `MEDALS`, `KATANAS`): campos `ja`/`it` desde `I18N_DATA` por ruta; si falta alguno, se copia el inglés.
- Fracciones en japonés: `fw` escribe «4分の3». `NUM`/`DEN` tienen `it`.
- Selector: `#langBtn` (banderas `FLAG` en la barra roja) abre `#langOv`; `renderLangPicks()` dibuja las dos filas (principal y segundo). `applyLang()` lo actualiza todo.
- La fuente japonesa está recortada a los caracteres del juego. Si añades texto japonés con kanji nuevos, rehaz el recorte: junta los caracteres CJK de `index.html` + hiragana/katakana y ejecuta `pyftsubset ZenMaruGothic-Medium.ttf --text-file=chars.txt --flavor=woff2 --output-file=fonts/zenmaru-500.woff2` (igual con Bold → `zenmaru-700`; necesita fonttools y brotli; el TTF está en github.com/google/fonts, ofl/zenmarugothic).

**Voz**
- `voicesFor(l)` (prefiere las voces «Google…»), `bestVoice`, `utter`, `speakList` y `BADV`. Ya no hay selector de voz: `#vtest` prueba la voz y `#vInfo` dice cuál se usa.
- Pensado para Chromebook: parte las frases largas y, si una voz falla, prueba con otra.

**Accesibilidad** (`S.a11y`, casillas en la tuerca, `renderA11y`/`applyA11y`)
- `big`: texto más grande (`body.big`, y `txt()` escala ×1,15). `cb`: colores para daltonismo (`OKC`/`BADC` pasan a azul/naranja, `body.cb`) y marcas ✓/✗ en las tarjetas. `calm`: menos partículas, sin destellos, sin vídeo del zorro.
- `kbd`: cursor de teclado `KC` (`kcStep`/`kcDraw` en el bucle): flechas para mover, Espacio mantenido para cortar o arrastrar, Enter para tocar. Las teclas 1–6 eligen tarjeta siempre (`pickByKey`, usa `PH.geo().rects/rows`). `gameKeys(e)` va primero en el keydown.

**Cuentas** (no hay servidor: cada Chromebook guarda las suyas)
- `S.teachers=[{id,name,s,h,classes}]`. Crear una cuenta pide antes una multiplicación de 3×2 cifras (`tpwShow('adult')`), como barrera para alumnos. La antigua contraseña única `S.tpw` se convierte en la primera cuenta al cargar.
- Sesión `SESS` (`{role:'teacher',tid}` o `{role:'admin'}`); se cierra al salir del panel. `needPin(cb)` pide entrar.
- Maestro: ve y gestiona solo a los alumnos de sus clases (`myCodes`, `teachList`): crear, renombrar, editar cinturón/rayas/monedas, reiniciar y borrar (`stuEditor`).
- Administrador: `ADMIN_KEY` (PBKDF2-SHA256, `pbkdf2$iteraciones$sal$hash`) incrustado, igual en todos los dispositivos. Se genera abriendo el juego con `#admin` al final de la dirección (ya está puesto el de Xavi; para cambiar la contraseña, generar otro y sustituirlo). Ve todo (también alumnos sin clase o de clases sin maestro), cambia de clase a los alumnos, restablece o borra cuentas de maestro y tiene la partida de pruebas `S.adminP` (no sale en la lista de alumnos; `S.cur='__admin'` se descarta al cargar).

**Clases**
- El maestro crea clases en su panel (`teachClasses`: código tipo `ABC-123`, `newClsCode`). El alumno escribe el código al crear su samurái (`#pcls`) o en «Mi clase» (`#clsOv`, `showCls`), y se guarda en `P.cls`.
- El alumno descarga su archivo de progreso (`#clsSend`) y lo entrega en Google Classroom. El maestro carga muchos a la vez (`#bkFile` múltiple), filtra por clase (`TF`, `teachList`) y exporta CSV (`csvFile`, con BOM para Excel).
- Archivos v3: `{app,v:3,date,sig,data:{profiles}}`, con firma `sigOf` (`pwHash` + `SIG_SEED`). `mergeBackup` devuelve -2 si la firma no cuadra (archivo editado a mano). Es protección ligera, no seguridad real.

**Otros**
- Barra superior: `#phChip` muestra la prueba en curso (lo pone `hud()`); `#langBtn` abre los idiomas; `#cfgBtn` (tuerca) abre `#cfgOv` (voz, accesibilidad, Panel del sensei, Menú principal y estándares). Los dos pausan el juego. El local ya no tiene secciones de idioma ni de ajustes. El altavoz (`#sndBtn`) también calla las voces; sin sonido, el pedido por teléfono se muestra escrito.
- Celebraciones: `showFinale()` para el negro y `showFinale(b)` para cada Dan (`P.danFin`), con premio exclusivo: katana `jade` (1.er Dan), decoración `armor` (2.º) y `statue` (3.º). `drawFinale` se dibuja también desde la pantalla de resultados.
- Tienda: precios altos a propósito (todo comprable hacia los Dan). Decoración nueva dibujada por código en `DECO2`/`drawDecor2` (`lanterns`, `nobori`, `neko`, `taiko`, `armor`, `statue`); si existe `dec_<id>`, se usa el sprite. Katanas nuevas `ice`, `shadow`, `jade` (icono generado con `drawKatana`). Los premios (`p:null`, `gift:b`) salen con candado.
- Panel del maestro: `showTeach` (ver **Cuentas**). Contraseñas de maestro con `pwHash` (hash con sal, no texto); «He olvidado la contraseña» pide la multiplicación y deja poner otra. Protección ligera, pensada para alumnos de 8–9 años. El «modo maestro» (todos los cinturones abiertos) está dentro del panel.
- Créditos: `CREDITS` y `MUSIC_CR` (las atribuciones CC BY son obligatorias; no las quites).
- Vídeos: `tryIntro` reproduce `img/intro.mp4`; `playVid(src,fin)` reutiliza el mismo reproductor (`#introV`) y `showFinale` lo usa para `img/finale.mp4` (vídeo de Veo, comprimido a ~1,2 MB con ffmpeg crf 30) antes de la fiesta del negro y de cada Dan. `img/fox_duel.mp4` (vídeo de Gemini recortado a 7,5 s) sale antes del duelo con Ronin Rúcula la primera vez en cada cinturón (`beginPhase` → `beginPhase2`, `P.foxV`).

## Convenciones

- Todo lo visible existe en los 4 idiomas, salvo las atribuciones de música, que van tal cual.
- Fuentes: ABeeZee (texto) y Shantell Sans (títulos), con letras bien distinguibles para niños, y Zen Maru Gothic para el japonés. Terminan en `Verdana, serif`.
- Si añades una imagen, súmala a `IMGN` y deja un plan B dibujado por código.
- Nombres de archivo en ASCII y minúsculas.
- El aleatorio usa `rand()` (crypto), no `Math.random`.

## Arte nuevo (pipeline)

1. Xavi genera la imagen con fondo magenta liso `#FF00FF`.
2. Recórtala con `tools/arte/arte_lib.py` (ver `ejemplo_recorte.py`; necesita pillow, numpy y scipy). Si las piezas se tocan, usa `regions()` con columnas fijas.
3. Comprueba el resultado sobre un fondo de color antes de usarlo.
4. Los fondos sin magenta (escenarios) solo se redimensionan a unos 2000 px de ancho, en webp de calidad 80.

## Estado y pendientes

- No se usa `post_tick` (el mojón de piedra parecía una lápida); sí se usa `post_whole`.
- Arte 62–66 integrado: `bowl_*` de los 12 ingredientes, `dec_nobori_b/r`, clientes `panda` y `monkey`.
- Arte 54–60 integrado: `dec_neko`, `dec_taiko`, `dec_armor`, `dec_statue`, `dec_lanterns`, `kat_ice/shadow/jade`, `finale_dan`. Los banderines `nobori` siguen dibujados por código.
- Arte de las pruebas nuevas (prompts 48–53) ya integrado: `bento_tray`, `sauce_bottle`, `sauce_zig`, `bowl_pep/mush/olive/pine` (otros ingredientes no tienen cuenco y no lo muestran), `phone_idle/ring`, `pan_top`, `capi_slice`.
- Resultados: «Repetir» a la izquierda y «Volver al dojo» (rojo) a la derecha.
- Decoración del dojo: su línea de suelo (`VB[3]`) está a la altura de los pies del pizzero, para que el taiko, la armadura y el gato no floten.
- Decoración del local: lo que va en el edificio tiene sitio fijo por local en `VSPOT` (fracciones de la imagen): farolillos rojos colgados del alero (`lan`), neón en el tejado junto al nombre (`neon`: x, y de abajo, alto) y, en la pizzería y el dojo, banderines a cada lado de la puerta (`nob`) y la puerta libre (`door`). Lo del suelo lo reparte `decoLayout` en los huecos visibles (`hubFree`, sin el panel) que dejan la puerta, los banderines y el pizzero (`Z`), lo junta con huecos iguales si no cabe y lo encoge hasta un 72 %. En el dojo el pizzero está junto al horno (`KIDP[3].x=.70`) para dejar la puerta libre. Probado a 1100, 1366, 2576 de ancho y en móvil.
- Reparto: `box_stack` (o `box_closed` si queda una) delante de la pizzería con las cajas pendientes; `box_open` sale delante de la casa al entregar bien (`Deliv.pop`); `deliv_truck` es la imagen de la tarjeta de instrucciones y el plan B si faltan las piezas animadas.
- Las pizzas con forma en tarjetas pequeñas se ven algo pequeñas dentro del plato.
- Vídeo demo (para el distrito y CUE SF): no está en el repo; se graba con un script de Playwright que avanza el reloj del juego paso a paso.
- «Sakuya»: la atribución dice CC BY 3.0 y enlaza la 4.0 porque así la da chosic.com (Xavi lo comprobó); se copia tal cual.
- `img/cover.webp` e `icon*.png` son el icono del juego (favicon, vista previa al compartir y README).
