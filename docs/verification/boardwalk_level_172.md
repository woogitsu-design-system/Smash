# Boardwalk Alleys 172 · Off the Post (fiks 21627)

Poziom 172 jest zwykłym poziomem. Kamień milowy z pięcioma grupami (5–6 strzałów solwera) nadal czeka na slot 173–179. Plan świata nie miał wiersza dla 172, więc poziom dodaje odmianę po 168–170 (obrotnica, zwykłe kule) i 171 (ciężkie kule): nie ma obrotnicy, a kule 1 i 4 są odbijające, jak na 166, z bandą u podstawy słupka i drugim słupkiem z przodu. Lista produktów i platforma są identyczne z fiksem 21627; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) w laboratorium na drzewie z 171 poziomami (`00ed9b5`, to samo drzewo co `1167f18`). Odległość liczono względem `00ed9b5` (poziomy 1–171). Żaden pomiar nie pochodzi z telefonu.

## Układ

Cel `count(6)`, 5 kul, 3★ ≤ 3, 2★ ≤ 4, `ball_sequence` {1: bounce, 4: bounce}. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

| Grupa | Przedmioty (liczące się) | Pozycja |
| --- | --- | --- |
| R, rząd (rząd ze 166 w lustrze) | `tin_can_red` p02, `jam_blue` p03, `tin_can_teal` p04 | (0,28; −0,08), (0,62; −0,18), (0,94; −0,08) |
| T, tylny słupek z bandą | `cotton_candy_tub` p14 (y 2,86) | (−0,25; −0,55) |
| P, przedni słupek | `soda_cup` p16 (y 3,24), `cotton_candy_tub` p17 (y 3,78) | (−0,75; 0,20), szczyt y ≈ 4,04 |

Nieliczące się: pod T dolny `iron_weight` obrócony o 45° (banda) i cztery `iron_weight` bez obrotu; pod P sześć `iron_weight` bez obrotu.

Tylko kula odbijająca zabiera cały rząd. Oba słupki spadają od każdej kuli. Jedyna trasa na 3★ to kula odbijająca w rząd (od bandy albo w lewy bok wewnętrznej puszki), potem P i T w dowolnej kolejności (3 strzały). Każde inne pierwsze celowanie zostawia rząd na kulę odbijającą 4, więc daje najwyżej 2★.

## Siatki celowań (`runs/c172.txt`, `runs/iv172.txt`, poziom 172)

| Siatka | Wynik |
| --- | --- |
| Kula odbijająca w prawą ścianę bandy (x −0,19…−0,11, y 0,95–1,09, płaszczyzna z −0,45; 25) | 25/25 cały rząd |
| Kula odbijająca, szersza siatka bandy (x −0,21…−0,01; 33) | 18 cały rząd, 7 jeden, 5 dwa, 3 nic |
| Zwykła kula w tę samą szerszą siatkę bandy (po pudle; 33) | 0 rzędu; 30 nic, 3 jedna puszka |
| Kula odbijająca w przedmioty rzędu (45) | 4 cały rząd (lewy bok wewnętrznej puszki), 23 jeden, 3 dwa, 15 nic |
| Zwykła kula, gęsta siatka w płaszczyźnie rzędu (x 0,05–1,10, y 0,90–1,22; 132) | 0 całego rzędu; 57 jeden, 31 dwa, 44 nic |
| Zwykła kula w kubek P po otwarciu w rząd (x −0,81…−0,69, y 3,20–3,44; 25) | 22 oba, 3 sam kubek |
| Zwykła kula w watę T po otwarciu w rząd (x −0,33…−0,17, y 2,78–2,94; 25) | 25/25 |
| Kula odbijająca w przedmioty P (18) | 10 oba, 8 jeden; 0 rzędu |
| Kula odbijająca w T (9) | 9/9; 0 rzędu |
| Zwykła kula w T po otwarciu w rząd, ±0,08 (6) | 6/6 |

## Złe otwarcia i solwer

- Wymuszone złe otwarcia (`runs/forced21627.txt`, `runs/f21627_*.jsonl`, fiks 21627 = poziom 172): 12 otwarć kulą odbijającą (kubek P, góra P, środek słupka P, wata T, środek słupka T, lewa ściana bandy, stół, pudło, dżem, zewnętrzna puszka, środek wewnętrznej puszki, nad rzędem) × 80 losowych kontynuacji × celowanie w liczące się / we wszystkie = 1920 tras, 0 × 3★. Losowe kontynuacje celują tylko w przedmioty, więc rzadko wysyłają kulę 4 w bandę: 2★ pojawiło się w 1–15 z 80 po pięciu otwarciach (kubek P 15, wata T 15, wewnętrzna puszka 7, zewnętrzna 5, dżem 1). Ręczne kontynuacje (`runs/hand2star21627.txt`: kubek P, wata T, kula odbijająca 4 w bandę) dały 2★ w 4 strzałach po wszystkich dwunastu otwarciach; po otwarciu w środek słupka P kula w P musi celować od y 3,4, a po otwarciu w środek wewnętrznej puszki (zabiera tylko ją) kula 4 w bandę zabiera dwa pozostałe przedmioty rzędu.
- Losowe trasy bez wymuszenia (`runs/r21627_co*.jsonl`): 4/200 × 3★ przy celowaniu w liczące się, wszystkie od kuli odbijającej w wewnętrzną puszkę, która zabrała cały rząd; 0/200 przy celowaniu we wszystkie.
- Solwer standardowy na 172 (`runs/solve172/`): Lite wiązka 1 PASS 3★ w 3 (0,20; 0,96; −0,08) → (−0,75; 3,62; 0,20) → (−0,26; 3,01; −0,55); wiązka 2 PASS w 3; wiązka 3 PASS w 3 (ta sama trasa co wiązka 1); wiązka 6 PASS w 3 (0,20; 0,96; −0,08) → (−0,75; 3,24; 0,20) → (−0,26; 3,01; −0,55); real-scene (wiązka 6) PASS w 3 (0,20; 0,96; −0,08) → (−0,75; 3,41; 0,20) → (−0,36; 2,86; −0,55). Każde rozwiązanie zaczyna od kuli odbijającej w lewy bok wewnętrznej puszki, która zabiera cały rząd. Solwer znajduje tę trasę już z wiązką 1, bo rząd daje trzy zaliczenia, a każda inna grupa jedno albo dwa. Fiks 21628 (ten sam układ z limitem 3★ ≤ 2): FAIL z wiązką 6 i 16, najlepiej 5/6, więc minimum to 3 strzały.

## Tryby, stabilność, kadr, odległość

- Trasy w Lite, Full i Full z HUD (`runs/m172*_*.json`, `runs/modes172.txt`): A (kula odbijająca w bandę, kubek P, wata T) 3★ w 3; W (kula odbijająca w kubek P, wata T, zwykła w dżem, kula odbijająca 4 w bandę) 2★ w 4; X (kula odbijająca w środek wewnętrznej puszki, kubek P, wata T, kula odbijająca 4 w bandę) 2★ w 4. Pierwsze kontakty, zaliczenia na strzał i gwiazdki są takie same we wszystkich trybach; Full i Full z HUD są identyczne co do klatki. Przesunięcia (waty spadają do morza): wata P na trasie W jest w Full zaliczona 7 klatek wcześniej (188 → 181), wata T 3–4 klatki wcześniej (A 361 → 357, W 310 → 307, X 345 → 342); pozostałe zaliczenia i kontakty różnią się najwyżej o 1 klatkę (np. A: p16 182 → 181, p17 240 → 241, kontakt strzału 3 262 → 263).
- Stabilność ścisła (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab172.txt`): PASS w obu oknach, 17 obiektów, 2,9 mm, 0,10°.
- Kadr Mobile (`runs/r172.jpg`): widać trzy przedmioty rzędu, bandę (odważnik obrócony o 45°) u podstawy tylnego słupka, watę na tylnym słupku oraz kubek i watę na przednim słupku.
- Odległość (`runs/dist172.json`): 102 0,350, 171 0,360, 119 0,365, 154 0,375, 169 0,380; brak dosłownych i lustrzanych kopii. W świecie: 161 0,586, 162 0,553, 163 0,426, 164 0,540, 165 0,534, 166 0,449, 167 0,406, 168 0,490, 169 0,380, 170 0,396, 171 0,360. Odległość dają dwa słupki z odważników, bez lodu.
- Powtórka wszystkich tras z `tests/gameplay/solutions.json` (`runs/replay_all.log`): 172 poziomy, 794 strzały, 0 błędów; hash fizyki `a143328fb2b1068f` bez zmian; hash poziomu 172 `b9d387c67d7c238e`.

## Odrzucone warianty

- Jeden słupek z bandą i alejka dwóch przedmiotów przy lewej krawędzi (20001–20006, przeglądy 20100–20799): odległość 0,24–0,31, najbliżej 170 i 171 (oba mają tylny słupek i alejkę). Na 20001 para na słupku spadała w całości od zwykłej kuli tylko w 3 z 12 celowań.
- Słupki z samych odważników obróconych o 45° (21606, 21611–21617): szczyt kołysał się o 15–42 mm i nie przechodził ścisłego okna; z obróconym tylko dolnym odważnikiem 2,9 mm (21621–21627).
- Banda przy z −0,45 albo −0,65 (21603, 21605): niska zwykła kula obok wewnętrznej puszki ślizgała się po ścianie bandy i zabierała rząd (1 ze 132 gęstych celowań). Przy z −0,55 (21601, 21602, 21606, 21627) ani razu.
- Słupek z workiem z piaskiem wewnątrz (21606, 7 elementów): ścisłe okno FAIL (21,5 mm).

## Odtworzenie

Archiwum [receipts_172.tar.gz](boardwalk_level_172/receipts_172.tar.gz) (SHA-256 `23f3c234075ce05fa1d722ea286a942110077bddf8227ae15ad36bd9092b05af`, 195 plików w `SHA256SUMS`, 520 KB) zawiera `NOTES.md`, skrypty laboratorium (`lab/bb.py` buduje fiksy z bandą, `lab/s1.py`–`lab/s4.py` przeglądy odległości, `lab/c1.py`–`lab/c4.py` receptury fiksów, siatki `bk.py` i `iv.py`, wymuszone trasy `runforced172.sh`, solwer `solveb.sh`), skrypty Godota z `tools/agent172/`, fiksy 20001, 21601–21607, 21611–21617, 21621–21628 oraz surowe wyniki w `runs/`.

```sh
lab/bld.sh lab/c4.py   # layout_tool.py build: fiksy 21627 i 21628
SOLVE_BEAM=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 172 172 /tmp/solve172
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 172 172
```
