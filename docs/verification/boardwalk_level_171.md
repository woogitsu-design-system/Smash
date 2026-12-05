# Boardwalk Alleys 171 · Test of Strength (fiks 18981)

Poziom 171 jest zwykłym poziomem. Kamień milowy z pięcioma grupami (5–6 strzałów solwera) po nieudanej próbie 170 nadal czeka na slot 172–179. Plan świata nie miał wiersza dla 171, więc poziom dodaje odmianę po 168–170 (trzy poziomy z obrotnicą i zwykłymi kulami): nie ma obrotnicy, a kule 1 i 4 są ciężkie. Lista produktów i platforma są identyczne z fiksem 18981; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) w laboratorium na drzewie z 170 poziomami (`afc8ec7`). Odległość liczono względem `afc8ec7` (poziomy 1–170). Żaden pomiar nie pochodzi z telefonu.

## Układ

Cel `count(6)`, 5 kul, 3★ ≤ 3, 2★ ≤ 4, `ball_sequence` {1: heavy, 4: heavy}. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

| Grupa | Przedmioty (liczące się) | Pozycja |
| --- | --- | --- |
| C, wózek (rdzeń 165) | `iron_weight` p01, za nim `soda_cup` p02 | (−0,55; −0,30) i (−0,55; −0,63) |
| L, alejka | `popcorn_bucket` p03, `orange_bottle` p04 | x 0,78; z 0,40 / 0,00 |
| T, słup | `plush_box` p11 (y 3,19), `cotton_candy_tub` p12 (y 3,68) | (0; −0,82), szczyt y ≈ 3,94 |

Nieliczące się: sześć `iron_weight` obróconych o 90° jeden na drugim pod T.

Tylko ciężka kula rusza odważnik. Słup i alejka spadają od każdej kuli. Jedyna trasa na 3★ to ciężka kula w C, potem T i L w dowolnej kolejności (3 strzały). Każde inne pierwsze celowanie zostawia odważnik na ciężką kulę 4, więc daje najwyżej 2★.

## Siatki celowań (`runs/c171.txt`, poziom 171)

| Siatka | Wynik |
| --- | --- |
| Ciężka kula w odważnik (35 celowań, x ±0,15, y ±0,10) | 28 odważnik z kubkiem; 7 nic (najniższy rząd y 0,88 trafia w stół) |
| Ciężka kula w kubek | 9/9 odważnik z kubkiem |
| Ciężka kula, gęsta siatka w płaszczyźnie wózka (325) | 64 odważnik z kubkiem, 66 sam kubek (celowania nad odważnikiem), 195 nic |
| Zwykła kula w wózek po ciężkim otwarciu w L (169 gęstych) | 0 odważnika; 55 sam kubek, 114 nic |
| Zwykła kula w wózek po ciężkim otwarciu w T (91 gęstych) | 0 odważnika; 29 sam kubek, 62 nic |
| Ciężka kula w L (30) | 30/30 cała alejka, 0 odważnika |
| Ciężka kula w T (30) | 25 oba, 5 jeden; 0 odważnika |
| Ciężka kula, gęsta siatka w płaszczyźnie słupa (91) | 25 T, 3 jeden przedmiot T, 6 kubek, 1 kubek i T, 0 odważnika |
| Zwykła kula w L przy 0 i po C | 9/9 i 9/9 |
| Zwykła kula w T po C (12) | 9 oba, 3 tylko wata (wysokie celowania) |

## Złe otwarcia i solwer

- Wymuszone złe otwarcia (`runs/forced18981.txt`, `runs/f18981_*.jsonl`): 10 ciężkich otwarć (przód, tył i przerwa alejki, dół, góra i środek słupa, stół, pudło, nad wózkiem, obok wózka) × 80 losowych kontynuacji × celowanie w liczące się / we wszystkie = 1600 tras, 0 × 3★. 2★ osiągalne po każdym otwarciu (8–55 z 80 przy celowaniu w liczące się). Otwarcie obok wózka (−0,20; 1,00; −0,30) zabiera sam kubek, odważnik zostaje.
- Losowe trasy bez wymuszenia (`runs/r18981_co*.jsonl`): 35/200 × 3★ przy celowaniu w liczące się, wszystkie od wózka (17 w odważnik, 18 w kubek); 2/200 przy celowaniu we wszystkie, oba od wózka.
- Solwer standardowy na 171 (`runs/solve171/`): Lite wiązka 1 PASS 3★ w 3 (−0,55; 0,98; −0,30) → (0,00; 3,19; −0,82) → (0,78; 1,30; 0,00); wiązka 3 PASS w 3 (−0,68; 0,98; −0,30) → (0,00; 3,33; −0,82) → (0,78; 1,04; 0,40); wiązka 6 PASS w 3 (−0,55; 1,08; −0,63) → (0,14; 3,19; −0,82) → (0,69; 1,11; 0,00); real-scene (wiązka 6) PASS w 3. Na fiksie 18981 także wiązka 2 PASS w 3. Każde rozwiązanie zaczyna od ciężkiej kuli w wózek. Fiks 18982 (ten sam układ z limitem 3★ ≤ 2): FAIL z wiązką 6 i 16, najlepiej 4/6, więc minimum to 3 strzały.

## Tryby, stabilność, kadr, odległość

- Trasy w Lite, Full i Full z HUD (`runs/m171*_*.json`): A (ciężka w odważnik, T, L) 3★ w 3; W (ciężka w L, T, zwykła w kubek, ciężka w odważnik) 2★ w 4; X (ciężka w T, L, zwykła w odważnik zabiera tylko kubek, ciężka w odważnik) 2★ w 4. Pierwsze kontakty, zaliczenia na strzał i gwiazdki są takie same we wszystkich trybach; Full i Full z HUD są identyczne co do klatki. Przesunięcia: pudełko z pluszakiem spada do morza i w Full jest zaliczone 4 klatki wcześniej (A 202 → 198, W 181 → 177, X 121 → 117). Na trasie X gra jest gotowa do drugiego strzału 37 klatek później w Full (przedmioty słupa osiadają w wodzie), więc wszystkie późniejsze zdarzenia przesuwają się o 37 klatek (alejka 206/207 → 243/244, kubek 291 → 328, odważnik 355 → 392).
- Stabilność ścisła (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`): PASS w obu oknach, 12 obiektów, 2,20 mm, 0,05°.
- Kadr Mobile (`runs/r171.jpg`): widać odważnik (z gwiazdką) i kubek nad nim, kubeł popcornu i górę butelki za nim, słup z pudełkiem z pluszakiem i watą. Na fiksie 18951 (karton soku przed butelką) butelki nie było widać (`runs/r18951.jpg`), stąd niski kubeł popcornu z przodu alejki.
- Odległość (`runs/dist171.json`): 129 0,340, 134 0,349, 82 0,353, 170 0,355, 138 0,355; brak dosłownych i lustrzanych kopii. W świecie: 161 0,509, 162 0,454, 163 0,393, 164 0,446, 165 0,401, 166 0,420, 167 0,369, 168 0,422, 169 0,405, 170 0,355. Odległość daje słup z odważników, bez lodu.
- Powtórka wszystkich tras z `tests/gameplay/solutions.json`: 171 poziomów, 791 strzałów, 0 błędów; hash fizyki `a143328fb2b1068f` bez zmian; hash poziomu 171 `edbf6ea8ebdb110b`.

## Odrzucone warianty

- „Najpierw brama, potem ciężka kula” (18001–19867): słoik przed liczącym się odważnikiem, za nim kubek, ciężkie kule 2 i 5, 3★ ≤ 4. Ze słoikiem dżemu ciężka kula w górną krawędź słoika albo obok niego taranowała odważnik (2–9 z 221 gęstych celowań); słoik pomarańczowy i odważnik obrócony o 90° to zatrzymały (0 z 221), a z wysokim słupem odległość doszła do 0,32. Siatki były czyste (19867), ale solwer Lite nie znalazł 3★ z wiązką 3, 6, 16, 24, 32, 48 ani 96 (najlepiej 7/8): otwarcie słoikiem daje jedno zaliczenie, a ciężka kula w każdą inną grupę zbiera tyle samo co w odważnik, więc ta linia odpada z wiązki.
- Odważnik z dwoma przedmiotami za nim (18901–18903): odważnik zatrzymywał się na stole.
- Przedmioty na odważniku (18911–18936, także grippy pianki): ciężka kula wypychała odważnik, a przedmioty zostawały na stole w 11–24 z 35 celowań.
- Alejka bliżej środka i słup przy z −0,65 (18934): solwer Lite z wiązką 3 i 6 nie wygrywał (najlepiej 5/6), bo przy remisie zaliczeń wyżej stawia stany z przedmiotami daleko od środka. Alejka przy x 0,78 i słup przy z −0,82 (18941) dały PASS od wiązki 1.
- Słup z workiem u podstawy (18825, 19401–19406): kołysał się o 10–13 mm i nie przechodził ścisłego okna; słup z samych odważników 2 mm.
- Karton soku przed butelką w alejce (18951): butelka niewidoczna z działa.

## Odtworzenie

Archiwum [receipts_171.tar.gz](boardwalk_level_171/receipts_171.tar.gz) (SHA-256 `dda313641f5d0b729fc50b5d8f18fb891e6e4c9c1c4dbd2a3f78e8d286c1978a`, 329 plików w `SHA256SUMS`, 634 KB) zawiera `NOTES.md`, skrypty laboratorium (`lab/hb4.py` buduje fiksy wózka, `lab/hb.py` i `lab/hb2.py` szkice bramy, receptury `c*.py` i przeglądy odległości `s*.py`, siatki `bc.py` i `bh.py`, wymuszone trasy `runforced171.sh`, solwer `solveb.sh`), skrypty Godota z `tools/agent171/`, fiksy 18010, 18825, 18934, 18941, 18951, 18972, 18981, 18982 i 19867 oraz surowe wyniki w `runs/`.

```sh
lab/bld.sh lab/c14.py   # layout_tool.py build: fiksy 18981 i 18982
SOLVE_BEAM=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 171 171 /tmp/solve171
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 171 171
```
