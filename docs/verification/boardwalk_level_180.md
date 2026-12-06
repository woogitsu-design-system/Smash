# Boardwalk Alleys 180 · The Last Turn (fiks 43231)

Poziom 180 jest finałem Boardwalk Alleys i ostatnim poziomem kampanii. Łączy obie linie ostatniego odcinka rozdziału: obrotnicę 90° po każdym strzale (176–178) i dwie różne przyznane kule specjalne (179). Kula 1 jest zwykła, kula 2 ciężka, kula 3 wybuchowa, kula 6 znowu ciężka. Cztery grupy, minimum cztery strzały solwera, progi 3★ ≤ 4 i 2★ ≤ 5 przy sześciu kulach. Obrotnica decyduje, kiedy ciężka kula się opłaca: odważnik spada tylko przy 90°, a ciężka kula 2 trafia dokładnie na ten obrót.

Lista produktów i platforma są identyczne z fiksem 43231; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) przez `tools/sandbox.sh`, bez urządzenia. Pomiary laboratoryjne powstały na drzewie ze 179 poziomami (`ccf8bbc`), a pomiary oznaczone „180” na drzewie roboczym z poziomem 180. Odległość liczono względem `9c6e9b5` (179 poziomów).

## Układ

Cel `count(8)`, 6 kul, 3★ ≤ 4, 2★ ≤ 5, `ball_sequence` {2: heavy, 3: burst, 6: heavy}, `turn_step_degrees` 90. Nie ma chronionego przedmiotu. 22 obiekty.

| Grupa | Przedmioty | Pozycja (x; z) |
| --- | --- | --- |
| A, odważnik na stole | liczący się `iron_weight` p01 leżący w poprzek (obrót 90°), od zewnątrz stykająca się z nim `peanut_tin` p02 | (0,52; −0,05), (0,88; −0,05) |
| B, półka z przodu z prawej | `jam_blue` p18 (y 2,13) na słupku z worka, odważnika, worka i odważnika (90°); `tin_can_teal` p12 (y 1,54) na niższym słupku z worka i odważnika (90°) | (0,3; 0,5), (0,66; 0,58) |
| C, skrzynki z tyłu pośrodku | `gummy_tub` p13 (y 1,85), `jam_orange` p16 (y 2,19) na dwóch `ring_toss_crate` | (−0,25; −0,78) |
| D, wysoki słupek z tyłu z lewej | `plush_box` p21 (y 2,91), `jam_red` p22 (y 3,31) na słupku odważnik, worek, odważnik, worek, odważnik, odważnik | (−0,75; −0,42) |

Kierunki strzałów w układzie stołu: strzał k pada przy 90·(k−1)°; przy 0° kula leci w −z, przy 90° w +x, przy 180° w +z, przy 270° w −x.

Mechanika (zmierzona w rundach e1–e25):

- Zwykła kula nigdy nie rusza odważnika 6 kg. Ciężka kula spycha go za krawędź tylko wtedy, gdy odważnik jest blisko krawędzi w kierunku lotu, a puszka orzeszków leży za nim w tej samej linii. Przy 90° (lot w +x) do krawędzi jest ok. 0,56 m i puszka leży w linii: ciężka kula zabiera A w 16/20. Przy 0° ciężka kula w odważnik nie daje nic (19/20 nic).
- Kula wybuchowa (promień 1,15) pcha od punktu kontaktu w stronę partnera i ignoruje ściany. Przy 180° (lot w +z) kula wybuchowa w niebieski słoik zabiera całą półkę (18/20).
- Droga ciężkiej kuli do odważnika przy 90° to pas stołu z ∈ [−0,17; 0,12] dla x < 0,3. Wszystko, co tam leży, blokuje odważnik. Dlatego C i D stoją z tyłu: gruz strzałów przy 0° spada za tylną krawędź.

## Trasy

- **3★ w 4:** zwykła kula w C albo D (0°), ciężka kula 2 w odważnik (90°), kula wybuchowa 3 w niebieski słoik (180°), zwykła kula w drugi słupek z tyłu (270°). Trzy ręczne warianty (C/A/B/D, D/A/B/C, C wyżej/A/B/D) dały 3★ z opóźnieniem 0 i 5 klatek.
- **Złe otwarcie zwykłą kulą 1** (odważnik, puszka orzeszków, niebieski słoik, turkusowa puszka, pudło, stół, kolumna pod słoikiem, kolumna pod puszką): ręcznie 2★ w 5 po każdym (A, B, C, D albo A, B, D, C; opóźnienie 0 i 5 klatek, `runs/hand180_d*.txt`, `runs/hand180b_d*.txt`).
- **Kula wybuchowa 3 wydana gdzie indziej:** w C albo D zabiera tę grupę i zostawia półkę na dwie zwykłe kule: 2★ w 5 (trasa X niżej). W nic albo w odważnik: 1★ w 6 (słoik przy 270°, słupek przy 0°, puszka przy 90°).
- **Ciężka kula 2 wydana gdzie indziej:** odważnik czeka na ciężką kulę 6 (strzał 6 pada znowu przy 90°), więc najwyżej 1★ w 6. Po ciężkiej kuli 2 w półkę, w pudło albo w szczyt D ręczne trasy dały 1★. **Wyjątek: ciężka kula 2 w dolną część D.** Kolumna D przewraca się wtedy wzdłuż lotu i jej górny odważnik (p20) ląduje na drodze do odważnika A; ciężka kula 6 trafia p20 i A zostaje (porażka). Bateria `H6_CDB` (C, ciężka w dolny przedmiot D, kula wybuchowa w B, dwa pudła, ciężka 6 w A): A 0/20. Siatka 40 celowań ciężkiej kuli 2 w D (`runs/hgrid_180.txt`, x ±0,15, y −1,2…+0,45 względem pudełka z pluszakiem): 21 zwycięstw na 1★, 11 z zablokowanym A, 8 bez D (artefakt trasy bez dobicia D). To jedyny znany strzał, po którym poziomu nie da się wygrać; patrz pytania do właściciela.

## Siatki celowań (`runs/bat_43231.txt`, `lab/bat180.sh`)

| Strzał | Wynik |
| --- | --- |
| zwykła 1 w D przy 0° | D 25/25 |
| zwykła 1 w C przy 0° | C 23/25, sam dolny 2/25 |
| zwykła 1 w odważnik przy 0° | nic 20/20 |
| zwykła 1 w niebieski słoik przy 0° | sam słoik 9/20, nic 10/20, słoik i D 1/20 |
| ciężka 2 w odważnik przy 90° (po D, po C, po pudle, po C wyżej) | A 16/20, nic 4/20 (każde otwarcie) |
| ciężka 2 w C przy 90° po D | nic 18/20, sam dolny 2/20 |
| ciężka 2 w niebieski słoik przy 90° | sam słoik 15/20, cała B 5/20 |
| wybuchowa 3 w niebieski słoik przy 180° (po D i A / po C i A) | B 18/20 / 18/20 |
| wybuchowa 3 w turkusową puszkę przy 180° | B 10/20, sama puszka 10/20 |
| wybuchowa 3 w C przy 180° | C 14/20, sam dolny 3/20, słoik B i C 1/20, słoik B i dolny C 2/20 |
| wybuchowa 3 w D przy 180° | D 20/20 |
| zwykła 4 w C przy 270° | C 19/25 |
| zwykła 4 w D przy 270° | D 24/25 |
| zwykła 4 w odważnik przy 270° | sama puszka orzeszków 20/20 |
| zwykła 4 w niebieski słoik przy 270° | sam słoik 20/20 |

## Solwer (`runs/solve_43231.txt`, `runs/solvemin_43231.txt`)

Solwer Lite z wiązką 1 wygrywa w 4 strzałach zamierzoną trasą: (−0,14; 1,85; −0,78) → (0,05; 0,98; −0,88) → (−0,30; 1,89; −0,50) → (0,43; 3,20; −0,77), czyli C, ciężka w puszkę orzeszków za odważnikiem (zabiera A), wybuchowa w kolumnę pod niebieskim słoikiem (zabiera B), D. Najmniejsza wygrywająca wiązka to 1. Wiązki 2, 3 i 6 oraz real-scene (wiązka 6) nie znajdują 3★ w 4 (najlepiej 7/8); przyczyny w logach solwera nie rozbierano. Ten sam układ z limitem 3★ ≤ 3 (fiks 43731) nie wygrywa z wiązką 1, 2, 3, 6 ani 16 (najlepiej 6/8, 7/8, 7/8, 7/8, 7/8). Zapisana trasa w `solutions.json` to trasa wiązki 1.

## Losowe trasy

- Wymuszone złe otwarcia (`lab/runforced180.sh`, po 80 kontynuacji, celowanie w liczące się i we wszystkie): osiem złych otwarć zwykłą kulą 1 (odważnik, puszka orzeszków, niebieski słoik, turkusowa puszka, pudło, stół, dwie kolumny półki), pięć zmarnowanych ciężkich kul 2 po D (C, niebieski słoik, turkusowa puszka, pudło, stół) i cztery zmarnowane kule wybuchowe 3 po D i A (C, odważnik, pudło, stół): 0 × 3★ w 2720 trasach. Po celowaniu w liczące się 2★ zdarzało się po złych otwarciach zwykłą kulą (1–7 na 80).
- Dwa prefiksy nie są stratą: ciężka kula w puszkę orzeszków przy 90° popycha odważnik (10/80 tras 3★) i kula wybuchowa w turkusową puszkę zabiera zwykle całą półkę (45/80).
- Bez wymuszenia (`rnd.gd`, 2 × 100): przy celowaniu w liczące się 2 × 3★ na 200, obie zamierzoną trasą (D albo C, ciężka w A, wybuchowa w słoik, drugi słupek); 10 × 2★, 37 × 1★, 151 porażek. Przy celowaniu we wszystkie 0 na 200.

## Skany

| Skan | Celowania | Dwie całe grupy jednym strzałem |
| --- | --- | --- |
| gęsty, strzały 1–4 po pudłach (`runs/scan_43231.txt`) | 4 × 460 | strzał 1: 0; strzał 2 (ciężka, wszystko stoi): C i D 10; strzał 3 (wybuchowa): C i D 2; strzał 4: 0 |
| przesunięty o pół kroku (OX 0,05, OY 0,075; `runs/scanoff_43231.txt`) | 4 × 460 | strzał 1: 0; strzał 2: C i D 8; strzał 3: C i D 2, B i C 1; strzał 4: C i D 1 |
| po zamierzonych otwarciach (po C albo D; po A; po B; `runs/scanpre*_43231.txt`) | 6 × 460 | 0 |
| siatka 0,05 m z opóźnieniem 5 klatek, strzały 1–3 zamierzonej trasy (`runs/pts5_43231_s*.txt`) | 3 × 2378 | 0 |

Strzały z dwiema grupami nie skracają minimum: C i D jednym strzałem zdarzają się tylko kulą ciężką przy 90° (ciężka kula w D popycha kolumnę na C; wtedy A czeka na ciężką kulę 6, najwyżej 1★) albo kulą wybuchową przy 180° (wtedy B zostaje na dwie zwykłe kule, najwyżej 3★ w 4 jak trasa zamierzona). Limit 3★ ≤ 3 nie wygrywa z żadną wiązką do 16. Przy strzale 1 (zwykła kula) nie ma żadnego. Pierwszy szkic z ciężką kulą 1 (fiks 43204) miał C i D przy 0° (4 celowania w skanie przesuniętym); dlatego kula 1 jest zwykła. Strzały z trzema zaliczeniami w siatce 0,05 m: strzał 1 słoik B z C albo D 12/2378, strzał 2 puszka orzeszków z D albo B 10/2378, strzał 3 0.

## Tryby (`runs/modes180_*.txt`)

| Trasa | Lite | Full | Full z HUD |
| --- | --- | --- | --- |
| A: C, ciężka w A, wybuchowa w słoik, D | 3★ w 4; kontakty p13, p01, p15, p21 | to samo | to samo |
| W: pudło, ciężka w A, wybuchowa w słoik, C, D | 2★ w 5; kontakty –, p01, p18, p09, p21 | to samo | to samo |
| X: D, ciężka w A, wybuchowa w C, słoik, puszka | 2★ w 5; kontakty p21, p01, p13, p18, p08 | to samo | to samo |

Zaliczenia na strzał są identyczne we wszystkich trzech trybach. Full i Full z HUD są identyczne co do klatki; Lite zalicza o 0–14 klatek później (np. trasa X: strzał 3 w klatce 341 w Lite, 327 w Full).

## Stabilność

`LAB_STRICT_SETTLE=1` (3,5 s) i `LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1` (20 s) przeszły: 22 obiekty, ruch poziomy 3,7 mm, pionowy 2,0 mm, przechył 0,13°, nic nie spadło (największe przesunięcie w laboratorium 4,24 mm).

## Kadr Mobile

`runs/r180.jpg` (540 × 960, 0°): widać siedem z ośmiu liczących się: z lewej wysoki słupek D z pudełkiem z pluszakiem i czerwonym słoikiem, pośrodku skrzynki C z tubą żelków i pomarańczowym słoikiem, z przodu z prawej niebieski słoik i turkusowa puszka na słupkach, za nimi kawałek puszki orzeszków. Liczący się odważnik A jest przy 0° zasłonięty słupkami półki. `runs/r180_turn90.jpg` (po strzale w C i obrocie o 90°): odważnik leży z przodu pośrodku, za nim widać pokrywkę puszki orzeszków; liczący się odważnik wygląda tak samo jak odważniki w słupkach.

## Odległość

Najbliższe układy kampanii: 169 (0,336), 178 (0,341), 82 (0,366). Odległość dają skrzynki pod C i wysoki słupek D, bez lodu.

## Powtórka i hash

`slow_solutions_replay.gd -- all`: 180/180 tras na 3★ w 820 strzałach, lista błędów pusta, hash fizyki `a143328fb2b1068f` bez zmian. Hash poziomu 180 `8af6822f21e5ce22` (z `tools/agent180/hash.gd`, który dla 179 daje zapisany `23bab011519411e1`) wpisano do `solutions.json` ręcznie.

## Koniec świata i kampanii

Po 180 nie ma kolejnego świata w `data/worlds.json`. Kod obsługuje koniec kampanii ogólnie: `commit_level_result` dla ostatniego poziomu zwraca `next_level` 0 (brak przycisku „Dalej”), `test_last_level_has_no_next` i sprawdzenia `campaign_end` w `test_menus.gd` liczą koniec z `LevelLoader.max_level_id()`. Tak samo było, gdy 160 był ostatnim poziomem. Testy: `boardwalk_alleys` w `test_data.gd` ma zakres [161, 180]; w `test_progression.gd` test po 178 sprawdza, że 179 prowadzi do 180 i nie kończy strony, a nowy test po 179 sprawdza, że zapis z ukończonym 179 wznawia grę na 180, a 180 kończy stronę Boardwalk Alleys z `next_level` 0; w `test_menus.gd` zapis po 179 otwiera stronę 9 z wybranym 180 (161–179 ukończone, 180 bieżący).

## Rundy

| Runda | Fiksy | Zmiana | Wynik |
| --- | --- | --- | --- |
| e1–e3 | 43001–43028 | B za D, C z przodu, potem C przed D | ciężka w D zabierała B; ciężka w C zabierała C i D (3★ w 3); wybuch w C sięgał puszki B |
| e4–e7 | 43031–43065 | B dalej w prawo, różne podstawy i przedmioty C | zwykła kula w słoik przy 270° brała całą B, dopóki puszka nie stanęła o blok niżej; resztki C zostawały na drodze ciężkiej kuli |
| e8–e14 | 43071–43154 | C z przodu z lewej za murkami | resztki C z przodu z lewej zawsze trafiały na drogę do odważnika; murki ze skrzynek przewracały się |
| e15–e16 | 43161–43204 | B z przodu z prawej, C i D z tyłu | dobre baterie; odległość 0,336; ale ciężka kula 1 między C i D brała obie grupy |
| e17–e18 | 43211–43224 | C bardziej w prawo albo z tyłu z prawej | C przed słoikiem przy 180° (wybuch w B 1–4/20); skrzynki poza stołem |
| e19 | 43231–43233 | kula 1 zwykła; zamiana C i D | **43231**: przy strzale 1 brak dwóch grup; zamiana nie mieściła się |
| e20–e22 | 43241–43264 | zamiana C i D, niższy D, D dalej do przodu | wysoki słupek pośrodku zasłaniał wybuch (B 8/20); niższy D w zasięgu wybuchu; D bliżej pasa psuł ciężką kulę (12/20) |
| e23–e25 | 43271–43294 | odważnik do przodu, worki na szczycie D, murek przy pasie | żadna zmiana nie usunęła blokady po ciężkiej kuli w dolną część D; murek nie mieści się obok podstawy D |

Szkic z 6–8 strzałami solwera i piątą grupą nie zmieścił się: przy promieniu stołu 1,08 i promieniu wybuchu 1,15 każde dwie grupy na wysokości przedmiotów są w zasięgu wybuchu, a każdy słupek przy lewej krawędzi zrzuca gruz na drogę ciężkiej kuli przy 90°. To samo pokazały próba 170 (lekkie przedmioty jednej grupy zrzucały inną, solwer wygrywał w 2–4) i okrojony kamień milowy 174.

## Odtworzenie

Archiwum [receipts_180.tar.gz](boardwalk_level_180/receipts_180.tar.gz) (SHA-256 `f7ac9154be1ab0de24a7910dc0e1e26b01bdf7427c6d38aa3e854e712f5ccec7`, 382 plików w `SHA256SUMS`, 636 KB) zawiera `NOTES.md`, skrypty laboratorium (`lab/`), `tools/agent180/*.gd` (sonda z `PROBE_DELAY`, losowe trasy, pomiar trybów, hash, ślad), wybrane fiksy (43204, 43231, 43243, 43253, 43263, 43282, 43731), wyniki w `runs/` (rendery jako JPG) i `SHA256SUMS`. Wynik CI prowadzącego (`tools/sandbox.sh lead import && tools/ci/run_tests.sh /tmp/ssbox/lead`: wszystkie zestawy PASS) jest w `runs/lead_ci_summary.txt`.

```sh
lab/bld.sh lab/e19.py && python3 lab/minfix.py 500 43231   # 43231 = poziom 180, 43731 = limit 3★ ≤ 3
lab/bat180.sh 43231 <box>
lab/suite2.sh 43231
lab/runforced180.sh 43231
lab/hand180.sh 180 <box>; lab/hand180b.sh 180 <box>; lab/hgrid.sh 180 <box>
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 180 180
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solutions_replay.gd -- all out=/tmp/replay_out.json
```

## Pytania do właściciela

1. Ciężka kula 2 w dolną część wysokiego słupka D przy 90° może zablokować drogę do odważnika (A 0/20 po strzale w pudełko z pluszakiem; 11 z 40 celowań w D). To jedyny znany pojedynczy strzał, po którym poziomu nie da się wygrać (jak pułapka w deskę na 160). Rundy e20–e25 jej nie usunęły. Czy to akceptowalne dla finału?
2. Zmarnowana ciężka kula 2 kosztuje dwie gwiazdki (odważnik czeka na kulę 6, najwyżej 1★), a zmarnowana kula wybuchowa w nic też daje 1★. Złe otwarcie zwykłą kulą i kula wybuchowa w inną grupę kosztują jedną gwiazdkę.
3. Brief zakładał 6–8 strzałów solwera; finał ma 4 (szablon finału: 3★ ≤ min, 2★ ≤ min + 1, kule min + 2).
4. Przy 0° liczący się odważnik jest zasłonięty słupkami półki; widać go dopiero po obrocie. Wygląda jak odważniki w słupkach.
5. Strzały zabierające C i D razem (2–3% gęstych celowań kulą ciężką przy 90°, ok. 0,5% kulą wybuchową przy 180°) zostają; żaden nie skraca minimum.
