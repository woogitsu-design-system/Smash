# Boardwalk Alleys 177 · Turn, Then Bank (fiks 37287)

Poziom 177 jest zwykłym poziomem: trzy grupy, minimum trzy strzały solwera, progi 3★ ≤ 3 i 2★ ≤ 4 przy pięciu kulach, obrotnica 90° po każdym strzale. Po 176 (obrotnica i ciężkie kule) łączy obrotnicę z przyznanymi kulami odbijającymi: kule 1 i 2 są odbijające, więc strzał k pada po k−1 ćwierćobrotach, a kula odbijająca 2 zawsze trafia na stół obrócony o 90°.

Lista produktów i platforma są identyczne z fiksem 37287; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) przez `tools/sandbox.sh`. Pomiary laboratoryjne powstały na drzewie ze 176 poziomami (`02e6b33`), a pomiary oznaczone „177” na drzewie roboczym z poziomem 177. Odległość liczono względem drzewa `bd1bc91` (176 poziomów, ta sama zawartość poziomów co `02e6b33`).

Pierwsza wersja tego poziomu (fiks 37272) miała drugą trasę na 3★ przez strzał zabierający oba słupki. Na prośbę prowadzącego poziom przeszedł jedną iterację (sekcja „Iteracja”). Wyniki pierwszej wersji są w archiwum w `runs/old37272/`.

## Układ

Cel `count(7)`, 5 kul, 3★ ≤ 3, 2★ ≤ 4, kule 1 i 2 odbijające, obrotnica 90° po każdym strzale. Nie ma chronionego przedmiotu.

| Grupa | Przedmioty | Pozycja |
| --- | --- | --- |
| W, alejka w osi działa | `peanut_tin` p01, `peanut_tin` p02, `jam_blue` p03 (słoik z przodu) | (0; 0,17), (0; 0,52), (0; 0,87) |
| T, słupek z bandą | `gummy_tub` p14 (y 3,13), `cotton_candy_tub` p15 (y 3,56) | (0,30; −0,35) |
| P, niski słupek z tyłu z lewej | `popcorn_bucket` p09 (y 1,62), `gummy_tub` p11 (y 2,03) | (−0,35; −0,73) |

Nieliczące się: pod T sześć odważników, dolny (p04) obrócony o 45° jako banda; pod P odważnik i worek z piaskiem.

Obrót działa jak (x, z) → (z, −x) na każde 90°. Przy 0° alejka celuje w działo, słoik z przodu zatrzymuje kulę, a obok bandy nic nie stoi. Przy 90° alejka leży w poprzek stołu 0,1–0,3 m przed prawą ścianą bandy i kula odbijająca od tej ściany toczy się wzdłuż alejki. Rząd na równi z bandą albo za nią nie dostaje nic od odbicia (próby e1–e3, 37001–37040), więc banda działa tylko przy 90°, nie przy 270°. Przy 180° alejka jest schowana. Przy 270° alejka leży w poprzek stołu po drugiej stronie bandy i zwykła kula w prawy bok środkowej puszki zabiera cały rząd.

## Opóźnienie strzału

Sonda laboratorium (`tools/agent177/probe.gd`) i solwer strzelają w pierwszej klatce, w której stół jest gotowy. Losowe trasy (`rnd.gd`) i gracz strzelają później. Przy chaotycznych trafieniach to zmienia wynik. Kula odbijająca 1 w kolumnę P (−0,35; 1,3; −0,73) trafia w lewą krawędź słoika: w klatce 0 nie zabiera nic, a strzał 1–30 klatek później zabrał całą alejkę. Na wersji 37291 dało to 28/80 × 3★ w wymuszonych trasach. Sonda ma teraz zmienną `PROBE_DELAY`. Skany, siatki i trasy ręczne poziomu 177 powtórzono z opóźnieniem 5 klatek; skan słupków 0,05 m zrobiono w obu wariantach.

## Siatki celowań (opóźnienie 5 klatek; `runs/bat2_177.txt`, `runs/bat3_177.txt`, `runs/bank_177.txt`, `runs/p180core_177.txt`, `runs/row270_177.txt`, `runs/lane0_d5_37287.txt`)

| Siatka | Wynik |
| --- | --- |
| T przy 0° jako otwarcie, rdzeń (0,18–0,32 m nad środkiem tuby żelków, x ±0,15; 25) | 25/25 cały T |
| T przy 0°, środek tuby (25) | 23 cały T, 2 nic; wata zostaje często na słupku i spada w następnym strzale |
| Kula odbijająca 2 w bandę przy 90° po T z rdzenia (x −0,27…−0,07, y 0,96–1,08; 24) | 24/24 cała alejka |
| To samo po P (24) | 24/24 cała alejka |
| Banda po T w środek tuby (siatka `bat2`, 28) | 12 cała alejka, 16 słoik i środkowa puszka (spadająca wata) |
| Banda po P (siatka `bat2`, 28) | 25 cała alejka, 3 dwa z trzech |
| Kula odbijająca 1 w bandę przy 0° (27) | 19 sam słoik, 2 słoik i środkowa puszka, 6 nic |
| Kula w słoik przy 0° (25) | 20 sam słoik, 5 nic |
| Kula odbijająca 1 w ścianę słoika i kolumnę P przy 0° (188) | 2 cała alejka (muśnięcie krawędzi słoika), reszta najwyżej słoik i puszka |
| P przy 0°, rdzeń (25) | 25/25 cały P |
| P przy 180° po T i bandzie (x 0,25–0,45, y 1,70–2,00, z 0,73; 25) | 24 × 3★, 1 × 2★ |
| Alejka przy 180° po dwóch pudłach (32) | 0/32 |
| T przy 180° po P i bandzie (25) | 17 cały T, 5 nic, 3 częściowo |
| T przy 270° po słoiku, bandzie i P (25) | 25/25 cały T |
| Zwykła kula w alejkę przy 270° po T, kuli odbijającej 2 w P i strzale w kolumnę P (x −0,37…−0,29, y 0,93–1,13; 25) | 21 × 2★, 4 porażki |

Gęste skany boczne (`runs/scan177_s1.txt`–`scan177_s4.txt`; x −1,1…1,1 co 0,1, y 0,85…3,25 co 0,15, 391 celowań na strzał, kolejne strzały po pudłach) i skany przesunięte o pół kroku (`runs/scanoff177_a.txt`, `scanoff177_b.txt`; OX 0,05, OY 0,075) nie znalazły strzału, który zabrałby dwie całe grupy. Przy 90° 8–10 celowań kulą odbijającą 2 prosto w alejkę zabiera cały rząd; to ta sama grupa, nie skrzyżowanie. Skan siatką 0,05 m nad słupkami (`runs/pts_177.txt`, `lab/pts.py`, `lab/screen.sh`: przy 0° x −0,7…0,65, przy 90° x −1,1…0, przy 180° x −0,65…0,7, y 1,5–3,4; 1092 + 897 + 1092 celowań) nie znalazł strzału zabierającego oba słupki ani z opóźnieniem 0, ani 5 klatek.

## Złe otwarcia i solwer

- **Wymuszone złe otwarcia** (`runs/forced177.txt`, `runs/f177_*.jsonl`, `lab/runforced177.sh`). Szesnaście otwarć × 80 losowych kontynuacji × celowanie w liczące się albo we wszystkie = 2560 tras, 0 × 3★. Otwarcia:
  - kula odbijająca 1 w bandę: prawa część (0,42; 1,0; −0,35), środek (0,3; 1,0; −0,35), lewa część (0,18; 1,0; −0,35);
  - słoik (0; 0,97; 0,87), góra słoika (0; 1,12; 0,87), środkowa puszka (0,05; 1,0; 0,52);
  - kolumna T (0,3; 1,7; −0,35), kolumna P (−0,35; 1,3; −0,73);
  - stół (0; 0,85; 0,3), pudło (1,9; 4,4; 0), nad T (0,3; 4,4; −0,35), przerwa między słupkami (0; 2,4; −0,6);
  - cztery zmarnowane kule odbijające 2: T, potem kula odbijająca w P; P, potem kula odbijająca w T; T, potem pudło; T, potem kula odbijająca w słoik.

  Przy celowaniu w liczące się 2★ wypadło w 0–9 z 80 kontynuacji po każdym otwarciu.
- **Ręczne kontynuacje** (`runs/hand2star177.txt`, opóźnienie 5). Po 10 z 12 złych otwarć strzał z bandy (−0,19; 1,0; −0,3), P przy 180° (0,35; 1,85; 0,73) i T przy 270° dają 2★ w 4. Wyjątki:
  - kula odbijająca 1 w prawą część bandy (0,42; 1,0; −0,35) zahacza o słoik i spycha środkową puszkę obok bandy. Strzał z bandy zabiera wtedy tylko bliższą puszkę (24 z 24 celowań bandy), a najlepsza znaleziona kontynuacja to 1★ w 5;
  - kula odbijająca 1 w kolumnę P (−0,35; 1,3; −0,73) z opóźnieniem trafia w lewą krawędź słoika i rozrzuca puszki; strzał z bandy zabrał obie puszki w 1 z 12 celowań (2★ możliwe, ale wąskie).
- **Losowe trasy bez wymuszenia** (`runs/r177_co1.jsonl`, `runs/r177_co0.jsonl`): przy celowaniu w liczące się 0/200 × 3★ (38 × 1★, 11 × 2★, 151 porażek); przy celowaniu we wszystkie 0/200 × 3★ (3 × 1★, 1 × 2★, 196 porażek).
- **Solwer standardowy na 177** (`runs/solve177f/`).
  - Lite wiązka 1: FAIL, najlepiej 5/7.
  - Lite wiązka 2: FAIL, najlepiej 5/7.
  - Lite wiązka 3 (domyślna): PASS 3★ w 3, (0,19; 3,13; −0,35) → (−0,18; 0,98; −0,30) → (0,35; 1,93; 0,73). Najmniejsza wiązka, która wygrywa, to 3.
  - Lite wiązka 6: PASS w 3, (0,17; 2,78; −0,35) → (−0,18; 0,98; −0,30) → (0,35; 1,93; 0,73).
  - Real-scene, wiązka 6: PASS w 3, (0,17; 2,78; −0,35) → (−0,18; 0,98; −0,30) → (0,36; 2,03; 0,78).
- **Minimum** (`runs/solve37787/`, `runs/solve_min37787.txt`): fiks 37787 to ten sam układ z limitem 3★ ≤ 2. Solwer nie wygrywa z wiązką 1, 2, 3, 6 ani 16, najlepiej 5/7.

## Tryby, stabilność, kadr, odległość

- **Trasy w Lite, Full i Full z HUD** (`runs/m177A_*.json`, `m177W_*`, `m177X_*`, `runs/modes177A.txt`, `modes177W.txt`, `modes177X.txt`):
  - A (T (0,3; 3,38; −0,35), banda (−0,19; 1,05; −0,3), P (0,35; 1,85; 0,73)): 3★ w 3. Pierwsze kontakty p14, p04, p09.
  - W (kula odbijająca 1 w lewą część bandy (0,18; 1,0; −0,35), która zabiera słoik, banda (−0,19; 1,0; −0,3), P, T przy 270° (0,35; 3,38; 0,3)): 2★ w 4.
  - X (T, kula odbijająca 2 w P (−0,73; 1,85; 0,35), zwykła kula w schowaną alejkę przy 180° (0; 1,0; −0,46), która trafia w kolumnę P, zwykła kula w alejkę przy 270° (−0,33; 1,03; 0)): 2★ w 4.

  Pierwsze kontakty, zaliczenia na strzał i gwiazdki są takie same we wszystkich trybach. Full i Full z HUD są identyczne co do klatki. Na A i X Lite jest gotowy do strzału 2 w klatce 259, a Full w 182, więc późniejsze kontakty i zaliczenia przychodzą w Lite ok. 75 klatek później. Zaliczenia strzału 1 są w obu trybach te same (klatki 105–108 i 146). W jest identyczne co do klatki we wszystkich trybach.
- **Stabilność ścisła** (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab177_*.log`): PASS w obu oknach, 15 obiektów, 2,7 mm, 0,10°.
- **Kadr Mobile** (`runs/r177.jpg`). Z prawej wysoki słupek z granatowych odważników z tubą żelków i watą na górze; na dole widać róg odważnika obróconego o 45° (bandę). Z lewej niski słupek z odważnika i worka z piaskiem z kubłem popcornu i tubą żelków. Pośrodku słoik dżemu, za nim częściowo widoczne puszki orzeszków. Wszystkie siedem liczących się przedmiotów jest w kadrze.
- **Odległość** (`runs/dist177.txt`): 137 0,356, 94 0,358, 62 0,359, 102 0,361; brak dosłownych i lustrzanych kopii. Powyżej progu ~0,3 i celu 0,32. W świecie: 172 0,366, 171 0,369, 169 0,370, 166 0,373, 170 0,376, 163 0,377, 168 0,409, 176 0,413, 167 0,423, 175 0,460, 173 0,463, 165 0,508, 174 0,511, 164 0,535, 161 0,547, 162 0,589.
- **Powtórka wszystkich tras** z `tests/gameplay/solutions.json` (`runs/replay177_all.log`, `runs/replay177_all.json`): 177 poziomów, 810 strzałów, 0 błędów, 0 nieaktualnych hashy. Hash fizyki `a143328fb2b1068f` bez zmian. Hash poziomu 177 to `e6dea6af75ed4e3d`, wpisany ręcznie. `merge_solutions.py --stamp` zmienia kolejność kluczy we wpisach 141–144, więc jego wyniku nie użyto.

## Iteracja

Pierwsza wersja (fiks 37272: P z dwóch odważników, nad bandą cztery odważniki, alejka x 0) przeszła siatki, wymuszone trasy i powtórkę. Skan przesunięty o pół kroku znalazł jednak kule, które muskają górę P i trafiają w górę T. Przy 180° po otwarciu słoikiem albo pudłem i strzale z bandy plama ok. 5 × 5 cm (x 0,22–0,28, y 2,725–2,775) zabierała oba słupki w 10 z 35 celowań. To była druga trasa na 3★: słoik albo pudło, banda, oba słupki (`runs/old37272/pt_fine177_s3.txt`).

Warianty (`lab/c18.py`–`lab/c20.py`) sprawdzono skanem siatką 0,05 m nad słupkami przy 0°, 90° i 180° (`runs/pts_<fiks>.txt`; liczba strzałów zabierających oba słupki):

| Fiks | Zmiana | 0° / 90° / 180° | Uwagi |
| --- | --- | --- | --- |
| 37272 | pierwsza wersja | 0 / 9 / 2 | przy 180° także 1 × alejka i T |
| 37281 | P z jednego odważnika | 0 / 1 / 0 | przy 180° 1 × alejka i T |
| 37282 | nad bandą pięć odważników | 0 / 4 / 0 | |
| 37283 | P z jednego odważnika, nad bandą pięć | 0 / 0 / 0 | P przy 180° tylko 13/30: popcorn zostaje na stole |
| 37284 | P przesunięty w lewo (−0,55; −0,6) | 1 / 8 / 0 | przy 180° 1 × alejka i T |
| 37285 | P z jednego odważnika w (−0,5; −0,65) | 0 / 3 / 0 | przy 180° 1 × alejka i T |
| 37286 | nad bandą sześć odważników | — | wieża 4,18 m ponad limit 4,1 m |
| **37287** | P z odważnika i worka, nad bandą pięć | 0 / 0 / 0 | P przy 180° 21/30 (rdzeń 24/25) |
| 37291–37293 | 37287 z alejką przesuniętą o 0,03 / 0,05 / 0,07 m w lewo | 0 / 0 / 0 (37291) | patrz niżej |

Wybrano 37287. Przesunięcie alejki o 0,03 m w lewo (37291) usuwało wyjątek z kulą odbijającą 1 w prawą część bandy: kula już nie zahacza o słoik, a banda po takim otwarciu zabiera całą alejkę w 21 z 24 celowań. Za to kula odbijająca 1 w krawędź słoika częściej zbija całą alejkę przy 0° (ok. 14 ze 188 celowań z opóźnieniem 5 klatek, wobec 2 ze 188 na 37287). Takie zbicie daje 3★ (alejka, T przy 90°, P przy 180°), a w wymuszonych trasach kolumna P na 37291 dała 28/80 × 3★ (`runs/old37291/`). Zostawiono więc alejkę w x 0 i wyjątek z kulą w prawą część bandy (1★ w 5, bez porażki).

Wcześniejsze kroki:

- **Próby fizyki** (`lab/e1.py`–`lab/e3.py`, 37001–37040). Banda z odważnika obróconego o 45° (obrys AABB 0,283). Odbicie zabiera rząd tylko wtedy, gdy rząd stoi 0,1–0,3 m przed ścianą bandy. Alejka ze słoikiem z przodu: zwykła kula w słoik zabiera tylko słoik. Alejka z puszką z przodu jest zbijana w całości, więc słoik stoi z przodu.
- **c1–c3**. Dobór bandy i rzędu; przy 180° rząd był odsłonięty z prawej strony.
- **c4, c9**. Słupek P przy tylnej krawędzi chowa rząd przy 180°, ale przedmioty T spadały na P.
- **c5** (P w (−0,4; −0,7)) usunął spadanie przedmiotów T na P.
- **c6–c8, c11–c13**. Rozdzielenie wysokością i warianty górnych przedmiotów zmniejszyły sprzężenie P i T przy 90° i 270°.
- **c10**. Przesunięcie kolumny T nie chowa niskiego rzędu.
- **c14–c16** (37231–37266). Podstawa P z odważników podnosi odległość do ok. 0,34. 37265 miał alejkę bliżej bandy (0,11 / 0,46 / 0,81) i w różnych trybach różny pierwszy kontakt strzału z bandy (banda albo puszka w tej samej klatce).
- **c17** (37271–37274). Alejka odsunięta od bandy; 37272 to pierwsza wersja poziomu 177.

## Odtworzenie

Archiwum [receipts_177.tar.gz](boardwalk_level_177/receipts_177.tar.gz) (SHA-256 `708c41467ff3351ae4e584495619a1e4cdf82b6f57b146886e0171998ca93ccd`, 641 plików w `SHA256SUMS`, 1191 KB) zawiera:

- `NOTES.md`;
- skrypty laboratorium:
  - `lab/b176.py`, `lab/bld.sh` budują fiksy, receptury `lab/c*.py`, `lab/e*.py`;
  - `lab/minfix.py` tworzy fiksy z limitem o jeden niższym;
  - `lab/rt.py` sprawdza trasy z obrotem;
  - siatki `lab/gb2.py`, `lab/bat2.sh`, skany `lab/scan2.py` (standardowy), `lab/scan3.py` (przesunięty) i `lab/pts.py` z `lab/screen.sh` (siatka 0,05 m nad słupkami);
  - `lab/forced.sh`, `lab/runforced177.sh`, `lab/rnd.sh`, `lab/modes.sh`, `lab/m.sh`, `lab/stab.sh`, `lab/solveb.sh`, `lab/final177.sh`, `lab/dfast.py`, `lab/dfast.sh`;
- `tools/agent177/*.gd` (sonda z `PROBE_DELAY`, losowe trasy, pomiar trybów, hash, ślad);
- wybrane fiksy: 37272, 37283, 37287, 37291 i 37787;
- wyniki w `runs/` (rendery jako JPG, logi solwera skrócone do wierszy z wynikiem), wyniki pierwszej wersji w `runs/old37272/`, wersji 37291 w `runs/old37291/`.

```sh
lab/bld.sh lab/c19.py && python3 lab/minfix.py 500 37287   # fiksy 37286–37287 (37287 = poziom 177), 37787 = limit 3★ ≤ 2
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 177 177 /tmp/solve177
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 177 177
PROBE_DELAY=5 lab/screen.sh 177
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solutions_replay.gd -- all out=/tmp/replay_out.json
```
