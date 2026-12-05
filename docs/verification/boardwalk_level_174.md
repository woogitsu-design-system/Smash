# Boardwalk Alleys 174 · Four Stalls (fiks 31151)

Poziom 174 jest okrojonym kamieniem milowym świata. Próba 170 (pięć grup, 3★ w 5–6 strzałach solwera) się nie udała: lekkie przedmioty łączyły grupy, a jedyny układ z wynikiem 5 miał zepsute siatki ([próba 170](boardwalk_level_170.md)). Poziomy 171–173 pokazały, co działa: grupy rozdzielone słupkami z odważników albo wysokością i przyznana kula, której dobre użycie jest zarazem najlepszym zachłannym otwarciem. Poziom 174 ma cztery grupy i minimum cztery strzały solwera, a progi to 3★ ≤ 4 i 2★ ≤ 5. Łączy rząd przy tylnej krawędzi z kulą wybuchową ze 173 z trzema słupkami rozdzielonymi wysokością, jak na 171–172: wysoka wieża stoi za niskim słupkiem, a jej przedmioty są nad nim. Obrotnicę sprawdzono i odrzucono (sekcja „Odrzucone warianty”).

Lista produktów i platforma są identyczne z fiksem 31151; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) w laboratorium na drzewie ze 173 poziomami (`e3e7317`), a pomiary oznaczone „174” na drzewie roboczym z poziomem 174. Odległość liczono względem `e3e7317` (poziomy 1–173). Żaden pomiar nie pochodzi z telefonu.

## Układ

Cel `count(8)`, 6 kul, 3★ ≤ 4, 2★ ≤ 5, `ball_sequence` {1: burst, 5: burst}, bez obrotnicy. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

| Grupa | Przedmioty (liczące się) | Pozycja |
| --- | --- | --- |
| R, rząd przy tylnej krawędzi | `tin_can_red` p01, `cotton_candy_tub` p02, `cotton_candy_tub` p03 | (−0,45; −0,50), (0; −0,88), (0,45; −0,50) |
| P1, lewy słupek | `plush_box` p19 (y 2,13), `soda_cup` p21 (y 2,64) | (−0,75; 0,30) |
| P2, słupek słoika | `jam_blue` p15 (y 1,77) | (0,80; 0,30) |
| P3, wieża za P2 | `plush_box` p22 (y 2,91), `cotton_candy_tub` p23 (y 3,40) | (0,84; −0,15) |

Nieliczące się: `iron_weight` p04 obrócony o 90° przed środkową watą (0; −0,30); pod P1 pięć `sandbag` obróconych o 90°; pod P2 worek, odważnik, worek; pod P3 odważnik, worek, odważnik, worek, odważnik, odważnik.

Tylko kula wybuchowa zabiera cały rząd. Słupki stoją poza zasięgiem wybuchu na stole i spadają od zwykłej kuli, każdy od jednej. Jedyna trasa na 3★ to kula wybuchowa w rząd, potem trzy słupki w dowolnej kolejności (4 strzały). Każde inne otwarcie zostawia rząd na kulę wybuchową 5 i daje najwyżej 2★.

## Siatki celowań (`runs/tb174.txt`, `runs/iv174.txt`, poziom 174)

| Siatka | Wynik |
| --- | --- |
| Kula wybuchowa w przednią ścianę odważnika (x −0,10…0,10, y 1,00–1,12, z −0,17; 25) | 25/25 cały rząd |
| Kula wybuchowa w środkową watę (x −0,08…0,08, y 1,00–1,30; 25) | 25/25 cały rząd |
| Kula wybuchowa w prawą watę (x 0,37…0,53, y 1,00–1,30; 25) | 20 cały rząd, 3 dwa przedmioty, 2 jeden przedmiot i słoik |
| Kula wybuchowa w puszkę (x −0,53…−0,37, y 0,90–1,06; 25) | 12 cały rząd, 8 jeden przedmiot, 5 nic |
| Kula wybuchowa, siatka odważnika z niskimi celowaniami (20) | 15 cały rząd, 4 nic, 1 jeden przedmiot |
| Zwykła kula, gęsta siatka w płaszczyźnie rzędu (x −0,65…0,65, y 0,90–1,30; 162) | 0 całego rzędu; 79 jeden, 4 dwa, 79 nic |
| Zwykła kula w przedmioty rzędu (45) | 0 całego rzędu; 25 jeden, 20 nic |
| Zwykła kula w lewego pluszaka po rzędzie (x −0,87…−0,63, y 2,10–2,42; 25) | 24 cały P1, 1 sam pluszak |
| Zwykła kula w górną połowę słoika po rzędzie (x 0,68…0,92, y 1,80–1,98; 25) | 25/25 słoik |
| Zwykła kula w słoik na całej wysokości (y 1,62–1,98; 35) | 20 słoik, 15 nic (celowania poniżej y 1,80 trafiają w worek) |
| Zwykła kula w pluszaka wieży po rzędzie (x 0,72…0,96, y 2,80–3,05; 25) | 25/25 cała P3 |
| Zwykła kula w watę wieży po rzędzie (y 3,25–3,55; 25) | 14 cała P3, 11 sama wata |
| Kula wybuchowa w przedmioty słupków (45) | 15 P3, 12 P1, 7 P2, 9 jeden przedmiot, 2 nic; 0 rzędu, 0 dwóch słupków |

Żadne celowanie w słupek po otwarciu w rząd nie zabrało innej grupy.

## Złe otwarcia i solwer

- Wymuszone złe otwarcia (`runs/forced31151.txt`, `runs/f31151_*.jsonl`, fiks 31151 = poziom 174): 12 otwarć kulą wybuchową (pluszak, kubek i środek P1, słoik, środek P2, pluszak, wata i środek P3, stół z przodu, stół między słupkami, nad rzędem, pudło) × 80 losowych kontynuacji × celowanie w liczące się / we wszystkie = 1920 tras, 0 × 3★. Przy celowaniu w liczące się 2★ pojawiło się w 1–24 z 80 po każdym otwarciu; przy celowaniu we wszystkie w 0–1 z 80. Ręczne kontynuacje (`runs/hand2star174.txt`: trzy słupki, zwykła kula w puszkę, kula wybuchowa 5 w odważnik) dały 2★ w 5 strzałach po wszystkich dwunastu otwarciach. Wybuch w środek wieży zrzuca słoik z P2, co nie skraca trasy, bo rząd i tak czeka na kulę 5.
- Ekran przecieków na kandydatach (`runs/leak*.txt`, 10 otwarć × 80 przy celowaniu w liczące się): 0 × 3★ na 25204, 25308, 25372, 25389, 25509, 31041, 31061 i 31151; 25350 dał 10 × 3★ po wybuchu w środek tylnego słupka i odpadł.
- Losowe trasy bez wymuszenia (`runs/r174_co*.jsonl`): 6/200 × 3★ przy celowaniu w liczące się, wszystkie od kuli wybuchowej w przedmiot rzędu, która zabrała cały rząd; 0/200 przy celowaniu we wszystkie.
- Solwer standardowy na 174 (`runs/solve_s174*.txt`): Lite wiązka 1 FAIL (najlepiej 7/8); wiązka 2 i 3 PASS 3★ w 4 (0,45; 1,22; −0,50) → (−0,75; 2,13; 0,30) → (0,95; 3,40; −0,15) → (0,84; 1,77; 0,37); wiązka 6 PASS w 4 (0,45; 1,22; −0,50) → (−0,75; 2,47; 0,30) → (0,95; 3,40; −0,15) → (0,84; 1,85; −0,15); real-scene (wiązka 6) PASS w 4 (0,45; 1,22; −0,50) → (−0,75; 2,27; 0,30) → (0,84; 3,24; −0,15) → (0,84; 2,25; −0,15). Solwer potrzebuje wiązki 2. Każde rozwiązanie zaczyna od kuli wybuchowej w prawą watę rzędu. Fiks 31152 (ten sam układ z limitem 3★ ≤ 3, `runs/solve_c6*.txt`): FAIL z wiązką 1 (najlepiej 6/8) oraz 2, 3, 6 i 16 (najlepiej 7/8), więc minimum to 4 strzały, a każda grupa wymaga własnego strzału.

## Tryby, stabilność, kadr, odległość

- Trasy w Lite, Full i Full z HUD (`runs/m174*_*.json`): A (kula wybuchowa w odważnik, P1, P3, słoik) 3★ w 4; W (kula wybuchowa w słoik, P1, P3, zwykła w puszkę, kula wybuchowa 5 w odważnik) 2★ w 5; X (kula wybuchowa w pluszaka wieży, P1, słoik, puszka, kula wybuchowa 5 w odważnik) 2★ w 5. Pierwsze kontakty, zaliczenia na strzał i gwiazdki są takie same we wszystkich trybach; Full i Full z HUD są identyczne co do klatki. Przesunięcia (przedmioty spadają do morza): na trasie A pluszak wieży jest w Full zaliczony 44 klatki wcześniej (398 → 354), gra jest gotowa do strzału 4 o 41 klatek wcześniej (403 → 362), słoik jest zaliczony 41 klatek wcześniej (415 → 374), kubek P1 i wata wieży 7 klatek później, a stan zwycięstwa zapada 82 klatki później (485 → 567); na trasie W pluszak P1 jest zaliczony 37 klatek wcześniej (212 → 175), pluszak wieży 53 klatki wcześniej (399 → 346), a strzał 4 i wszystko po nim o 50 klatek wcześniej (zwycięstwo 545 → 505); na trasie X przedmioty wieży są zaliczone 8 klatek wcześniej, pluszak P1 40 klatek wcześniej (335 → 295), a dalsze zdarzenia 2–3 klatki później (zwycięstwo 596 → 609). Rząd ze strzału 1 trasy A jest zaliczany w tych samych klatkach (78, 85, 99).
- Stabilność ścisła (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab174.txt`, `runs/stab174_*.log`): PASS w obu oknach, 23 obiekty, 1,9 mm, 0,07°.
- Kadr Mobile (`runs/r174.jpg`): z tyłu puszka, wata nad granatowym odważnikiem i druga wata; z lewej słupek z worków z pudełkiem z pluszakiem i kubkiem; z prawej słoik dżemu na niskim słupku przed dolnymi odważnikami wieży, a na szczycie wieży pudełko z pluszakiem i wata. Widać wszystkie osiem liczących się przedmiotów. Licznik pokazuje 0/8, a licznik kul ikonę kuli wybuchowej i 6.
- Odległość (`runs/dist174.json`): 173 0,340, 168 0,355, 64 0,382, 166 0,401, 66 0,414; brak dosłownych i lustrzanych kopii. W świecie: 161 0,529, 162 0,517, 163 0,420, 164 0,480, 165 0,476, 166 0,401, 167 0,418, 168 0,355, 169 0,424, 170 0,453, 171 0,433, 172 0,478, 173 0,340. Odległość dają słupek z worków i wieża, bez lodu.
- Powtórka wszystkich tras z `tests/gameplay/solutions.json` (`runs/replay_all.log`, `runs/replay_out.json`): 174 poziomy, 801 strzałów, 0 błędów; hash fizyki `a143328fb2b1068f` bez zmian; hash poziomu 174 `6ef0de8c2a0b0453`.

## Przebieg i odrzucone warianty

- **Słupki na pozycjach ze 173** (24001–24004, `lab/c1.py`): odległość do 173 tylko 0,07–0,15.
- **Przegląd 1** (24100–24399, `lab/sw1.py`): trzy słupki w dziesięciu miejscach, w tym pośrodku z przodu. Odległość do 0,43, ale słupki pośrodku z przodu zasłaniały przedmioty rzędu w kadrze (`runs/r24288.jpg`, `runs/r24222.jpg`). Solwer (wiązka 3) wygrywał w 2–3 strzałach albo od słupka na części fiksów, bo zwykła kula brała wtedy rząd.
- **Obrotnica 90°** (25107–25362 w `lab/c2.py`, 29204–29509 w `lab/cmin.py`, 31043): po obrocie dwa słupki stają w jednej linii. Na 7 z 11 wariantów solwer wygrał w 3 strzałach (`runs/solve_c2.txt`, `runs/solve_turn4.txt`, `runs/solve_c5turn.txt`). 25288, 29372 i 29389 utrzymały 4 strzały, ale ich układy bazowe miały słupek zasłaniający rząd albo wieże z 7–8 warstw, a wersja ze stabilną wieżą (31043) spadła do 3 strzałów. Obrotnicę odrzucono.
- **Przegląd 3** (24800–25199, `lab/sw3.py`): wieża z tyłu po tej samej stronie co przedni słupek. Często jeden strzał zabierał obie grupy (3 strzały). 25139 i 25178 trzymały 4 strzały, ale worek jako wyzwalacz przed rzędem był słaby (25139: 10/20 wybuchów zabrało rząd), a wybuch w przedmioty słupka zabrał na 25178 dwa słupki w 3 z 36 celowań.
- **Przegląd 4** (25200–25599, `lab/sw4.py`): rozstaw rzędu ze 173 (x ±0,45–0,50) i żelazny wyzwalacz. Sześć fiksów trzymało 4 strzały (`runs/solve_sw4top.txt`), pięć bez przecieków. 25389 (najdalszy, 0,36) miał wieżę z ośmiu warstw: ścisłe okno 14,1 mm, FAIL.
- **Stabilizacja wieży** (`lab/c4.py`, `lab/c5.py`): wieża z 7 odważników 9,6 mm i ponad dozwoloną wysokością, z 6 odważników 7,6 mm, z sześciu warstw odważników i worków 1,8 mm. Ze słoikiem na pięciu warstwach (y ≈ 2,35) przed wieżą z 6 lub 7 warstw (31021, 31031) jeden strzał w wieżę zabierał obie grupy, a z niskim słupkiem słoika przed wieżą z 7 warstw (31051) niski strzał w słoik zrzucał też wieżę; solwer wygrał w 3 na wszystkich trzech. Niski słupek słoika (trzy warstwy) przed wieżą z sześciu warstw (31041) trzymał 4 strzały, 1,9 mm i 0 przecieków.
- **Lewy słupek** (`lab/c6.py`): na 31041 pluszak z kubkiem na czterech workach spadał razem w 14 z 30 celowań. Pięć worków (31151) dało 24/25; odległość spadła z 0,348 do 0,340.

## Odtworzenie

Archiwum [receipts_174.tar.gz](boardwalk_level_174/receipts_174.tar.gz) (SHA-256 `7d1e0e7430976b817096e865804d63ad722ee4ab75beb225669ac29b4c9f0b71`, 194 plików w `SHA256SUMS`, 838 KB) zawiera `NOTES.md`, skrypty laboratorium (`lab/b174.py` buduje fiksy, receptury `lab/c1.py`–`lab/c6.py` i `lab/cmin.py`, przeglądy `lab/sw1.py`–`lab/sw4.py`, siatki `tb.py` i `iv.py`, ekran przecieków `leak.py`, ręczne kontynuacje `hand174.py`, wymuszone trasy `runforced174.sh`, solwer `solvemany.sh`), skrypty Godota z `tools/agent174/`, wybrane fiksy oraz surowe wyniki w `runs/` (kadry jako JPG).

```sh
lab/bld.sh lab/c6.py   # layout_tool.py build: fiksy 31101–31161 (31151 = poziom 174, 31152 = limit 3★ ≤ 3)
lab/solvemany.sh 2 check 174 31152
SOLVE_BEAM=2 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 174 174 /tmp/solve174
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 174 174
```
