# Boardwalk Alleys 163 · Heavy at the Gate (lab 9497)

Kandydat laboratoryjny 9497 został poziomem 163 „Heavy at the Gate”, trzecim na stronie „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Lista produktów w `level_163.json` jest identyczna z `level_9497.json`. Różnią się tylko pola `id`, `title` i `design`. Projekt świata jest w [boardwalk_alleys.md](../research/boardwalk_alleys.md), a poprzedni poziom w [boardwalk_level_162.md](boardwalk_level_162.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `281836b` (162 poziomy). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

To pierwszy poziom świata, który wymaga trzech strzałów na 3★ (161 i 162 wymagały dwóch). Pojawiają się też nowe rodziny przedmiotów: worki z piaskiem, słoik dżemu i puszki.

- **Z lewej** leży wzdłuż osi z długa skrzynia p02 (−0,70; −0,18), która nie liczy się do celu. Stoją na niej dwie liczące się butelki, p09 (−0,70; 0,17) i p11 (−0,70; −0,53), a między nimi liczy się wata cukrowa p10 (−0,70; −0,18). Przed skrzynią stoi bramka z dwóch worków z piaskiem (−0,70; 0,52), które nie liczą się do celu. Dolny worek p01 leży płasko, a górny p08 stoi na krawędzi (`sandbag:sz`). Górna krawędź bramki jest na wysokości y 1,36.
- **Z prawej** stoi liczący się niebieski słoik dżemu p03 (0,25; 0,85). Za nim stoją w linii cztery liczące się puszki p04–p07 na x 0,25 (z 0,45; 0,05; −0,35; −0,75).

Cel to `count(8)`, poziom ma 5 zwykłych kul, a progi to 3★ ≤ 3 i 2★ ≤ 4.

Siatki celowań zmierzono na 9497 (te same produkty co 163):

- **Bramka i skrzynia.** Celowania w płaszczyźnie worków (z 0,52, x od −0,76 do −0,64) do y 1,45 nic nie zaliczyły (25/25). Od y 1,5 kula przelatuje nad workami i zabiera wszystkie trzy przedmioty ze skrzyni (19/20, raz dwa). Sprawdzono też pięć standardowych punktów celowania solwera na każdym przedmiocie skrzyni (środek, lewo, prawo, dół, góra). Całą skrzynię wyczyściły tylko trzy z nich: góra obu butelek i prawy punkt przedniej butelki. Górny punkt waty zaliczył obie butelki. Pozostałe jedenaście trafiło w górny worek: dziesięć nic nie zaliczyło, a środek przedniej butelki zaliczył jeden przedmiot. Pułapką jest więc celowanie w środek butelki widocznej nad workami.
- **Słoik.** Kula w słoik (x 0,19–0,31, y 0,95–1,2) zabiera tylko słoik: 30/30. Na y 1,25 dwa z pięciu celowań zaliczyły słoik, a trzy nic. Kula wyżej przelatuje nad puszkami wysokimi na 0,32 m i nic nie zalicza (15/15).
- **Puszki po słoiku.** Kula w przednią puszkę (y 0,95–1,2) zabiera wszystkie cztery: 30/30. Jedno z tych celowań (0,31; 0,95) strąciło też tylną butelkę ze skrzyni.

Trasa na 3★ to skrzynia nad workami, słoik i puszki. Skrzynię można zdjąć na początku, w środku albo na końcu. Każde złe otwarcie (worki, środek przedmiotu na skrzyni, strzał nad słoikiem, pudło) zabiera strzał, więc poziom kończy się najwyżej na 2★.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| f1–f3 9401–9422 (poprzednie podejście) | Alejka z różnymi przednimi przedmiotami: słoik, dzbanek, puszki toffi i orzeszków, mała skrzynka, worek, odważnik | Słoik z przodu: dół zalicza tylko słoik, środek y 1,1–1,2 całą alejkę, góra tylko tył. Odważnik: do y 1,3 nic, od y 1,35 cała alejka za nim. Worek: od y 1,2 cała alejka za nim | Punkt wyjścia |
| f4/f5 9431–9446 | Z prawej odważnik przed kartonami i butelką, z lewej słoik, słoik pomarańczowy, kulkowy słoik albo dzbanek przed kubkami, butelkami lub makaronikami | Alejka z odważnikiem czysta: do y 1,25 nic, y 1,3–1,45 całość. Przy słoiku górna krawędź słoika zabierała całą alejkę w 3–6 z 55 celowań. Solwer nie znalazł trasy na 3, bo nie celuje wyżej niż y 1,09 w odważnik | Odrzucone |
| f6 9451–9454 | Worek przed kartonami i butelką, słoik przed trzema puszkami | Worek: do y 1,1 nic, od y 1,2 całość. Słoik przed puszkami: do y 1,25 tylko słoik (35/35), wyżej nic (20/20). Puszki po słoiku 30/30. Solwer 3★ w trzech we wszystkich trybach. Odległość od kampanii 0,184 (129) | Mechanika działa, za blisko kampanii |
| `sw7`–`sw21`, `hc*.py` | Statyczne przeglądy odległości: położenie alejek, alejki promieniste, produkty, belki pod puszkami, skrzynia pod przedmiotami za workiem, worki w stosie | Płaskie dwie alejki: 0,18–0,30. Wyżej podniesione przedmioty na długiej skrzyni i dwa worki: do 0,316, ale tylko z lodową belką pod puszkami | Skrzynia pod tylnymi przedmiotami |
| f7 9461–9463 | Dwa worki, skrzynia z kubkami, puszki na lodowej belce | Skrzynia: do y 1,35 nic, od 1,4 całość. Na belce słoik zabrał raz wszystko, a puszki po słoiku spadały w całości tylko w około 60% | Odrzucone |
| f8–f10 9471–9476 | Dwa płaskie worki (do y 1,24), skrzynia z kubkami i watą, słoik i cztery puszki na stole. 9476: odległość 0,301 | Wszystko czyste, solwer 3★ w trzech, stabilność 0,01 mm. Ale każde celowanie w przedmioty na skrzyni przelatuje nad workami: 84 z 200 losowych tras dało 3★. Złe otwarcia 0/400 | Brak decyzji, odrzucone |
| f11 9481, f12 9491 | Trzy płaskie worki (do y 1,46) | Żaden z 15 punktów solwera nie czyści skrzyni. Uderzenia w górny worek strącają po 1–2 przedmioty | Za wysoko |
| f12 9492–9494 | Odważnik albo mała drewniana skrzynka pod workiem (do y 1,38) | Tylko górny punkt przedniej butelki czyści skrzynię (1/15). Odległość: odważnik 0,268, skrzynka 0,291 | Za blisko kampanii |
| f13 9495 | Skrzynka pod workiem, skrzynia na x −0,70, słoik na x 0,25 (odległość 0,303) | 3/15 punktów czyści skrzynię, złe otwarcia 0/480, losowo 25/200. Solwer Lite wygrał, ale real-scene i wiązka 6 nie znalazły trasy. Drewniane skrzynki pękają po trafieniu (`crumble`), a ocena solwera nagradza pęknięte i rozbite skrzynie, więc wiązka wypełniała się strzałami w bramkę | Odrzucone |
| f14 9497, 9498 | Worek płasko i worek na krawędzi (do y 1,36), skrzynia na x −0,70 albo −0,65 | Odległość 0,308. Solwer 3★ w trzech w trzech trybach na obu | **Kandydat 9497** |

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 163: 3★ w trzech strzałach. Lite: góra przedniej butelki (−0,70; 1,72; 0,17) → słoik (0,25; 1,07; 0,85) → tylna puszka (0,25; 0,96; −0,84). Real-scene: ta sama trasa, z ostatnim strzałem (0,17; 0,96; −0,86). Wiązka 6: słoik → puszka (0,30; 0,96; −0,33) → góra waty (−0,70; 1,64; −0,18). Te same wyniki dał 9497.
- 200 losowych tras bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 28 tras na 3★. Wszystkie zdjęły skrzynię jednym strzałem w górny punkt, słoik osobno i puszki jednym strzałem. W trzech z nich górny punkt waty zaliczył dwie butelki, a watę zaliczono przy późniejszym strzale. 200 tras z celowaniem we wszystkie przedmioty: 4 trasy na 3★. Dla porównania: 161 miał 11/200, 162 19/200.
- Wymuszone złe otwarcia, po 80 losowych kontynuacji każde: środek bramki (−0,7; 1,1; 0,52), góra bramki (y 1,4), środek przedniej butelki (−0,7; 1,53; 0,17; zalicza jedną butelkę), środek waty (−0,7; 1,48; −0,18), środek tylnej butelki (−0,7; 1,53; −0,53), nad słoikiem (0,25; 1,4; 0,85) i (0,25; 1,3; 0,85) oraz pudło. Wynik to 0 tras na 3★ z 640. Po każdym otwarciu 2★ było osiągalne w 9–13 trasach na 80.

## Trasy w trzech trybach

Celowania w zapisie binary32: góra przedniej butelki (−0,7; 1,72; 0,17) to `-0.699999988079071, 1.7200000286102295, 0.17000000178813934`, słoik (0,25; 1,07; 0,85) to `0.25, 1.0700000524520874, 0.8500000238418579`, a puszki (0,25; 1,0; 0,45) to `0.25, 1.0, 0.44999998807907104`.

| Trasa | Pierwsze kontakty (klatka) | Zaliczenia na strzał | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: skrzynia → słoik → puszki | p09 (35), p03 (134), p04 (245) | p09, p10, p11; p03; p04–p07 | 3★, 3 strzały |
| B: słoik → puszki → skrzynia | p03 (31), p04 (142), p09 (217) | p03; p04–p07; p09, p10, p11 | 3★, 3 strzały |
| W: środek przedniej butelki → skrzynia → słoik → puszki | p08 (33), p09 (116), p03 (Lite 226, Full 220), p04 (Lite 337, Full 331) | p11; p09, p10; p03; p04–p07 | 2★, 4 strzały |

We wszystkich trzech trasach kontakty, zaliczenia na strzał i gwiazdki są takie same w Lite, Full i Full z HUD. Full i Full z HUD mają identyczne klatki. Trasa B ma identyczne klatki we wszystkich trzech trybach. Na trasie A Full zalicza puszkę p05 w klatce 310, a Lite w klatce 281. Pozostałe zaliczenia mają te same klatki. Na trasie W Full zalicza p09 i p10 z drugiego strzału w klatkach 188 i 206, a Lite p10 i p09 w klatkach 170 i 212. Dalsze kontakty i zaliczenia są w Full o 6 klatek wcześniej. Tak jak na 161, prawdopodobną przyczyną jest woda scenerii Boardwalk, której Lite nie ma. Nie izolowano tego osobnym pomiarem.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 9497 i na 163. Maksymalne przesunięcie wyniosło 0,01 mm, przechylenie 0,00°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (162 poziomy z `281836b`) dla `level_163.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 129 (0,308), 160 (0,308), 148 (0,313), 107 (0,313) i 141 (0,317). Do 141–162 odległość wynosi od 0,308 (160) do 0,554 (145). Do 161 wynosi 0,455, a do 162 0,428.
- Kadr Mobile (`runs/r163.png` w archiwum): z lewej dwa worki, a nad nimi przednia butelka. Wata i tylna butelka są prawie całe zasłonięte przednią butelką. Skrzyni za workami nie widać, więc butelka wygląda, jakby stała na workach. Z prawej niebieski słoik, a nad nim wierzchy puszek ustawionych w linii. Licznik pokazuje 0/8.
- Receptura `level(163, "boardwalk", "Heavy at the Gate", count(8), 5, (3, 4), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_163.json` i dopisał 163 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `boardwalk_alleys` to teraz [161, 163].
- `tests/gameplay/solutions.json`: nowy wpis 163 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 163 zwycięstwa na 3★ w 767 strzałach, 0 porażek i jeden nieaktualny hash (163). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `8c5fdf4ef4160b1e` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Potem `level_hashes.gd` podał 163 aktualne hashe.
- Testy: `test_data.gd` sprawdza zakres [161, 163]. `test_progression.gd`: wygrana na 162 prowadzi teraz do 163 i nie kończy strony. Nowy test `test_boardwalk_alleys_continues_after_level_162` sprawdza stary zapis ze stroną [161, 162] i ukończonym 162: gra wznawia się na 163, wyniki, monety i ulepszenie zostają, powtórka 162 wraca do 163, a wygrana na 163 kończy obecną stronę. `test_menus.gd` sprawdza zapis z ukończonym 162: mapa zostaje na stronie Boardwalk Alleys, wybiera grywalny 163, 161 i 162 są ukończone, 163 bieżący, a dalsze poziomy zablokowane.

Wyniki pełnego zestawu (`tools/sandbox.sh agent163 import && tools/ci/run_tests.sh /tmp/ssbox/agent163`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 88/88, 1034 asercje |
| Menu | 510 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Skrzynia za workami jest z działa niewidoczna, a wata i tylna butelka są prawie całe zasłonięte. Gracz widzi butelkę „na workach”. Kadr jest czytelny jako „strzel nad worki”, ale nie pokazuje, że za workami stoją trzy przedmioty. Licznik 0/8 to podpowiada.
- Losowe trasy dają 3★ częściej niż na 161 i 162 (28/200 wobec 11 i 19). Losowy gracz celuje w liczące się przedmioty, a trzy z pięciu punktów na każdej butelce lub wacie i tak nie czyszczą skrzyni. Trudność polega na celowaniu w górę butelki, a nie w jej środek, i na kolejności słoik–puszki.
- Odległość 0,308 to najmniej spośród 161–163 (161: 0,311, 162: 0,347). Płaskie układy dwóch alejek nie przekraczały 0,30.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_163.tar.gz](boardwalk_level_163/receipts_163.tar.gz) (SHA-256 `f6685b5877872c21ae546d56f94026da011c056c38a3aaf74f26f00eb708a618`, 410 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `f1.py`–`f14.py`, przeglądy odległości `swl.py`, `sw7.py`–`sw21.py`, `hc.py`–`hc4.py`, `dcomp2.py`, punkty solwera `off.py`, skrypty siatek `grid.sh`, `gr.py`, `gs.py`, `forced.sh`, `modes.sh`, `m.sh`, `solve.sh`, `stab.sh` i `distance.py`), fiksy `fixtures/level_94*.json`, skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent163/`) i surowe wyniki `runs/` (siatki, solwer, stabilność, losowe trasy, trzy tryby, `dist163.json`, `replay_all.log`, `ci.log`, kadr `r163.png`).

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent163/measure.gd -- 163 "-0.7,1.72,0.17;0.25,1.07,0.85;0.25,1.0,0.45" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent163/rnd.gd -- 163 80 30000 "-0.7,1.1,0.52" 1
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 163 163
```
