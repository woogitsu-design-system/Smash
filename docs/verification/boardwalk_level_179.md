# Boardwalk Alleys 179 · Heavy, Then Burst (fiks 41263)

Poziom 179 jest ostatnim zwykłym poziomem przed finałem 180: trzy grupy, minimum trzy strzały solwera, progi 3★ ≤ 3 i 2★ ≤ 4 przy pięciu kulach, bez obrotnicy. Pierwszy raz w Boardwalk Alleys (i pierwszy raz od 100) poziom przyznaje dwa różne rodzaje kul specjalnych: kula 1 jest ciężka, kula 2 wybuchowa, kula 4 znowu ciężka. Każda kula specjalna ma dokładnie jedną grupę, w której się opłaca; trzecia grupa spada od zwykłej kuli.

Lista produktów i platforma są identyczne z fiksem 41263; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) przez `tools/sandbox.sh`. Pomiary laboratoryjne powstały na drzewie ze 178 poziomami (`7c68063`; rundy e1–c7 na `1811b13` z tą samą zawartością poziomów 1–177), a pomiary oznaczone „179” na drzewie roboczym z poziomem 179. Odległość liczono względem `7c68063`.

## Układ

Cel `count(6)`, 5 kul, 3★ ≤ 3, 2★ ≤ 4, kule 1 i 4 ciężkie, kula 2 wybuchowa. Nie ma obrotnicy ani chronionego przedmiotu. 20 obiektów.

| Grupa | Przedmioty | Pozycja |
| --- | --- | --- |
| A, ciężarek na stole z prawej | liczący się `iron_weight` p01, za nim stykający się `jam_orange` p02 | (0,6; −0,3), (0,6; −0,66) |
| B, półka na dwóch słupkach z lewej | `jam_blue` p16 (y 2,13) na słupku z worka, odważnika, worka i odważnika (obrócone o 90°); `tin_can_teal` p14 (y 1,76) na niższym słupku z worka, odważnika i worka (90°) | (−0,33; −0,5), (−0,8; −0,15) |
| C, wysoki słupek z tyłu | `gummy_tub` p19 (y 3,13), `jam_red` p20 (y 3,47) na sześciu odważnikach | (0,08; −0,82) |

Nieliczący się: odważniki i worki w słupkach oraz worek z piaskiem z przodu (−0,3; 0,55).

Mechanika (zmierzona w rundach e1–e10):

- Zwykła kula nie rusza odważnika 6 kg. Ciężka kula (3 × masa, odbicie 0,1) spycha liczący się odważnik i słoik razem tylko wtedy, gdy słoik dotyka odważnika (odstęp 3–9/20, styk 18/20).
- Kula wybuchowa (promień 1,15, impuls 2,6 × (1 − d/r), uniesienie 0,35) pcha od punktu pierwszego kontaktu i ignoruje ściany. Partner musi leżeć między kontaktem a krawędzią. Na wysokości stołu promień wybuchu obejmuje pół stołu, więc grupa wybuchowa stoi wyżej, na półce.
- Grupy rozdziela wysokość: A na stole, B na półce (y 1,8–2,1), C na szczycie wysokiego słupka (y 3,1–3,5).

## Opóźnienie strzału

Sonda (`tools/agent179/probe.gd`) i solwer strzelają w pierwszej klatce gotowości stołu; losowe trasy i gracz strzelają później. Ryzykowne siatki (skan 0,05 m, trasy ręczne) liczono z `PROBE_DELAY=5`.

## Siatki celowań (`runs/bat_41263.txt`, `lab/bat179.sh`)

| Siatka | Wynik |
| --- | --- |
| Ciężka kula 1 w odważnik A (25) | 22 cały A, 3 sam słoik |
| Ciężka kula 1 w słoik A nad odważnikiem (20) | 19 cały A, 1 sam słoik |
| Ciężka kula 1 w C (25) | 25 cały C |
| Ciężka kula 1 w niebieski słoik / w puszkę (20 / 20) | 20 sam słoik / 20 sama puszka |
| Kula wybuchowa 2 w niebieski słoik po A (20) | 20 cała B |
| Kula wybuchowa 2 w puszkę po A (20) | 20 sama puszka |
| Kula wybuchowa 2 w C po A (20) | 20 cały C |
| Zwykła kula 3 w C (25) / w górę C (25) | 23 cały C, 2 nic / 13 cały C, 12 czerwony słoik |
| Zwykła kula 3 w niebieski słoik / w puszkę (20 / 20) | 15 sam słoik, 5 nic / 15 sama puszka, 5 nic |
| Zwykła kula 3 w A (20) | 14 nic, 6 sam słoik |
| Kula wybuchowa 2 w niebieski słoik po pudle (20) | 20 cała B |
| Kula wybuchowa 2 w A po pudle (20) | 17 sam słoik, 3 nic |
| Ciężka kula 4 w A (20) | 18 cały A, 2 sam słoik (po ostatnim strzale) |

Gęste skany boczne (`runs/scan_41263.txt`; x −1,1…1,1 co 0,1, y 0,85…3,25 co 0,15, 391 celowań na strzał 1–4, kolejne strzały po pudłach) i skany przesunięte o pół kroku (`runs/scanoff_41263.txt`; OX 0,05, OY 0,075) nie znalazły strzału, który zabrałby dwie całe grupy. Skan siatką 0,05 m z opóźnieniem 5 klatek (`runs/pts5_41263_s1.txt`–`s3.txt`, `lab/scan8.py`, 1763 celowania na strzał 1–3) i niski skan stołu przy strzale 1 (`runs/pts5lo_41263_s1.txt`, 656 celowań) też nie. Wyniki z trzema zaliczeniami lub więcej:

- ciężka kula 1: niebieski słoik i cały C w 7 z 1763 celowań (kula odbija się od słoika w kolumnę C, okolice (−0,15…−0,05; 2,2–2,3)), cała B w 8 z 1763, niebieski słoik i czerwony słoik C w 2, słoik A i cały C w 1;
- kula wybuchowa 2: niebieski słoik i cały C w 1 z 1763 (0,15; 2,3);
- zwykła kula 3: 0 celowań zabiera całą B (warianty c1–c6 miały 7–13 takich „strzałów w szczelinę”).

## Złe otwarcia i solwer

- **Wymuszone złe otwarcia** (`runs/forced41263.txt`, `runs/f41263_*.jsonl`, `lab/runforced179.sh`). Każdy prefiks × 80 losowych kontynuacji × celowanie w liczące się (1) albo we wszystkie (0).
  - Dziewięć złych otwarć ciężką kulą 1: dolna i górna część C (`hCl`, `hCh`), niebieski słoik (`hBj`), puszka (`hBt`), pudło (`hmiss`), stół (`htable`), kolumna C (`hCcol`), kolumna B (`hBcol`), worek z przodu (`hbag`). 1440 tras, 0 × 3★. Przy celowaniu w liczące się 2★ wypadło w 2–18 z 80.
  - Sześć zmarnowanych kul wybuchowych 2 po A: C (`bC`), góra C (`bCh`), puszka (`bt`), pudło (`bmiss`), stół (`btable`), kolumna B (`bBcol`). 960 tras, 0 × 3★.
  - Wyjątek: kula wybuchowa 2 w kolumnę C pod przedmiotami (`bCcol`, (0,08; 1,6–2,0; −0,82)) nie jest zmarnowana. Wybuch sięga przez kolumnę do niebieskiego słoika i puszki i zabiera całą B (szczyt C zostaje). Kontynuacje dały 61/80 × 3★ przy celowaniu w liczące się i 4/80 przy celowaniu we wszystkie. To druga droga na 3★ tą samą kolejnością kul (ciężka w A, wybuchowa w B, zwykła w C), a nie ucieczka od gwiazdki.
- **Ręczne kontynuacje** (`runs/hand179.txt`, `lab/hand179.sh`, opóźnienie 5).
  - Po każdym z siedmiu złych otwarć ciężką kulą 1, które nie biorą przedmiotu B (C nisko i wysoko, pudło, stół, kolumna C, kolumna B, worek z przodu): kula wybuchowa 2 w niebieski słoik, zwykła kula w C, ciężka kula 4 w A dają 2★ w 4.
  - Po ciężkiej kuli 1 w niebieski słoik albo w puszkę: kula wybuchowa 2 w drugi przedmiot B, C, ciężka kula 4 w A dają 2★ w 4.
  - Po kuli wybuchowej 2 wydanej na C, górę C albo puszkę: zwykłe kule w pozostałe przedmioty B dają 2★ w 4.
  - Po kuli wybuchowej 2 w nic: 1★ w 5 (A, C, niebieski słoik, puszka).
- **Losowe trasy bez wymuszenia** (`runs/r179_co1a.jsonl`, `r179_co1b.jsonl`, `r179_co0a.jsonl`, `r179_co0b.jsonl`): przy celowaniu w liczące się 9/200 × 3★, wszystkie zamierzoną trasą (A, B, C), oraz 60 × 2★, 36 × 1★, 95 porażek; przy celowaniu we wszystkie 1/200 × 3★ (zamierzona trasa), 2 × 2★, 2 × 1★, 195 porażek.
- **Solwer standardowy** (`runs/solve41263/`, `runs/solve_41263.txt`, `runs/solve179/`, `runs/solve179_b2.txt`).
  - Lite wiązka 1: FAIL, najlepiej 5/6. Zachłanny pierwszy krok wybiera ciężką kulę w (−0,1; 2,2), która zabiera niebieski słoik i cały C (3 zaliczenia), i potem A i puszka nie mieszczą się w dwóch strzałach.
  - Lite wiązka 2: PASS 3★ w 3, (0,73; 0,98; −0,30) → (−0,23; 2,13; −0,50) → (0,03; 3,46; −0,91). Najmniejsza wiązka, która wygrywa, to 2. Ten sam wynik na poziomie 179.
  - Lite wiązka 3 (domyślna): PASS w 3, (0,60; 1,09; −0,30) → (−0,23; 2,13; −0,50) → (0,08; 3,23; −0,82). Ten sam wynik na poziomie 179.
  - Lite wiązka 6: PASS w 3, (0,60; 1,09; −0,30) → (−0,23; 2,13; −0,50) → (0,08; 3,13; −0,82).
  - Real-scene, wiązka 6: PASS w 3, (0,71; 0,97; −0,66) → (−0,23; 2,13; −0,50) → (0,00; 3,46; −0,88).

  Każda wygrana idzie zamierzoną trasą: ciężka w A, wybuchowa w niebieski słoik, zwykła w C.
- **Minimum** (`runs/solve41763/`, `runs/solvemin_41263.txt`): fiks 41763 to ten sam układ z limitem 3★ ≤ 2. Solwer nie wygrywa z wiązką 1, 2, 3, 6 ani 16, najlepiej 4/6.

## Tryby, stabilność, kadr, odległość

- **Trasy w Lite, Full i Full z HUD** (`runs/m41263A2_*`, `m41263W2_*`, `m41263X_*`, `runs/modes179A2.txt`, `modes179W2.txt`, `modes179X.txt`):
  - A2 (ciężka w A (0,6; 1,0; −0,3), wybuchowa w niebieski słoik (−0,33; 2,2; −0,5), C (0,08; 3,13; −0,82)): 3★ w 3. Pierwsze kontakty p01, p16, p19.
  - W2 (ciężka w C, wybuchowa w niebieski słoik, pudło, ciężka 4 w A): 2★ w 4.
  - X (ciężka w A, wybuchowa w C, niebieski słoik, puszka): 2★ w 4.

  Pierwsze kontakty, zaliczenia na strzał i gwiazdki są takie same we wszystkich trybach. Full i Full z HUD są identyczne co do klatki; Lite przychodzi 3–13 klatek później. Uwaga: pierwsza wersja trasy A z celowaniem wybuchowej kuli w dolną krawędź słoika (y 2,13) dała w Full z HUD pierwszy kontakt p13 (odważnik pod słoikiem) zamiast p16 (`runs/modes179A.txt`). Zapisana trasa celuje w y 2,2.
- **Stabilność ścisła** (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab179.txt`, `runs/stab41263_*.log`): PASS w obu oknach, 20 obiektów, poziomo 2,2 mm, pionowo 1,5 mm, 0,08° (największe przesunięcie w laboratorium 2,68 mm).
- **Kadr Mobile** (`runs/r179.jpg`, 540 × 960; zbliżenie `runs/r179_crop.png`). Widać wszystkie sześć liczących się. Z lewej dwa słupki z worków i granatowych odważników: na wyższym niebieski słoik, na niższym turkusowa puszka. Pośrodku z tyłu wysoki słupek z sześciu odważników z tubą żelków i czerwonym słoikiem. Z prawej na stole liczący się odważnik; nad nim wystaje kraciasta pokrywka pomarańczowego słoika. Liczący się odważnik wygląda tak samo jak odważniki w słupkach.
- **Odległość** (`runs/dist179_final.json`, `runs/dist179.txt`): 82 0,304, 166 0,305, 177 0,315, 94 0,325, 171 0,330; brak dosłownych i lustrzanych kopii. Powyżej progu ~0,3, poniżej celu 0,32. W świecie: 166 0,305, 177 0,315, 171 0,330, 172 0,341, 178 0,352, 170 0,359, 176 0,366, 167 0,382, 169 0,385, 168 0,397, 163 0,398, 175 0,406, 174 0,433, 164 0,447, 173 0,473, 165 0,517, 162 0,579, 161 0,608.
- **Powtórka wszystkich tras** z `tests/gameplay/solutions.json` (`runs/replay179_all.log`, `runs/replay179_all.json`): 179 poziomów, 816 strzałów, 0 błędów, 0 nieaktualnych hashy. Hash fizyki `a143328fb2b1068f` bez zmian. Hash poziomu 179 to `23bab011519411e1`, wpisany ręcznie. `merge_solutions.py --stamp` zmienia kolejność kluczy we wpisach 141–144, więc go nie użyto.

## Iteracja

Pomysł: dwie różne kule specjalne, każda z jedną grupą, w której się opłaca. Ciężka kula potrzebuje czegoś, czego zwykła kula nie ruszy (liczący się odważnik), a kula wybuchowa pary, której zwykła kula nie zabierze w całości. Receptury `lab/e1.py`–`lab/e13.py`, `lab/c1.py`–`lab/c7.py`, `lab/d1.py`–`lab/d6.py`, grupy `lab/g179.py`, siatki `lab/gb8.py`, `lab/bat179.sh`, skany `lab/scan8.py`, zestaw `lab/suite179.sh`.

| Runda | Fiksy | Zmiana | Wynik |
| --- | --- | --- | --- |
| e1 | 41001–41009 | odważnik ze słoikiem za nim, para B na stole | ciężka w A 18–19/20; zwykła kula w przedni słoik B zabierała całą B (10/20) |
| e2–e3 | 41011–41026 | para B obok siebie przy tylnej krawędzi, za odważnikiem | wybuch pchał wzdłuż krawędzi (cała B 6–16/20); odważnik A za daleko od krawędzi nie spadał |
| e4–e5 | 41031–41046 | słoik schowany za nieliczącym się odważnikiem | wybuch zabiera partnera tylko, gdy się stykają |
| e6–e8 | 41051–41076 | para B w osi, lekki rząd za odważnikiem, inne kolejności kul | grupy na wysokości stołu sprzęgały się: promień wybuchu 1,15 ≈ promień stołu; porzucono B na stole |
| e9 | 41081–41086 | B jako półka na dwóch słupkach, C wysoki słupek | dobra separacja; ciężka w A słaba (6–7/20) |
| e10 | 41091–41099 | słoik A dotyka odważnika | ciężka w A 18/20 (z odstępem 3–9/20) |
| e11 | 41101–41106 | kolumna C bliżej A | kolumna C w x −0,2 zasłaniała drogę odważnika (3/20) |
| e12–e13 | 41111–41136 | szersza półka, słupki z worków i odważników | wybuch w wewnętrzny słoik B 20/20; zwykła kula w B całość 1–3/20 |
| d1–d4 | 41141–41180 | lustro, dodatkowe przedmioty z przodu | lustro i worek z przodu: odległość 0,321 |
| c1 | 41201–41204 | lustrzany e12 z workiem z przodu | solwer b2–b6 zamierzoną trasą; b1 FAIL (ciężka w słoik B i C); „strzał w szczelinę” zwykłą kulą 10/1763 |
| c2–c3 | 41211–41224 | C dalej, szersza półka | zwykła kula ślizgała się po wewnętrznym boku puszki w słoik (cała B); b1 wygrywał złą trasą |
| c4–c5 | 41231–41249 | B w jednej linii (przód i tył) | strzał w szczelinę 7/441, solwer b1–b3 FAIL |
| c6 | 41251–41256 | cięższy zewnętrzny przedmiot | strzał w szczelinę bez zmian (11–13/357) |
| **c7** | 41261–41266 | zewnętrzny przedmiot o jeden blok niżej; puszka (41263) | strzał w szczelinę 0/441; kula trafia kolumnę pod słoikiem |
| d5–d6 | 41271–41290 | poprawki odległości | najlepiej 0,314, ale drugi worek z przodu zasłaniał drogę ciężkiej kuli do A |

Wybrano 41263. Wyniki wcześniejszych rund są w `runs/` (`*_41201.txt`, `bat_<fiks>.txt`, `pts5_<fiks>_s*.txt`, `solve<fiks>/`).

## Odtworzenie

Archiwum [receipts_179.tar.gz](boardwalk_level_179/receipts_179.tar.gz) (SHA-256 `c00ada03560041990f5a117b6cdef309d109c6fa256af32d9c843c268976ca91`, 342 plików w `SHA256SUMS`, 344 KB) zawiera:

- `NOTES.md`;
- skrypty laboratorium: `lab/bld.sh` (fiksy z receptur), `lab/minfix.py` (limit o jeden niższy), `lab/g179.py`, `lab/gb8.py`, `lab/bat179.sh`, `lab/rt8.py`, `lab/scan8.py`, `lab/runforced179.sh`, `lab/forced.sh`, `lab/rnd.sh`, `lab/hand179.sh`, `lab/modes.sh`, `lab/m.sh`, `lab/stab.sh`, `lab/solveb.sh`, `lab/suite179.sh`, `lab/distance.py`, `lab/dist.sh`, receptury `lab/e*.py`, `lab/c*.py`, `lab/d*.py`;
- `tools/agent179/*.gd` (sonda z `PROBE_DELAY`, losowe trasy, pomiar trybów, hash, ślad);
- wybrane fiksy: 41111, 41201, 41241, 41263 i 41763;
- wyniki w `runs/` (rendery jako JPG, logi solwera skrócone do wierszy z wynikiem).

```sh
lab/bld.sh lab/c7.py && python3 lab/minfix.py 500 41263   # 41263 = poziom 179, 41763 = limit 3★ ≤ 2
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 179 179 /tmp/solve179
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 179 179
lab/suite179.sh 41263
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solutions_replay.gd -- all out=/tmp/replay_out.json
```
