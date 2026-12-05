# Boardwalk Alleys 176 · Heavy After the Turn (fiks 35860)

Poziom 176 jest zwykłym poziomem i otwiera ostatni odcinek rozdziału przed finałem 180: trzy grupy, minimum trzy strzały solwera, progi 3★ ≤ 3 i 2★ ≤ 4 przy pięciu kulach. Daje jedyne połączenie, którego rozdział jeszcze nie miał: obrotnicę 90° po każdym strzale (168–170) razem z przyznaną kulą. Kule 2 i 4 są ciężkie (jak 165 i 171), więc strzał k pada po k−1 ćwierćobrotach, a ciężka kula 2 zawsze trafia na stół obrócony o 90°.

Lista produktów i platforma są identyczne z fiksem 35860; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt). Pomiary laboratoryjne powstały na drzewie ze 175 poziomami (`7544da1`, ta sama zawartość co `e7f235f` na `main`), a pomiary oznaczone „176” na drzewie roboczym z poziomem 176. Odległość liczono względem `e7f235f` (poziomy 1–175). Żaden pomiar nie pochodzi z urządzenia.

## Układ

Cel `count(6)`, 5 kul, 3★ ≤ 3, 2★ ≤ 4, kule 2 i 4 ciężkie, obrotnica 90° po każdym strzale. Nie ma chronionego przedmiotu.

| Grupa | Przedmioty | Pozycja |
| --- | --- | --- |
| W, alejka z tyłu | `iron_weight` p01 obrócony o 90° (y 0,98), `peanut_tin` p02 | (0,36; −0,55) i (0,72; −0,55) |
| P1, lewy słupek | `plush_box` p13 (y 2,83), `popcorn_bucket` p14 (y 3,30) | (−0,80; 0) |
| P2, prawy słupek z przodu | `plush_box` p10 (y 1,69), `popcorn_bucket` p12 (y 2,16) | (0,14; 0,85) |

Nieliczące się: pod P1 pięć odważników, pod P2 trzy worki z piaskiem obrócone o 90°.

Obrót działa jak (x, z) → (z, −x) na każde 90°. Przy 0° odważnik i puszka stoją w poprzek linii strzału. Przy 90° stoją w osi działa, odważnik z przodu (−0,55; −0,36), puszka za nim. Przy 270° też są w osi, ale z przodu stoi puszka. Zwykła kula nigdy nie rusza odważnika (6 kg). Ciężka kula (masa ×3) spycha go ze stołu tylko wtedy, gdy stoi on najwyżej ok. 0,6–0,68 m od krawędzi w kierunku lotu kuli. Jedyna trasa na 3★ to słupek przy 0°, ciężka kula 2 w odważnik przy 90°, drugi słupek przy 180°.

## Siatki celowań (`runs/bat_35860.txt`, `runs/bat176b_v.txt`, `runs/bat176c_v.txt`, `runs/cpl_35860.txt`, `runs/heavy270_176.txt`)

| Siatka | Wynik |
| --- | --- |
| P1, pluszak przy 0° jako otwarcie (x −0,95…−0,65, y 2,75–2,99; 25) | 25/25 cały P1 |
| Ciężka kula 2 w odważnik przy 90° po P1, rdzeń (x −0,63…−0,47, y 0,98–1,10; 20) | 20/20 cała alejka |
| To samo w pasie ±0,16 m (x −0,71…−0,39, y 0,98–1,14; 25) | 20 cała alejka, 5 nic (kolumna przy prawej krawędzi ściany, x −0,39) |
| Ciężka kula 2 w odważnik przy 90° po P2 (25) | 20 cała alejka, 5 nic (niskie celowania w stół) |
| P2 przy 180° po P1 i W, dolna część pluszaka (y 1,57–1,65; 15) | 15/15 cały P2 |
| P2 przy 180°, y 1,69 (5) | 3 cały P2, 2 sam pluszak |
| P2 przy 180°, y 1,73–1,77 (10) | 6 cały P2, 4 sam pluszak |
| P2 przy 0° jako otwarcie (x −0,01…0,19, y 1,84–2,04; 25) | 22 cały P2, 3 sam pluszak |
| P2 przy 0°, środek pluszaka (x −0,01…0,29, y 1,61–1,85; 25) | 8 cały P2, 12 sam pluszak, 3 sam popcorn, 2 nic |
| P1 przy 180° po P2 i W (25) | 24 cały P1, 1 sam pluszak |
| Ciężka kula 2 w P1 i P2 przy 90°, zwykła przy 0°, 180°, 270° (`cpl`, po 25) | żadne celowanie nie zabrało dwóch całych grup; ciężka kula w kolumnę P1 przy 90° zabrała P1 i puszkę w 2/25 (odważnik zostaje) |
| Ciężka kula 4 przy 270° po P1 i P2 (x 0,47…0,63, y 0,98–1,10; 15) | 9 cała alejka (prawa połowa odważnika, x ≥ 0,55), 6 sama puszka |

Gęste skany boczne (`runs/scan1_35860.txt`, `scan2_`, `scan3_`; x −1,1…1,1 co 0,1, y 0,85…3,25 co 0,15, 391 celowań na strzał, kolejne strzały po pudłach) nie znalazły strzału, który zabrałby dwie całe grupy. Częściowe skrzyżowania: przy 90° dwa celowania zabrały coś z alejki i coś z P1 (bez całych grup). Kula w górny worek P2 przy 0° (0,14; 1,62; 0,85) zabiera puszkę i popcorn P2. To zmarnowany strzał, który nie kończy żadnej grupy.

## Złe otwarcia i solwer

- **Wymuszone złe otwarcia** (`runs/forced35860.txt`, `runs/forced35860b_*.txt`, `runs/f35860_*.jsonl`; fiks 35860 = poziom 176). Szesnaście otwarć × 80 losowych kontynuacji × celowanie w liczące się albo we wszystkie = 2560 tras, 0 × 3★. Otwarcia:
  - P2: góra popcornu (0,2; 2,5; 0,8), środek popcornu (0,14; 2,16; 0,85), prawa krawędź pluszaka (0,3; 1,69; 0,85), górny worek (0,14; 1,55; 0,85), kolumna (0,2; 1,3; 0,8);
  - zwykła kula w puszkę (0,78; 1,05; −0,6) i w odważnik (0,28; 0,98; −0,6);
  - P1: kolumna (−0,8; 1,5; 0) i góra popcornu (−0,8; 3,45; 0);
  - stół (0; 0,85; 0,2), przerwa między słupkami (−0,3; 2,6; 0,4), nad P1 (−0,8; 3,9; 0), pudło (1,9; 4,4; 0);
  - trzy otwarcia z ciężką kulą 2 wydaną źle: P1, potem ciężka w P2 (0,8; 1,97; −0,2); P1, potem pudło; kolumna P1, potem ciężka w P1.

  Przy celowaniu w liczące się 2★ wypadło w 1–15 z 80 kontynuacji po każdym otwarciu. Celowanie w środek pluszaka P2 (0,2; 1,85; 0,8), pierwotnie na liście, zabiera cały P2 (24/80 × 3★), więc to dobre otwarcie i wypadło z listy.
- **Ręczne kontynuacje** (`runs/hand2star35860.txt`): ciężka kula 2 w odważnik, potem oba słupki dają 2★ w 4 strzałach po każdym otwarciu, które zostawia P2 w całości. Po otwarciach zabierających sam popcorn P2 pluszak leży na stole blisko środka i ręczne celowania go nie zrzucają. Trasy na 2★ z wymuszonych przebiegów zbijają go niskim strzałem, np. po środku popcornu: ciężka (−0,65; 0,98; −0,72), P1 (0,66; 2,83; 0), ciężka kula 4 w pluszak (0,01; 1,03; 0,04).
- **Losowe trasy bez wymuszenia** (`runs/r176_co*.jsonl`): przy celowaniu w liczące się 14/200 × 3★, 130/200 porażek. Z tych 3★:
  - 6 otworzyło całym P1;
  - 7 otworzyło całym P2;
  - 1 otworzyło samym pluszakiem P2 (0,00; 1,69; 0,85). Popcorn spadł wtedy na stół w alejkę (−0,17; 0,98; −1,0 przy 90°), a ciężka kula zgarnęła go razem z odważnikiem. To niechlujne otwarcie P2, nie złe otwarcie, i działa tylko przy x ≈ 0 (przy x −0,05, 0,25 i 0,3 popcorn zostaje).

  Przy celowaniu we wszystkie 0/200 × 3★.
- **Solwer standardowy na 176** (`runs/solve176/*.log`). Wystarcza wiązka 1.
  - Lite wiązka 1: PASS 3★ w 3, (−0,66; 2,83; 0) → (−0,55; 0,98; −0,36) → (−0,14; 2,30; −0,85).
  - Wiązka 2: PASS w 3, (−0,80; 2,69; 0) → (−0,65; 0,98; −0,72) → (−0,14; 1,69; −0,85).
  - Wiązka 3: PASS w 3, (−0,80; 2,69; 0) → (−0,55; 1,09; −0,72) → (−0,14; 1,69; −0,85).
  - Wiązka 6: PASS w 3, ta sama trasa co wiązka 2.
  - Real-scene, wiązka 6: PASS w 3, (−0,66; 2,83; 0) → (−0,55; 0,98; −0,36) → (−0,14; 1,69; −0,85).
- **Minimum** (`runs/solve36860/`): fiks 36860 to ten sam układ z limitem 3★ ≤ 2. Solwer nie wygrywa z wiązką 1, 2, 3, 6 ani 16, najlepiej 4/6.

## Tryby, stabilność, kadr, odległość

- **Trasy w Lite, Full i Full z HUD** (`runs/m35860*_*.json`, `runs/modes35860.txt`, `runs/modes35860X.txt`):
  - A (P1, ciężka w odważnik, P2): 3★ w 3.
  - W (zwykła kula w odważnik, ciężka w odważnik, P2, P1): 2★ w 4.
  - X (P1, ciężka kula 2 zmarnowana na P2, zwykła w odważnik przy 180°, ciężka kula 4 w puszkę przy 270°, która zabiera samą puszkę, pudło): porażka po 5.

  Pierwsze kontakty, zaliczenia na strzał i wynik są takie same we wszystkich trybach. Full i Full z HUD są identyczne co do klatki.

  Przesunięcia w Full: na trasach A i X pluszak P1 jest zaliczony 3 klatki wcześniej (118 → 115), a popcorn P1 16 klatek później (143 → 159), bo spada do morza. Gotowość do strzału 2 przychodzi przez to 16 klatek później (179 → 195), a wszystkie późniejsze kontakty i zaliczenia przesuwają się o 13–16 klatek. Zwycięstwo A przychodzi w klatce 420 zamiast 394, porażka X w 650 zamiast 634. Na trasie W wszystko do strzału 4 jest identyczne co do klatki; pluszak P1 przychodzi 4 klatki wcześniej (448 → 444), a zwycięstwo 17 klatek później (456 → 473).

  Pierwsza wersja trasy X celowała w strzałach 3 i 4 w puste miejsce. Kula dotykała wtedy tylko scenerii; Lite zapisał pierwszy kontakt ze scenerią („node”), a Full nie. Tej wersji nie użyto, zastąpiła ją trasa z celami na stole.
- **Stabilność ścisła** (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab176_*.log`): PASS w obu oknach, 14 obiektów, 3,4 mm, 0,11°.
- **Kadr Mobile** (`runs/r176.jpg`). Z lewej wysoki słupek z pięciu granatowych odważników z pluszakiem i popcornem. Pośrodku z przodu słupek z trzech worków z pluszakiem i popcornem. Za nim z prawej puszka orzeszków. Liczący się odważnik widać częściowo, jako granatową ścianę na prawo od kolumny worków, pod puszką. Pozostałe pięć liczących się przedmiotów widać w całości. Licznik pokazuje 0/6. Odważnik wygląda tak samo jak nieliczące się odważniki słupka; gracz poznaje go po liczniku i po tym, że stoi na stole obok puszki.
- **Odległość** (`runs/dist176.json`): 175 0,318, 166 0,326, 173 0,365, 163 0,369, 82 0,378; brak dosłownych i lustrzanych kopii. To poniżej celu 0,32, ale powyżej progu ~0,3. W świecie: 161 0,590, 162 0,566, 163 0,369, 164 0,476, 165 0,522, 166 0,326, 167 0,438, 168 0,416, 169 0,386, 170 0,456, 171 0,423, 172 0,398, 173 0,365, 174 0,430, 175 0,318. Odległość dają słupki z odważników i worków, bez lodu.
- **Powtórka wszystkich tras** z `tests/gameplay/solutions.json` (`runs/replay_all.log`, `runs/replay_out.json`): 176 poziomów, 807 strzałów, 0 błędów. Hash fizyki `a143328fb2b1068f` bez zmian. Hash poziomu 176 to `880f9ce86ae02efe`. Powtórka „changed” po wpisaniu hasha: 0 poziomów do powtórki. Ostrzeżenie Jolta o limicie zadań przy poziomie 60 występowało też w powtórkach 174 i 175.

## Przebieg i odrzucone warianty

- **Pomysł D5** (`lab/c1.py`–`lab/c5.py`, 35001–35044). Alejka z odważnika i lekkiego przedmiotu w poprzek tyłu, w osi po jednym obrocie. Ciężka kula spycha odważnik tylko blisko krawędzi: 35033 15/15, 35030–35032 3–8 z 20. Trzy przedmioty w alejce nie mieściły się bez ostrzeżenia `layout_tool` o obrysach, więc alejka ma dwa. Na 35044 kubek z lewego przedniego słupka wpadał w alejkę.
- **Przegląd 1** (35100–35399, `lab/sw1.py`, `runs/sw1_*.txt`). Losowe słupki. Najdalsze 35188 (0,343) i 35238 (0,336) miały P2 z przodu po lewej, co sprzęgało P1 i P2 przy 0° (1–2/25). Z limitem 2 strzałów wygrały 36116 i 36200.
- **Przegląd 2** (35400–35699, `lab/sw2.py`). P2 pośrodku z przodu i murki wzdłuż alejki. Wybrano 35514 (0,344), 35639 (0,332) i 35644 (0,327). Murki (`lab/c6.py`, 35700–35723) blokowały tor ciężkiej kuli po obrocie.
- **35706 / 35770 / 35800** (`lab/c7.py`–`lab/c11.py`). Bez murków, drugi przedmiot alejki to karton soku albo kubek. Solwer nie wygrywał na żadnej wiązce (najlepiej 5/6), bo zachłannie brał lekki przedmiot alejki razem ze słupkiem (np. 35800: krawędź P2 (0,31; 2,44; 0,8) zabiera P2 i karton). Odważnik zostawał wtedy bez ciężkiej kuli w osi. Zmiana szczytów słupków (c7) obniżała odległość do 0,30–0,325.
- **Cięższy drugi przedmiot** (`lab/c12.py`, 35810–35814): dżem, słoik pomarańczowy, dzbanek, kula gum, puszka orzeszków. Wszystkie wygrywały w 3 z wiązką 1. 35814 (puszka orzeszków, P2 odważnik–worek–odważnik przy x 0,2) przeszedł cały zestaw (0 × 3★ w 2080 wymuszonych trasach), ale liczący się odważnik był w kadrze schowany za podstawą P2 (`runs/r35814.jpg`).
- **Widoczność** (`lab/c13.py`–`lab/c16.py`, 35820–35867). P2 przy x −0,05 (35820, 35822) odbijał celowania w swoją prawą krawędź w P1, a 35822 wygrał w 2 strzałach. Węższa podstawa z trzech worków obróconych o 90° i alejka przesunięta do x 0,36 odsłaniają część odważnika (`runs/c16_renders.jpg`). 35864 (P2 (0,2; 0,8)) i 35865 (cztery worki) sprzęgały P2 i P1 przy 180° albo 90°. Wybrano 35860.

## Odtworzenie

Archiwum [receipts_176.tar.gz](boardwalk_level_176/receipts_176.tar.gz) (SHA-256 `a699a65913c3a738ac5e41237d6e9fd54e24b9999078e5bab1b156264aaac677`, 400 plików w `SHA256SUMS`, 470 KB) zawiera:

- `NOTES.md`;
- skrypty laboratorium:
  - `lab/b176.py` buduje fiksy, receptury `lab/c*.py`, `lab/sw1.py`, `lab/sw2.py`;
  - `lab/minfix.py` tworzy fiksy z limitem o jeden niższym;
  - `lab/rt.py` sprawdza trasy z obrotem;
  - siatki `lab/gb.py`, `lab/bat176.sh`, `lab/scan.py`;
  - `lab/forced.sh`, `lab/runforced176.sh`, `lab/rnd.sh`, `lab/hand176.py`, `lab/modes.sh`, `lab/m.sh`, `lab/stab.sh`, `lab/solveb.sh`, `lab/distance.py`, `lab/dist_main.py`;
- `tools/agent176/*.gd` (sonda, losowe trasy, pomiar trybów, ślad);
- wybrane fiksy, w tym 35860 i 36860;
- wyniki w `runs/` (rendery jako JPG, logi solwera skrócone do wierszy z wynikiem).

Kopia `tests/gameplay/support/solver.gd` w laboratorium miała dopisane wypisywanie czterech najlepszych kandydatów w trybie `SOLVE_VERBOSE`. Wyniki solwera na poziomie 176 pochodzą z niezmienionego repozytorium.

```sh
lab/bld.sh lab/c16.py && python3 lab/minfix.py 1000 35860   # fiksy 35860–35867 (35860 = poziom 176), 36860 = limit 3★ ≤ 2
SOLVE_BEAM=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 176 176 /tmp/solve176
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 176 176
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solutions_replay.gd -- all out=/tmp/replay_out.json
```
