# PsoHra

Otevři `hra.html` v prohlížeči. Tlačítko pod **Hrát** střídá obtížnost Easy, Medium a Hard. Po stisku **Hrát** se ukáže kvóta a začne směna. Hra požádá prohlížeč o celou obrazovku a používá celou plochu dostupné karty. `salon.html` slouží ke správě a zkoušení vybavení. V `index.html` je katalog všech 20 psů a jejich animací. Stránky fungují z místní složky bez serveru a bez připojení k internetu.

## Hraní v salonu

První den máš **2:30 na tři zakázky**. Den, čas i kvótu vidíš vpravo nahoře také při péči. Zakázka se počítá po odevzdání psa na recepci. Splněním kvóty hned začne další den. Každý druhý den přibude zakázka ke kvótě a postupně ubývá čas na směnu. Hra pokračuje bez omezení počtu dnů, dokud některou kvótu nestihneš.

Při mytí a fénování je na Easy potřeba vyčistit čtyři místa, na Medium šest a na Hard osm. S postupem dnů padají šipky rychleji, s kratšími rozestupy a častěji ve dvojicích. Vyšší obtížnosti začínají s náročnějším rytmem.

1. Choď šipkami nebo **WASD**. Kliknutím na podlahu zadáš místo a kadeřnice sama obejde nábytek.
2. U psa stiskni **E** a zvedneš ho. **Mezerníkem** ho položíš, hotové kroky péče si pes zapamatuje. U zvýrazněného stanoviště otevře **E** detail.
3. Při mytí podrž tlačítko myši a veď sprchu přes hnědé skvrny. Mokrého psa vezmi k fénu. Kurzor se změní na ruční fén, který suší modré kapky, zatímco držíš tlačítko a přejíždíš přes srst.
4. U drápků a střihu stiskni směr, když barevná šipka překryje stejně tvarovanou šedou šipku dole. Dvojice padají vždy vlevo a vpravo nebo nahoru a dolů. Každá šipka se počítá zvlášť. Fungují klávesy se šipkami, **WASD** i kliknutí na šedý cíl. Po chybě hra pokračuje a dosavadní zásahy se zachovají. Péče skončí po dosažení skrytého počtu zásahů.
5. Hotovou zakázku uzavři na recepci. Částka se přičte k pokladně a pes odejde vchodem. S postupem směny se zkracuje interval mezi příchody psů.

Péči lze přerušit tlačítkem nebo klávesou **Esc**. Rozpracovaný krok pak začne znovu, předchozí hotové kroky zůstanou započtené. Po obnovení stránky začíná nová směna.

## Grafika salonu

Souřadnice ve hře odpovídají původním pixelům. Scéna má 384 × 256 px. Jedna buňka stanoviště měří 72 × 64 px a jeden pás má klidový a tři aktivní snímky. Nástroje používají buňky 32 × 32 px. Podklad, samostatný nábytek, nástroje a postava jsou ke stažení v sekci **Vybavení salonu**.

Postava má buňky 48 × 56 px, kotvu [24, 51], čtyři směry a po čtyřech snímcích stání, chůze, obou pohybů při nesení a čtyř činností. Pořadí řádků je dolů, vlevo, vpravo, nahoru. Sloupce jsou uspořádané po čtyřech snímcích podle seznamu `motions` v `assets/salon/player-data.js`. Přední vrstva úchopu má stejné souřadnice jako hlavní atlas. Ve směru nahoru se pes kreslí za postavou s hlavou vytočenou na stranu. V ostatních směrech se přední část úchopu vykreslí přes psa.

Soubory `assets/salon/*-data.js` spojují PNG s animacemi, pozicemi psa při péči a kolizními plochami nábytku. Souřadnice plošek a pozice při péči se vztahují ke kotvě daného spritu. Detaily stanovišť v `assets/salon/closeups/` mají mřížku 144 × 96 px. Pes se kreslí s kotvou [72, 66]. Při mytí se přes spodní část psa vykreslí přední okraj vany.

Šipky v `assets/salon/rhythm/arrows.png` mají buňky 11 × 11 px. Sloupce jsou vlevo, nahoru, dolů a vpravo. Řádky jsou šedý cíl, barevná padající šipka a záblesk po zásahu. Pro herní text používáme [Press Start 2P](https://github.com/google/fonts/tree/main/ofl/pressstart2p) dodaný s licencí [SIL Open Font License](assets/fonts/PressStart2P-OFL.txt).

## Sprite sheety

V katalogu můžeš měnit zbarvení, stav srsti, animaci a směr, pozastavit přehrávání nebo přejít na konkrétní snímek. Panel ukazuje souřadnice zvoleného snímku a nabízí stažení PNG. Celý vybraný sheet je v sekci **Formát sprite sheetů**.

Každý z 20 souborů v `assets/dogs/` je průhledný RGBA PNG o rozměrech **1728 × 960 px**. Mřížka má 36 sloupců a 20 řádků, bez mezer mezi buňkami. Jedna buňka má **48 × 48 px**. Kresba využívá celočíselnou pixelovou mřížku a náhled zvětšuje obraz o celé násobky.

Rozložení je pro všechny soubory stejné. Čísla v tabulkách začínají jedničkou, stejně jako v náhledu.

| Stav srsti | Řádky | Klíč v datech |
| --- | ---: | --- |
| Běžná | 1–4 | `normal` |
| Před střihem | 5–8 | `overgrown` |
| Při střihu | 9–12 | `trimming` |
| Po střihu | 13–16 | `trimmed` |
| Mokrá | 17–20 | `wet` |

V každém bloku jsou směry dolů, vlevo, vpravo a nahoru. Hodnoty v datech odpovídají pořadí `south`, `west`, `east`, `north`.

| Animace | První zbarvení | Druhé zbarvení | Třetí zbarvení | Délky snímků v ms |
| --- | ---: | ---: | ---: | --- |
| Stání (`idle`) | 1–4 | 13–16 | 25–28 | 420, 185, 420, 265 |
| Chůze (`walk`) | 5–8 | 17–20 | 29–32 | 125, 125, 125, 125 |
| Reakce (`reaction`) | 9–12 | 21–24 | 33–36 | 70, 100, 110, 230 |

Stání a chůze se opakují, reakce se přehraje jednou. Pro vykreslení z atlasu se souřadnice počítají od nuly. Při indexech `barva`, `animace`, `snímek`, `stav` a `směr` platí:

```text
x = 48 × (12 × barva + 4 × animace + snímek)
y = 48 × (4 × stav + směr)
```

V `assets/sprite-data.js` najdeš pořadí všech položek, názvy odstínů, časy animací a cesty k PNG. Některé boční sprity používají zrcadlení, které obrací i asymetrické znaky na srsti.

## Obnovení PNG

Zdrojové kresby v `tools/dogs/` pracují přímo v nativní mřížce. Pro změnu kresby a nový export použij Python 3.9 nebo novější a Pillow 10 nebo novější.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install 'Pillow>=10'
.venv/bin/python tools/build_sprites.py
.venv/bin/python tools/build_room.py
.venv/bin/python tools/build_stations.py
.venv/bin/python tools/build_groomer.py
.venv/bin/python tools/build_closeup_wash.py
.venv/bin/python tools/build_closeup_dry.py
.venv/bin/python tools/build_closeup_cut.py
.venv/bin/python tools/build_rhythm_arrows.py
```

Export zapisuje PNG a data náhledu. Při exportu ověřuje, že buňky obsahují skutečné pixely, nechávají alespoň jeden průhledný pixel u okraje a používají jen plně průhledné nebo plně krycí pixely.

Pro zvětšené kontrolní tabule přidej například `--pack fluffy --review /tmp/psohra-review`. Tabule zobrazují všech pět stavů, tři palety a jednotlivé snímky stání, chůze a reakce. Výsledky nezávislé vizuální kontroly jsou v [KONTROLA.md](KONTROLA.md).
