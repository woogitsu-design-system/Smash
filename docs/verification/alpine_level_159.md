# Alpine Trials 159 · One Jar at a Time (lab 9701)

Kandydat laboratoryjny 9701 (seria q5) został poziomem 159 „One Jar at a Time”, dziewiętnastym na stronie Alpine Trials. Lista produktów w `level_159.json` jest identyczna z `level_9701.json`. Różnią się tylko pola `id`, `title` i `design`. Cel `count(4)` i progi gwiazdek są takie same jak w laboratorium.

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `cad3cbe`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu. [Poziom 158 (lekcja belki)](alpine_level_158.md) · [Poziom 153 (chroniona szklanka)](alpine_level_153.md)

## Układ i decyzja

Z tyłu po lewej stoi brama ustawiona w poprzek strzału. Nogami są dwie kolumny z dwóch żelaznych odważników, p01/p06 (−0,7; −0,42) i p02/p07 (0,1; −0,42). Na nich leży deska `fair_plank` p11 (−0,3; −0,42). Na końcach deski stoją dwa liczące się słoiki `gumball_jar`: p14 (−0,8; −0,42) i p15 (0,2; −0,42). Tuż za deską, na małej skrzynce p03, stoi chroniona szklanka coli p08 (−0,3; −0,84). Z prawej z przodu stoją dwie liczące się tuby chipsów `chips_tube`, p12 (0,76; 0,45) i p13 (0,869; 0,0). Każda stoi na kolumnie z małej skrzynki i kostki lodu, a obie są w jednej linii z działem. Cel to wszystkie cztery liczące się przedmioty i szklanka na stole. Poziom ma 5 zwykłych kul. Progi to 3★ ≤ 3 i 2★ ≤ 4.

Z działa widać deskę z dwoma słoikami, a pod deską, między żelaznymi nogami, szklankę ze znacznikiem ochrony. Decyzja dotyczy tego, jak zdjąć słoiki:

- **Deska.** Na 158 strzał w czoło belki zrzucał oba słoiki. Tu kula w deskę też je zrzuca, ale deska wjeżdża w szklankę, a szklanka spada ze skrzynki. To porażka w pierwszym strzale: 28/28 celowań w Lite, 6/6 w Full i 120/120 losowych tras po tym otwarciu.
- **Słoik po słoiku.** Kula w słoik zdejmuje tylko ten słoik, a szklanka stoi dalej (30/30 celowań w Lite, także 24 celowania w wewnętrzną połowę słoika, 6/6 w Full).

Dwa słoiki osobno i tuby jednym strzałem dają 3★ w trzech strzałach, w dowolnej kolejności. Strzał zmarnowany na nogę, kolumnę tuby albo pudło kosztuje gwiazdkę, a skrót przez deskę kończy poziom porażką.

Poziom 158 nagradzał trafienie w belkę. Tu ten sam odruch przegrywa, więc trzeba zrezygnować z dubletu.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| 9701–9706 (q1) | Brama z 158 (wzdłuż strzału) i szklanka za tylną nogą | Belka zrzuca szklankę 12/12, ale tylnego słoika nie da się zdjąć osobno: kula opada na skrzynię (pierwszy kontakt na y 1,83), słoik zostaje | Odrzucone |
| 9711–9727 (q2) | Skrzynia w poprzek strzału na dwóch nogach, szklanka na stole za bramą | Słoiki osobno: 9/9 za każdym razem. Belka: dublet bez utraty szklanki 1–8 na 28 celowań. Lodowe nogi przewracają bramę bez szkody dla szklanki | Ucieczka |
| 9720–9723 | Szklanka na skrzyni między słoikami | Strzał w słoik zrzuca szklankę w 5 z 9 celowań | Odrzucone |
| 9728–9736 | Szklanka na postumencie za bramą | Belka: dublet i utrata szklanki 43/43. Nogi z małych skrzynek: celowanie w górną skrzynkę daje dublet bez szkody (2/6). Nogi z dwóch odważników (9735): 0 dubletów w 36 celowaniach, ale odległość 0,235 (107) | Prymityw działa |
| 9741–9763 (q3) | Przegląd odległości: słoiki `gumball_jar`, para na kolumnach, różne postumenty | 9753 (szklanka na lodowym słupku, 0,327): kula w wewnętrzną połowę słoika zdejmuje oba słoiki bez szkody (8/18 i 6/18). Solwer wygrał tak 3★ w dwóch strzałach. Przegrody i podstawki na skrzyni (9758–9763) dawały utratę szklanki albo dalej dublety | Ucieczka |
| 9764–9773 | Deska `fair_plank` zamiast skrzyni, słoiki 1,12 m od siebie | Szklanka na słupku: wewnętrzne celowania zrzucają szklankę (1/3). Szklanka na kostce lodu (9772): 24/24 celowań w wewnętrzną połowę to jeden słoik bez szkody | Prymityw działa |
| 9772, 9781–9799 (q4) | Para tub w różnych miejscach | Para z lewej obok bramy: strzał w parę zalicza też słoik (2–5/9). 9787 (para z prawej, 0,322): solwer znalazł potrójne zaliczenie (para i prawy słoik) i 3★ w dwóch strzałach, szersza siatka 6/27. Przesunięcia 9789–9799: 1–4/27 | Para musi stać dalej od słoika |
| 9701 (q5) | Brama przesunięta w lewo (x −0,3), słoiki ±0,5, para (0,76; 0,45) | Odległość 0,321, pomiary niżej | 9701 → poziom 159 |

Identyfikatory 9701–9706 przebudowano w serii q5. Fiksy w archiwum to wersja q5, a przebiegi z `9701` w nazwie dotyczą tej wersji.

## Siatki pojedynczych strzałów (Lite, 9701)

Każde celowanie kończy celowe pudło (1,9; 4,4; 0). Zaliczenia i utrata szklanki z późnych upadków też są więc widoczne.

| Próba | Siatka | Wynik |
| --- | --- | --- |
| Czoło deski | x −0,66…0,06 (7), y 1,50–1,74 (4), z −0,22 (28) | 28 × szklanka stracona (porażka). W tych strzałach 15 × oba słoiki, 12 × jeden, 1 × żaden |
| Lewy słoik | x −0,88…−0,72 (5), y 1,91/1,99/2,07, z −0,42 (15) | 15 × tylko p14, szklanka stoi |
| Prawy słoik | x 0,12…0,28 (5), y 1,91/1,99/2,07 (15) | 15 × tylko p15, szklanka stoi |
| Wewnętrzna połowa słoików | 0,06–0,15 od środka w stronę bramy, 3 wysokości, oba słoiki (24) | 24 × jeden słoik, szklanka stoi |
| Słoik po słoiku | lewy, potem prawy w 6 miejscach | 6 × oba słoiki, szklanka stoi |
| Nogi | x −0,78…−0,54 i −0,06…0,18 (10), y 0,90–1,52 (6), z −0,24 (60) | 43 × nic, 4 × prawy słoik, 13 × szklanka stracona (najwyższe celowania dotykają deski). Ani razu dwa zaliczenia bez porażki |
| Tuby | x 0,64…0,88 (9), y 1,71/1,83/1,95, z 0,45 (27) | 27 × obie tuby i nic więcej |

Pełna scena (Full): sześć celowań w czoło deski (x −0,66…0,06, y 1,58/1,66) dało 6 × porażkę w pierwszym strzale. Sześć celowań w słoiki (środek i krawędzie, y 1,95/2,11) dało 6 × jeden słoik i stojącą szklankę.

## Ucieczki: solwer i losowe trasy

- Standardowy solwer (`slow_solvability.gd`) na 159: Lite, real-scene i wiązka 6 wygrały 3★ w trzech strzałach. Wszystkie zaczęły od tylnej kolumny tub (0,87; 1,09; 0,0), która zalicza obie tuby, a potem zdjęły słoiki osobno. Żadna trasa solwera nie dotknęła deski.
- Losowe trasy (`rnd.gd`: losowa bryła na stole, 5 punktów celowania, bieżąca poza) bez narzuconego otwarcia: 400 tras na 9701. 383 przegrały, głównie przez trafienie w deskę albo szklankę. 5 dało 3★, każda przez dwa słoiki osobno i tuby, w różnej kolejności.
- Losowe trasy po narzuconym zmarnowanym otwarciu: 11 otwarć po 120 tras, razem 1320. Były to lewa noga w środku (−0,7; 1,16; −0,22), nisko (0,98), wysoko (1,4) i przy krawędzi (−0,56; 1,2), prawa noga w środku (0,1; 1,16), nisko, wysoko, przy wewnętrznej (−0,04) i zewnętrznej krawędzi (0,24), dolna skrzynka przedniej kolumny tub (0,76; 1,0; 0,45) i pudło (1,9; 4,4; 0). Żadna trasa nie dała 3★, najlepszy wynik to 2★. Strzał w dolną skrzynkę kolumny zaliczał jedną tubę, pozostałe otwarcia nic.
- Otwarcie w deskę (−0,3; 1,62; −0,22): 120/120 porażek w pierwszym strzale.
- Kula w stół przed działem (0; 0,92; 0,6) odbija się w prawy słoik i go zalicza (1/1 w próbie, 120/120 w losowych trasach). To nie jest zmarnowany strzał, tylko inny sposób na słoik. Po nim 6 na 120 losowych tras dało 3★.

## Trasy w trzech trybach

Celowania w zapisie binary32: lewy słoik (−0,8; 2,03; −0,42) to `-0.800000011920929, 2.0299999713897705, -0.41999998688697815`, prawy słoik (0,2; 2,03; −0,42) to `0.20000000298023224, 2.0299999713897705, -0.41999998688697815`, przednia tuba (0,76; 1,83; 0,45) to `0.7599999904632568, 1.8300000429153442, 0.44999998807907104`. Każdą trasę uruchomiono na ID 159 (i na 9701) w trybach Lite, Full bez HUD i Full z HUD. Dla danej trasy wszystkie przebiegi dały te same pierwsze kontakty, klatki, zestawy zaliczeń i wynik.

| Trasa | Pierwsze kontakty (klatka) | Zaliczenia | Wynik (Lite = Full = Full z HUD) |
| --- | --- | --- | --- |
| A: lewy słoik → prawy słoik → tuby | p14 (37), p15 (107), p12 (186) | p14; p15; p12 i p13 | 3★, 3 strzały |
| B: tuby → prawy słoik → lewy słoik | p12 (34), p15 (119), p14 (201) | p12 i p13; p15; p14 | 3★, 3 strzały |
| T: deska (−0,3; 1,62; −0,22) | p11 (37) | p14, szklanka stracona | porażka po 1 strzale |
| W: prawa noga (0,1; 1,16; −0,22) → A | p02 (36), p14 (145), p15 (214), p12 (292) | –; p14; p15; p12 i p13 | 2★, 4 strzały |

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły na 159 (i na 9701). Maksymalne przesunięcie wyniosło 0,1 mm w poziomie i 0,0 mm w pionie, a przechylenie 0,00°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (158 poziomów z `cad3cbe`) dla 159: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 117 Echo Pass (0,321), 158 Strike the Beam (0,324), 119 Lime Freight Ramp (0,335), 112 Signal Flare (0,339) i 154 Free the Outer Leg (0,339). Dla 141–158 odległości wynoszą od 0,324 (158) do 0,521.
- Kadr Mobile (`r159.png` w archiwum) pokazuje bramę z lewej: dwie żelazne nogi, deskę w paski i dwa słoiki z kulkami gumy. Pod deską, między nogami, widać szklankę na skrzynce, a nad nią znacznik ochrony. Pasek pokazuje „Keep it on the table!” i licznik 0/4. Z prawej stoi kolumna ze skrzynki, kostki lodu i tuby chipsów. Druga tuba stoi za nią w linii z działem.
- Receptura `level(159, "alpine", "One Jar at a Time", count(4), 5, (3, 4), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_159.json` i dopisał 159 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił. `data/worlds.json`: Alpine Trials obejmuje 141–159.
- `tests/gameplay/solutions.json`: nowy wpis 159 to trasa A z dokładnymi wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 159 zwycięstw na 3★ w 757 strzałach, 0 porażek i jeden nieaktualny hash (159). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `e68cc1f92aa73e12` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Wpis 159 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 19 węzłów na stronie. Zapisy z ukończonym 150–157 zostawiają 159 zablokowany. Zapis z ukończonym 158 wybiera grywalny 159. `test_data.gd` sprawdza zakres [141, 159]. Test `test_alpine_trials_continues_after_level_157` sprawdza teraz, że 158 nie kończy strony. Nowy test `test_progression.test_alpine_trials_continues_after_level_158` sprawdza stary zapis ograniczony do 158: wznowienie na 159, zachowane wyniki, monety i ulepszenie oraz to, że 159 kończy stronę.

Wyniki pełnego zestawu (`tools/sandbox.sh agent159 import && tools/ci/run_tests.sh /tmp/ssbox/agent159`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 84/84, 932 asercje |
| Menu | 422 sprawdzenia, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Szklankę widać z działa tylko częściowo, pod deską i między nogami. Główną wskazówką jest znacznik ochrony i pasek „Keep it on the table!”. Czy gracz po poziomie 158 zrezygnuje ze strzału w deskę, pokaże dopiero test na urządzeniu.
- Kara za strzał w deskę to od razu porażka, a nie utrata gwiazdki. Poziom jest przez to ostrzejszy niż 158, ale każdy strzał w słoik był bezpieczny (54 celowania w Lite i 6 w Full).
- Najwyższe celowania w nogi (y ≈ 1,5) dotykają spodu deski i też zrzucają szklankę (13 z 60 celowań w siatce nóg).
- Kula w stół przed działem odbija się w prawy słoik i go zalicza. To nie jest ucieczka, bo zdejmuje tylko jeden słoik.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_159.tar.gz](alpine_level_159/receipts_159.tar.gz) (SHA-256 `7561684452ca954bfb168c28e5946e34cbcb9907100fd24f6d33c2e0e11ca3c6`, 694 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `q1.py`–`q5.py`, `sw1.py`, `sw*run.py`, `scr.py`, `g1.sh`–`g4.sh`, `gr.py`, `gs.py`, `pos.py`, `modes.sh`, `forced.sh`, `rnd.sh`, `probe.sh`, `m.sh`, `solve.sh`, `stab.sh`, `dist.sh`, `bld.sh`, `distance.py` oraz starsze skrypty odziedziczone po 158), skrypty `measure.gd`, `probe.gd`, `rnd.gd` i `trace.gd` (katalog `gd/`), fiksy 9701–9799 oraz surowe wyniki z `runs/` (siatki, losowe trasy, pomiary JSON, logi solwera, stabilności i powtórki, kadry Mobile). Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_159`. Skrypty `.gd` umieść w prywatnej kopii repozytorium pod `tools/agent159/`, a fiksy w `tests/gameplay/levels/`.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent159/measure.gd -- 159 "-0.8,2.03,-0.42;0.2,2.03,-0.42;0.76,1.83,0.45" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent159/rnd.gd -- 159 120 10000 "0.1,1.16,-0.22"
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 159 159
```
