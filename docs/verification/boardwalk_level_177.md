# Boardwalk Alleys 177 · Turn, Then Bank (fiks 37272)

Poziom 177 jest zwykłym poziomem: trzy grupy, minimum trzy strzały solwera, progi 3★ ≤ 3 i 2★ ≤ 4 przy pięciu kulach, obrotnica 90° po każdym strzale. Po 176 (obrotnica i ciężkie kule) łączy obrotnicę z przyznanymi kulami odbijającymi: kule 1 i 2 są odbijające, więc strzał k pada po k−1 ćwierćobrotach, a kula odbijająca 2 zawsze trafia na stół obrócony o 90°.

Lista produktów i platforma są identyczne z fiksem 37272; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) przez `tools/sandbox.sh`. Pomiary laboratoryjne powstały na drzewie ze 176 poziomami (`02e6b33`), a pomiary oznaczone „177” na drzewie roboczym z poziomem 177. Odległość liczono względem drzewa `bd1bc91` (176 poziomów, ta sama zawartość poziomów co `02e6b33`).

## Układ

Cel `count(7)`, 5 kul, 3★ ≤ 3, 2★ ≤ 4, kule 1 i 2 odbijające, obrotnica 90° po każdym strzale. Nie ma chronionego przedmiotu.

| Grupa | Przedmioty | Pozycja |
| --- | --- | --- |
| W, alejka w osi działa | `peanut_tin` p01, `peanut_tin` p02, `jam_blue` p03 (słoik z przodu) | (0; 0,17), (0; 0,52), (0; 0,87) |
| T, słupek z bandą | `gummy_tub` p13 (y 2,77), `cotton_candy_tub` p14 (y 3,20) | (0,30; −0,35) |
| P, niski słupek z tyłu z lewej | `popcorn_bucket` p09 (y 1,76), `gummy_tub` p11 (y 2,17) | (−0,35; −0,73) |

Nieliczące się: pod T pięć odważników, dolny (p04) obrócony o 45° jako banda; pod P dwa odważniki.

Obrót działa jak (x, z) → (z, −x) na każde 90°. Przy 0° alejka celuje w działo, słoik z przodu zatrzymuje kulę, a obok bandy nic nie stoi. Przy 90° alejka leży w poprzek stołu 0,1–0,3 m przed prawą ścianą bandy i kula odbijająca od tej ściany toczy się wzdłuż alejki. Rząd na równi z bandą albo za nią nie dostaje nic od odbicia (próby e1–e3, 37001–37040), więc banda działa tylko przy 90°, nie przy 270°. Przy 180° alejka stoi za żelazną kolumną P. Przy 270° alejka leży w poprzek stołu po drugiej stronie bandy i zwykła kula w prawy bok środkowej puszki zabiera cały rząd.

## Siatki celowań (`runs/bat2_177.txt`, `runs/bat3_177.txt`, `runs/p180core_177.txt`, `runs/row270_177.txt`, `runs/bank_37272.txt`)

| Siatka | Wynik |
| --- | --- |
| T przy 0° jako otwarcie, rdzeń (0,18–0,32 m nad środkiem tuby żelków, x ±0,15; 25) | 25/25 cały T |
| Kula odbijająca 2 w bandę przy 90° po T (względem p04: dx 0,08–0,26, dy −0,03…0,09; 28) | 26 cała alejka, 2 słoik i środkowa puszka |
| To samo po P (28) | 26 cała alejka, 2 słoik i środkowa puszka |
| Rdzeń bandy po T i po P (dx 0,12–0,20, dy 0,04–0,10; po 20) | 17/20 cała alejka, 3 słoik i środkowa puszka |
| Szeroka siatka bandy po T (x −0,29…−0,05, y 0,96–1,08; 52) | 48 cała alejka, 4 nic (kolumna x −0,29) |
| Kula odbijająca 1 w bandę przy 0° (27) | 18 sam słoik, 9 nic |
| Kula w słoik przy 0° (25) | 20 sam słoik, 5 nic |
| P przy 0° (25) | 23 cały P, 2 sam popcorn |
| P przy 180° po T i bandzie (x 0,28–0,48, y 1,96–2,14, z 0,73; 25) | 24 × 3★, 1 sama tuba żelków (lewy górny róg) |
| Alejka przy 180° po dwóch pudłach (32) | 0/32 (schowana za kolumną P) |
| T przy 180° po P i bandzie (25) | 18 cały T, 2 nic, 4 częściowo, 1 T i p01 |
| T przy 270° po słoiku, bandzie i P (25) | 25/25 cały T |
| Zwykła kula w alejkę przy 270° po T, kuli odbijającej 2 w P i strzale w kolumnę P (x −0,37…−0,29, y 0,93–1,13; 25) | 21 × 2★ (x −0,37…−0,31: 20/20), 4 bez słoika |

Gęste skany boczne (`runs/scan177_s1.txt`–`scan177_s4.txt`; x −1,1…1,1 co 0,1, y 0,85…3,25 co 0,15, 391 celowań na strzał, kolejne strzały po pudłach) nie znalazły strzału, który zabrałby dwie całe grupy; były tylko częściowe skrzyżowania. Przy 90° 7 celowań kulą odbijającą 2 prosto w alejkę zabiera cały rząd; to ta sama grupa, nie skrzyżowanie.

Skan przesunięty o pół kroku (`runs/scanoff177_a.txt`, `scanoff177_b.txt`; OX 0,05, OY 0,075) znalazł strzały, które muskają górę P i trafiają w górę T:

- strzał 1 przy 0°: jedno celowanie (0,25; 2,725; 0). W siatce co 2,5 cm wokół niego 1 z 15 (`runs/pt_fine177.txt`). Po nim strzał z bandy (−0,19; 1,05; −0,3) daje 3★ w 2 strzałach;
- strzał 2 przy 90°: (−0,65; 2,575) i (−0,55; 2,575), w oknie x −0,7…−0,5, y 2,525–2,625 13 z 25. To marnuje kulę odbijającą 2, więc alejka czeka na zwykłą kulę przy 270° (najwyżej 2★);
- strzał 3 przy 180°: (0,25; 2,725). Po otwarciu słoikiem albo pudłem i strzale z bandy plama x 0,22–0,28, y 2,725–2,775 (ok. 5 × 5 cm) zabiera oba słupki w 10 z 35 celowań (`runs/pt_fine177_s3.txt`). To druga trasa na 3★ w trzech strzałach: słoik albo pudło, banda, oba słupki.

Te sprzężenia zgłaszam, nie poprawiłem ich. Poprawka wymagałaby zmiany wysokości słupków i ponownego pomiaru całego poziomu.

## Złe otwarcia i solwer

- **Wymuszone złe otwarcia** (`runs/forced177.txt`, `runs/f177_*.jsonl`, `lab/runforced177.sh`). Szesnaście otwarć × 80 losowych kontynuacji × celowanie w liczące się albo we wszystkie = 2560 tras, 0 × 3★. Otwarcia:
  - kula odbijająca 1 w bandę: prawa część (0,42; 1,0; −0,35), środek (0,3; 1,0; −0,35), lewa część (0,18; 1,0; −0,35);
  - słoik (0; 0,97; 0,87), góra słoika (0; 1,12; 0,87), środkowa puszka (0,05; 1,0; 0,52);
  - kolumna T (0,3; 1,7; −0,35), kolumna P (−0,35; 1,3; −0,73);
  - stół (0; 0,85; 0,3), pudło (1,9; 4,4; 0), nad T (0,3; 3,8; −0,35), przerwa między słupkami (0; 2,4; −0,6);
  - cztery zmarnowane kule odbijające 2: T, potem kula odbijająca w P; P, potem kula odbijająca w T; T, potem pudło; T, potem kula odbijająca w słoik.

  Przy celowaniu w liczące się 2★ wypadło w 0–8 z 80 kontynuacji po każdym otwarciu.
- **Ręczne kontynuacje** (`runs/hand2star177b.txt`, `runs/hand2star177c.txt`, `runs/hand2star177d.txt`). Po 11 z 12 złych otwarć strzał z bandy (−0,19; 1,0; −0,3), P przy 180° i T przy 270° dają 2★ w 4. Wyjątek to kula odbijająca 1 w prawą część bandy (0,42; 1,0; −0,35): zahacza o słoik i spycha środkową puszkę do (0,33; 0,17) obok bandy. Strzał z bandy zabiera wtedy tylko bliższą puszkę (8 innych celowań bandy też), a najlepsza znaleziona kontynuacja to 1★ w 5 (banda, P, puszka przy 270° (−0,165; 1,0; 0,33), T przy 360°). Celowanie bandy (−0,21; 1,05; −0,3) po pudle zostawia bliższą puszkę na stole, więc do kontynuacji użyto (−0,19; 1,0; −0,3).
- **Losowe trasy bez wymuszenia** (`runs/r177_co1.jsonl`, `runs/r177_co0.jsonl`): przy celowaniu w liczące się 0/200 × 3★ (30 × 1★, 7 × 2★, 163 porażki); przy celowaniu we wszystkie 0/200 × 3★ (3 × 1★, 2 × 2★, 195 porażek).
- **Solwer standardowy na 177** (`runs/solve177f/`).
  - Lite wiązka 1: FAIL, najlepiej 5/7.
  - Lite wiązka 2: FAIL, najlepiej 5/7.
  - Lite wiązka 3 (domyślna): PASS 3★ w 3, (0,41; 2,77; −0,35) → (−0,18; 0,98; −0,30) → (0,24; 1,76; 0,73). Najmniejsza wiązka, która wygrywa, to 3.
  - Lite wiązka 6: PASS w 3, (0,30; 2,87; −0,35) → (−0,18; 0,98; −0,30) → (0,35; 1,90; 0,73).
  - Real-scene, wiązka 6: PASS w 3, (0,30; 2,87; −0,35) → (−0,18; 0,98; −0,30) → (0,24; 1,76; 0,73).
- **Minimum** (`runs/solve37772/`, `runs/solve_min37772.txt`): fiks 37772 to ten sam układ z limitem 3★ ≤ 2. Solwer nie wygrywa z wiązką 1, 2, 3, 6 ani 16, najlepiej 5/7.

## Tryby, stabilność, kadr, odległość

- **Trasy w Lite, Full i Full z HUD** (`runs/m37272A-0.19_*.json`, `m37272A-0.21_*`, `m37272A-0.23_*`, `runs/m177W2_*.json`, `runs/m177X2_*.json`, `runs/modes177W2.txt`, `runs/modes177X2.txt`):
  - A (T (0,3; 3,02; −0,35), banda (−0,19 / −0,21 / −0,23; 1,05; −0,3), P (0,38; 2,05; 0,73)): 3★ w 3. Pierwsze kontakty p13 (klatka 39), p04 (223), p09 we wszystkich trybach.
  - W2 (słoik, banda (−0,19; 1,0; −0,3), P, T): 2★ w 4.
  - X2 (T, kula odbijająca 2 w P, zwykła kula w schowaną alejkę przy 180°, która trafia kolumnę P, zwykła kula w alejkę przy 270° (−0,33; 1,03; 0)): 2★ w 4.

  Pierwsze kontakty, zaliczenia na strzał i gwiazdki są takie same we wszystkich trybach. Na X2 kontakt z kolumną P w strzale 3 przychodzi w Full o jedną klatkę później (364 → 365), ten sam obiekt. Na A klatka pierwszego kontaktu strzału 3 różni się między trybami (przedmioty spadają do morza i gotowość do strzału przesuwa się), obiekt i zaliczenia są te same.

  Wcześniejsza wersja z alejką 0,04–0,06 m bliżej bandy (fiks 37265, ten sam układ słupków) miała w strzale z bandy pierwszy kontakt bandy albo bliższej puszki w tej samej klatce 223, zależnie od trybu, a celowanie −0,23 zostawiało w Full bliższą puszkę. Odsunięcie alejki (37272) usunęło tę różnicę.
- **Stabilność ścisła** (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab177_*.log`): PASS w obu oknach, 14 obiektów, 2,5 mm, 0,09°.
- **Kadr Mobile** (`runs/r177.jpg`). Z prawej wysoki słupek z granatowych odważników z tubą żelków i watą na górze; na dole widać róg odważnika obróconego o 45° (bandę). Z lewej niski słupek z dwóch odważników z kubłem popcornu i tubą żelków. Pośrodku słoik dżemu, za nim częściowo widoczne puszki orzeszków. Wszystkie siedem liczących się przedmiotów jest w kadrze.
- **Odległość** (`runs/dist177.txt`): 102 0,339, 62 0,342, 94 0,345, 119 0,349; brak dosłownych i lustrzanych kopii. Powyżej progu ~0,3 i celu 0,32. W świecie: 172 0,349, 170 0,380, 163 0,384, 166 0,387, 169 0,402, 171 0,403, 176 0,409, 167 0,418, 175 0,441, 168 0,441, 173 0,448, 165 0,496, 174 0,537, 164 0,538, 161 0,551, 162 0,579.
- **Powtórka wszystkich tras** z `tests/gameplay/solutions.json` (`runs/replay177_all.log`, `runs/replay177_all.json`): 177 poziomów, 810 strzałów, 0 błędów, 0 nieaktualnych hashy. Hash fizyki `a143328fb2b1068f` bez zmian. Hash poziomu 177 to `b022d79c80344eb9`, wpisany ręcznie. `merge_solutions.py --stamp` zmienia kolejność kluczy we wpisach 141–144, więc jego wyniku nie użyto.

## Przebieg i odrzucone warianty

- **Próby fizyki** (`lab/e1.py`–`lab/e3.py`, 37001–37040). Banda z odważnika obróconego o 45° (obrys AABB 0,283). Odbicie zabiera rząd tylko wtedy, gdy rząd stoi 0,1–0,3 m przed ścianą bandy. Alejka ze słoikiem z przodu: zwykła kula w słoik zabiera tylko słoik. Alejka z puszką z przodu jest zbijana w całości, więc słoik stoi z przodu.
- **c1–c3** (`lab/c1.py`–`lab/c3.py`). Dobór bandy i rzędu; przy 180° rząd był odsłonięty z prawej strony.
- **c4, c9**. Słupek P przy tylnej krawędzi chowa rząd przy 180°, ale przedmioty T spadały na P.
- **c5** (P w (−0,4; −0,7)) usunął spadanie przedmiotów T na P.
- **c6–c8, c11–c13**. Rozdzielenie wysokością i warianty górnych przedmiotów zmniejszyły sprzężenie P i T przy 90° i 270°. 37224 (P z popcornem i watą) miał jedno celowanie, w którym kula prosto w rząd odbijała się w watę P.
- **c10**. Przesunięcie kolumny T nie chowa niskiego rzędu.
- **c14–c16** (37231–37266). Podstawa P z odważników podnosi odległość do ok. 0,34. 37265 (P (−0,35; −0,73), dwa odważniki, popcorn i tuba żelków; alejka z 0,11 / 0,46 / 0,81) przeszedł standardowe skany, siatki, wymuszone trasy (0 × 3★ w 2560) i powtórkę, ale tryby różniły się pierwszym kontaktem strzału z bandy.
- **c17** (37271–37274). Alejka odsunięta od bandy; 37272 (0,17 / 0,52 / 0,87) ma zgodne tryby i szeroką siatkę bandy 48/52. To poziom 177.

## Odtworzenie

Archiwum [receipts_177.tar.gz](boardwalk_level_177/receipts_177.tar.gz) (SHA-256 `2c239ac0133ba51e6a53adfa62da835d07f46617d9c545ae00fe1b6400aa8903`, 445 plików w `SHA256SUMS`, 662 KB) zawiera:

- `NOTES.md`;
- skrypty laboratorium:
  - `lab/b176.py`, `lab/bld.sh` budują fiksy, receptury `lab/c*.py`, `lab/e*.py`;
  - `lab/minfix.py` tworzy fiksy z limitem o jeden niższym;
  - `lab/rt.py` sprawdza trasy z obrotem;
  - siatki `lab/gb2.py`, `lab/bat2.sh`, skany `lab/scan2.py` (standardowy) i `lab/scan3.py` (przesunięty);
  - `lab/forced.sh`, `lab/runforced177.sh`, `lab/rnd.sh`, `lab/modes.sh`, `lab/m.sh`, `lab/stab.sh`, `lab/solveb.sh`, `lab/final177.sh`, `lab/dfast.py`, `lab/dfast.sh`;
- `tools/agent177/*.gd` (sonda, losowe trasy, pomiar trybów, hash, ślad);
- wybrane fiksy: 37265, 37272 i 37772;
- wyniki w `runs/` (rendery jako JPG, logi solwera skrócone do wierszy z wynikiem).

```sh
lab/bld.sh lab/c17.py && python3 lab/minfix.py 500 37272   # fiksy 37271–37274 (37272 = poziom 177), 37772 = limit 3★ ≤ 2
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 177 177 /tmp/solve177
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 177 177
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solutions_replay.gd -- all out=/tmp/replay_out.json
```
