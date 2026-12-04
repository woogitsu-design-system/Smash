# Boardwalk Alleys 164 · Mind the Glass (lab 9321)

Kandydat laboratoryjny 9321 został poziomem 164 „Mind the Glass”, czwartym na stronie „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Lista produktów w `level_164.json` jest identyczna z `level_9321.json`. Różnią się tylko pola `id`, `title` i `design`. Projekt świata jest w [boardwalk_alleys.md](../research/boardwalk_alleys.md), a poprzedni poziom w [boardwalk_level_163.md](boardwalk_level_163.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `414eaa6` (163 poziomy, drzewo identyczne z `4c8329e`). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Pierwszy poziom świata z chronionym przedmiotem. Nowością wizualną jest szklana butelka coli leżąca w poprzek przed alejką. Pojawiają się też słoik pomarańczowy i pianki (`marshmallow_block`).

- **Z lewej** leży chroniona butelka coli p01 (−0,55; 0,65), obrócona na bok wzdłuż osi x (`cola_glass:sx`, wysokość 0,29 m, górna krawędź na y 1,09). Za nią stoi w osi działa alejka trzech liczących się przedmiotów na x −0,55: butelka p02 (z 0,31), butelka p03 (z −0,04) i wata cukrowa p04 (z −0,39).
- **Z prawej** stoi liczący się słoik pomarańczowy p05 (0,55; 0,30). Za nim stoją w linii dwie liczące się pianki p06 (z −0,10) i p07 (z −0,50).

Cel to `count(6)`. Butelka coli ma `protected` i nie może spaść ze stołu. Poziom ma 5 zwykłych kul, a progi to 3★ ≤ 3 i 2★ ≤ 4.

Siatki celowań zmierzono na 9321 (te same produkty co 164):

- **Alejka za szkłem.** Celowania w przednią butelkę (z 0,31, x −0,61; −0,55; −0,49) do y 1,25 trafiają w leżącą butelkę coli. Spada ona ze stołu i poziom kończy się porażką (9/9; siedem razy cała alejka spadła razem z nią, raz dwa jej przedmioty, raz żaden). Od y 1,3 do 1,5 kula przelatuje nad szkłem i zabiera całą alejkę (12/12). Środek przedniej butelki to y 1,11, a jej górny punkt solwera to y 1,30. Pułapką jest więc celowanie w środek butelki widocznej za szkłem.
- **Słoik.** Kula w słoik (x 0,46–0,64, y 0,95–1,4, płaszczyzna z 0,30) zabiera słoik w 49/49 celowań. W 43 przypadkach zalicza tylko słoik. W 4 przypadkach niskie celowania w wewnętrzny bok słoika (x 0,46–0,49) odbiły kulę po stole w lewo, do tylnej waty p04. Dwa razy słoik zabrał też tylną piankę p07. Celowania w płaszczyznę z −0,10 przez słoik dały: tylko słoik 18/28, słoik i wata p04 9/28, słoik i pianka p07 1/28. Żadne celowanie w słoik nie strąciło chronionego szkła i żadne nie zabrało całej alejki ani obu pianek. Kula nad słoikiem (y 1,45) zahacza o jego wierzch i nic nie zalicza.
- **Pianki po słoiku.** Kula w przednią piankę (x 0,46–0,64, y 0,95–1,1) zabiera obie: 28/28. Na y 0,9 kula trafia w stół (7/7 bez zaliczeń).

Trasa na 3★ to alejka nad szkłem, słoik i pianki. Alejkę można zdjąć na początku, w środku albo na końcu. Kula w szkło lub w środek alejki kończy poziom porażką. Kula nad słoikiem albo pudło zabiera strzał, więc poziom kończy się najwyżej na 2★.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| f1 9301 | Koncepcja z projektu świata: alejka kubka, waty i kubka, chroniona szklanka na końcu | 18/18 celowań w przód alejki (y 0,95–1,45) zrzuciło szklankę: porażka | Odrzucone |
| f1 9302 | Chroniony słoik dżemu przed alejką wysokich przedmiotów | Celowania do y 1,3 w słoik: porażka. Od y 1,35 cała alejka bez porażki | Mechanika działa |
| f2 9311, 9312 | Skośny rząd jak na 162 i szklanka w osi działa za przednią watą | Wszystkie 40 celowań: porażka, także cięcie, które zabiera rząd (przednia wata leci w tył i na zewnątrz, w szklankę) | Odrzucone |
| f3 9321, 9322 (pierwsze użycie numerów) | Para wat jak na 161, szklanka za szczeliną | 51/54 celowań: porażka, także w zewnętrzny bok jednej waty | Odrzucone |
| f4 9331, 9332 | Szklanka obok końca alejki albo pośrodku z tyłu | Większość celowań w alejkę: porażka | Odrzucone. Chroniony przedmiot może stać tylko przed alejką |
| f5–f8 9341–9373 | Chroniony słoik przed alejką, para na kostkach lodu i trzeci pojedynczy przedmiot (z tyłu pośrodku, z przodu pośrodku, z prawej z przodu). Odległość do 0,364 | Strzał w parę zabierał też dzbanek stojący z tyłu pośrodku. Pojedynczy przedmiot z przodu lub pośrodku po trafieniu wpadał w parę albo alejkę. Stół o promieniu 1,08 m jest za mały na trzy osobne grupy | Odrzucone |
| f9 9381–9383 | Chroniony słoik przed alejką; z prawej liczący się słoik, dzbanek lub słoik kulkowy przed galaretkami albo piankami (odległość 0,325–0,329) | Solwer Lite znalazł 3★ w dwóch strzałach: niskie celowanie w lewy bok dzbanka odbija kulę po stole na ukos przez cały stół i zabiera całą lewą alejkę z boku, bez dotykania chronionego słoika (ślad kuli w `trace`) | Odrzucone (ucieczka) |
| f10 9391, 9392 | Butelka coli leżąca przed alejką (w poprzek albo wzdłuż) zamiast słoika | Okno nad szkłem od y 1,3, do y 1,25 porażka. Odległość 0,32 i 0,307 | Pomysł na dalsze próby |
| f11 9393, 9394 | 9381 z niskim krawężnikiem z worków (`sandbag/90`) między alejkami | Krawężnik zatrzymał ucieczkę, ale odbita kula trafiała w chronione szkło po poprawnym strzale w słoik (12/72 na 9393) albo zabierała przednią butelkę alejki (9394) | Odrzucone (niesprawiedliwa porażka) |
| f12 9395, 9396 | Dzbanek z galaretkami albo słoik kulkowy z piankami przesunięte do tyłu (z 0,1) | Odbita kula zabiera tylko tylny przedmiot lewej alejki. Solwer nie znalazł trasy na 3 strzały, bo jego punkty celowania nie przechodzą nad słoikiem | Odrzucone |
| f13 9301–9303 (drugie użycie numerów) | Wyższa przednia butelka albo dwie waty jedna na drugiej | Solwer wygrywa przy dwóch watach, ale celowania od y 1,5 zabierają górną watę i tył, a dolna wata zostaje za chronionym słoikiem. Poziomu nie da się wtedy ukończyć | Odrzucone |
| f14 9311, 9312 (drugie użycie numerów) | Butelka coli leżąca w poprzek przed alejką butelka–wata–butelka | Okno nad szkłem od y 1,3, a górny punkt solwera przedniej butelki to y 1,30. Solwer 3★ w trzech. Odległość 0,292 | Mechanika i solwer działają |
| `hc5`–`hc11` | Przeglądy odległości: położenie alejek, produkty, słoik i tylne przedmioty | Słoik pomarańczowy przed dwiema piankami na x 0,55 i z 0,30: 0,316 | Kandydat |
| f15 9321–9323 | 9321: słoik pomarańczowy i pianki. 9322: niebieski dżem i galaretki. 9323: czerwony dżem i galaretki | 9322 i 9323: słoik zabrał raz obie galaretki (ucieczka) i były porażki po strzale w słoik. 9321 czysty | **Kandydat 9321** |

Numery 9301–9303, 9311, 9312, 9321 i 9322 zostały użyte dwa razy. Fiksy w archiwum to ostatnie wersje. Wcześniejsze receptury są w `lab/f1.py`, `lab/f2.py` i `lab/f3.py`.

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 164: 3★ w trzech strzałach. Lite i real-scene: góra przedniej butelki (−0,55; 1,30; 0,31), potem słoik (0,55; 0,95; −0,10), potem pianka (0,60; 1,04; −0,41). Wiązka 6: słoik, alejka, pianka, z tymi samymi celowaniami. Te same wyniki dał 9321.
- 200 losowych tras bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 24 trasy na 3★ (163: 28, 162: 19, 161: 11). 165 tras skończyło się bez gwiazdek, prawie zawsze porażką przez strącone szkło. 200 tras z celowaniem we wszystkie przedmioty: 14 tras na 3★.
- Wymuszone złe otwarcia, po 80 losowych kontynuacji każde: nad słoikiem (0,55; 1,6; 0,3), nad wierzchem słoika (0,55; 1,45; 0,3), pudło, za wysoko nad alejką (−0,55; 1,7; 0,31), środek przedniej butelki (−0,55; 1,11; 0,31), górny punkt waty (−0,55; 1,22; −0,39) i środek szkła (−0,55; 0,95; 0,65). Wynik to 0 tras na 3★ z 560. Trzy ostatnie otwarcia kończą poziom porażką od razu. Po strzałach bez zaliczenia 2★ było osiągalne w 8–11 trasach na 80. Kontrolnie celowanie (0,70; 1,0; −0,5) obok słoika okazało się trafieniem w słoik i dało 14/80 tras na 3★.

## Trasy w trzech trybach

Celowania w zapisie binary32: góra przedniej butelki (−0,55; 1,3; 0,31) to `-0.550000011920929, 1.2999999523162842, 0.3100000023841858`, słoik (0,55; 1,07; 0,3) to `0.550000011920929, 1.0700000524520874, 0.30000001192092896`, a pianki (0,55; 1,0; −0,1) to `0.550000011920929, 1.0, -0.10000000149011612`.

| Trasa | Pierwsze kontakty (klatka) | Zaliczenia na strzał | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: alejka → słoik → pianki | p02 (34), p05 (124), p06 (183) | p02–p04; p05; p06, p07 | 3★, 3 strzały |
| B: słoik → pianki → alejka | p05 (33), p06 (88), p02 (143) | p05; p06, p07; p02–p04 | 3★, 3 strzały |
| W: nad słoikiem (0,55; 1,45; 0,3) → trasa A | p05 (34), p02 (Lite 110, Full 117), p05 (Lite 200, Full 207), p06 (Lite 262, Full 270) | nic; p02–p04; p05; p06, p07 | 2★, 4 strzały |
| D: środek przedniej butelki (−0,55; 1,11; 0,31) | p01 (32) | p02–p04, szkło spada | porażka po 1 strzale |

We wszystkich czterech trasach kontakty, zaliczenia na strzał i wyniki są takie same w Lite, Full i Full z HUD. Full i Full z HUD mają identyczne klatki. Trasy A i B mają identyczne klatki we wszystkich trzech trybach. Na trasie W pierwszy strzał zahacza o słoik. W Full następne strzały i ich zaliczenia wypadają o 7–9 klatek później niż w Lite. Na trasie D Full zalicza p03 w klatce 163, a Lite w klatce 164. Prawdopodobną przyczyną jest woda scenerii Boardwalk, której Lite nie ma, tak jak na 161 i 163. Nie izolowano tego osobnym pomiarem.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 9321 i na 164. Maksymalne przesunięcie wyniosło 0,00 mm, przechylenie 0,00°. Leżąca butelka coli się nie toczy. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (163 poziomy z `414eaa6`) dla `level_164.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 162 (0,316), 127 (0,318), 148 (0,320), 163 (0,320) i 149 (0,325). Do 141–163 odległość wynosi od 0,316 (162) do 0,573 (145). Do 161 wynosi 0,472.
- Kadr Mobile (`runs/r164.png` w archiwum): z lewej leży brązowa butelka coli z tarczą ochrony, a za nią stoi pomarańczowa butelka. Tarcza zasłania jej wierzch, czyli miejsce, w które trzeba celować. Druga butelka i wata stoją dokładnie za nią i są zasłonięte. Z prawej żółty słoik, a obok niego wystaje różowa pianka. Licznik pokazuje 0/6 z tarczą, a podpowiedź „Keep it on the table!” jest widoczna do pierwszego strzału.
- Receptura `level(164, "boardwalk", "Mind the Glass", count(6), 5, (3, 4), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_164.json` i dopisał 164 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `boardwalk_alleys` to teraz [161, 164].
- `tests/gameplay/solutions.json`: nowy wpis 164 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 164 zwycięstwa na 3★ w 770 strzałach, 0 porażek i jeden nieaktualny hash (164). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `ed87be79ef1c8fac` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Potem `level_hashes.gd` podał 164 aktualne hashe.
- Testy: `test_data.gd` sprawdza zakres [161, 164]. `test_progression.gd`: wygrana na 163 prowadzi teraz do 164 i nie kończy strony. Nowy test `test_boardwalk_alleys_continues_after_level_163` sprawdza stary zapis ze stroną [161, 163] i ukończonym 163: gra wznawia się na 164, wyniki, monety i ulepszenie zostają, powtórka 163 wraca do 164, a wygrana na 164 kończy obecną stronę. `test_menus.gd` sprawdza zapis z ukończonym 163: mapa zostaje na stronie Boardwalk Alleys, wybiera grywalny 164, 161–163 są ukończone, 164 bieżący, a dalsze poziomy zablokowane.

Wyniki pełnego zestawu (`tools/sandbox.sh agent164 import && tools/ci/run_tests.sh /tmp/ssbox/agent164`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 89/89, 1055 asercji |
| Menu | 521 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Tarcza ochrony rysuje się nad leżącym szkłem i zasłania wierzch przedniej butelki, czyli właściwy punkt celowania. Druga butelka, wata i druga pianka są z działa zasłonięte. Licznik 0/6 podpowiada, ile przedmiotów stoi w liniach.
- Złe otwarcie po lewej kończy poziom porażką od razu, a nie tylko kosztuje gwiazdkę. 165 z 200 losowych tras skończyło się porażką. Projekt świata przewidywał właśnie taką karę za strącenie szkła, ale poziom jest przez to surowy.
- Słoik i pianki nie wymagają decyzji, bo każde trafienie w słoik jest poprawne. Decyzja jest tylko po lewej: celować nad szkło w górę przedniej butelki. Nisko w wewnętrzny bok słoika kula czasem odbija się po stole do tylnej waty (4/49 i 9/28 celowań). To daje dodatkowe zaliczenie, ale nie skraca trasy poniżej trzech strzałów.
- Koncepcja z projektu (szklanka na końcu alejki) nie działa: każdy strzał w alejkę zrzucał szklankę. Szkło stoi więc przed alejką.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_164.tar.gz](boardwalk_level_164/receipts_164.tar.gz) (SHA-256 `2ab3b5698ea905702ba8725d9790725260976f738ea6d00255280ba87b82c55e`, 253 pliki w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `f1.py`–`f15.py`, przeglądy odległości `scr1.py`, `hc5.py`–`hc11.py`, `swl.py`, skrypty budowania i siatek `bld.sh`, `probe.sh`, `rnd.sh`, `st.py`, `dist.sh`, `grid.sh`, `gr.py`, `gs.py`, `gsum2.py`, `pst.py`, `bat1.sh`, `forced.sh`, `unf.sh`, `modes.sh`, `rfr.py`, `m.sh`, `solve.sh`, `stab.sh`, `tr.sh` i `distance.py`), fiksy `fixtures/level_93*.json`, skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent164/`) i surowe wyniki `runs/` (siatki, solwer, stabilność, losowe trasy, cztery trasy w trzech trybach, `dist164.json`, `replay_all.log`, `ci.log`, kadry `r9321.png` i `r164.png`).

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent164/measure.gd -- 164 "-0.55,1.3,0.31;0.55,1.07,0.3;0.55,1.0,-0.1" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent164/rnd.gd -- 164 80 40000 "-0.55,1.11,0.31" 1
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 164 164
```
