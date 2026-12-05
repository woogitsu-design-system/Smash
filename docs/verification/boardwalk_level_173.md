# Boardwalk Alleys 173 · Back Row Blast (fiks 22502)

Poziom 173 jest zwykłym poziomem. Kamień milowy z pięcioma grupami (5–6 strzałów solwera) nadal czeka na slot 174–179. Plan świata nie miał wiersza dla 173, więc poziom dodaje odmianę po 168–170 (obrotnica, zwykłe kule), 171 (ciężkie kule) i 172 (kule odbijające): nie ma obrotnicy, a kule 1 i 4 są wybuchowe, pierwszy raz od 167. Na 167 celem wybuchu była półka nad stołem; tu jest nim rząd na stole przy tylnej krawędzi, a pozostałe grupy stoją wysoko na słupkach z odważników. Lista produktów i platforma są identyczne z fiksem 22502; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) w laboratorium na drzewie z 172 poziomami (`484aafa`), a pomiary oznaczone „173” na drzewie roboczym z poziomem 173. Odległość liczono względem `484aafa` (poziomy 1–172). Żaden pomiar nie pochodzi z telefonu.

## Układ

Cel `count(6)`, 5 kul, 3★ ≤ 3, 2★ ≤ 4, `ball_sequence` {1: burst, 4: burst}. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

| Grupa | Przedmioty (liczące się) | Pozycja |
| --- | --- | --- |
| R, rząd przy tylnej krawędzi | `cotton_candy_tub` p01, `popcorn_bucket` p02, `tin_can_teal` p03 | (−0,45; −0,50), (0; −0,88), (0,45; −0,50) |
| P2, prawy słupek | `plush_box` p13 (y 2,47), `cotton_candy_tub` p15 (y 2,96) | (0,80; 0,30) |
| P1, lewy słupek | `orange_jar` p16 (y 2,85) | (−0,80; 0,20) |

Nieliczące się: `iron_weight` p04 obrócony o 90° przed popcornem (0; −0,35); pod P2 cztery `iron_weight`, pod P1 pięć `iron_weight`, wszystkie bez obrotu.

Tylko kula wybuchowa zabiera cały rząd. Słupki są ponad 1,3 m nad stołem, poza zasięgiem wybuchu na stole (promień 1,15 m), i spadają od zwykłej kuli. Jedyna trasa na 3★ to kula wybuchowa w rząd (w odważnik albo w dowolny przedmiot rzędu), potem P1 i P2 w dowolnej kolejności (3 strzały). Każde inne pierwsze celowanie zostawia rząd na kulę wybuchową 4 albo trzy zwykłe kule, więc daje najwyżej 2★.

## Siatki celowań (`runs/c173.txt`, `runs/iv173.txt`, poziom 173)

| Siatka | Wynik |
| --- | --- |
| Kula wybuchowa w przednią ścianę odważnika (x −0,10…0,10, y 1,00–1,12, z −0,17; 25) | 25/25 cały rząd |
| Kula wybuchowa w popcorn (x −0,08…0,08, y 1,22–1,30; 25) | 25/25 cały rząd |
| Kula wybuchowa w lewą watę (x −0,53…−0,37, y 1,00–1,20; 25) | 20 cały rząd, 5 sama wata |
| Kula wybuchowa w puszkę (x 0,37…0,53, y 0,90–1,06; 25) | 15 cały rząd, 5 sama puszka, 5 nic (niskie celowania trafiają w stół) |
| Kula wybuchowa, siatka odważnika z niskimi celowaniami (20) | 15 cały rząd, 5 nic (stół przed odważnikiem) |
| Zwykła kula, gęsta siatka w płaszczyźnie rzędu (x −0,65…0,65, y 0,90–1,30; 162) | 0 całego rzędu; 82 jeden, 6 dwa, 74 nic |
| Zwykła kula w przedmioty rzędu (45) | 0 całego rzędu; 25 jeden, 20 nic |
| Zwykła kula w odważnik (20) | 18 nic, 2 jeden przedmiot |
| Zwykła kula w słoik po otwarciu w rząd (x −0,88…−0,72, y 2,75–2,95; 25) | 20 słoik, 5 nic |
| Zwykła kula w pluszaka po otwarciu w rząd (x 0,72…0,88, y 2,37–2,57; 25) | 24 oba przedmioty P2, 1 sam pluszak |
| Kula wybuchowa w przedmioty słupków (27) | 15 cały P2, 9 P1, 3 jeden przedmiot P2; 0 rzędu |

## Złe otwarcia i solwer

- Wymuszone złe otwarcia (`runs/forced22502.txt`, `runs/f22502_*.jsonl`, fiks 22502 = poziom 173): 12 otwarć kulą wybuchową (słoik, pluszak, wata P2, środek i podstawa każdego słupka, stół z przodu, stół między słupkami, stół tuż przed odważnikiem, nad rzędem, pudło) × 80 losowych kontynuacji × celowanie w liczące się / we wszystkie = 1920 tras, 0 × 3★. Przy celowaniu w liczące się 2★ pojawiło się w 4–35 z 80 po każdym otwarciu. Ręczne kontynuacje (`runs/hand2star173.txt`: słoik, pluszak, kula wybuchowa 4 w odważnik) dały 2★ w 4 strzałach po wszystkich dwunastu otwarciach. Wybuch u podstawy lewego słupka zabiera lewą watę rzędu (0,78 m), a dwa pozostałe przedmioty zabiera kula 4.
- Losowe trasy bez wymuszenia (`runs/r173_co*.jsonl`): 42/200 × 3★ przy celowaniu w liczące się, wszystkie od kuli wybuchowej w przedmiot rzędu, która zabrała cały rząd; 0/200 przy celowaniu we wszystkie.
- Solwer standardowy na 173 (`runs/solve173/`): Lite wiązka 1 PASS 3★ w 3 (−0,45; 1,22; −0,50) → (0,67; 2,06; 0,30) → (−0,80; 3,00; 0,20); wiązka 2 i 3 PASS w 3 (−0,45; 1,06; −0,50) → (0,67; 2,06; 0,30) → (−0,80; 3,00; 0,20); wiązka 6 PASS w 3 (−0,45; 1,06; −0,50) → (0,80; 2,33; 0,30) → (−0,67; 2,42; 0,20); real-scene (wiązka 6) PASS w 3 (−0,45; 1,06; −0,50) → (0,80; 2,47; 0,30) → (−0,67; 2,42; 0,20). Każde rozwiązanie zaczyna od kuli wybuchowej w lewą watę rzędu. Solwer znajduje tę trasę już z wiązką 1, bo rząd daje trzy zaliczenia, a każda inna grupa jedno albo dwa. Fiks 22505 (ten sam układ z limitem 3★ ≤ 2): FAIL z wiązką 6 i 16, najlepiej 5/6, więc minimum to 3 strzały.

## Tryby, stabilność, kadr, odległość

- Trasy w Lite, Full i Full z HUD (`runs/m173*_*.json`, `runs/modes173.txt`): A (kula wybuchowa w odważnik, słoik, pluszak) 3★ w 3; W (kula wybuchowa w pluszaka, słoik, zwykła w lewą watę, kula wybuchowa 4 w odważnik) 2★ w 4; X (kula wybuchowa w stół przed odważnikiem, słoik, pluszak, kula wybuchowa 4 w odważnik) 2★ w 4. Pierwsze kontakty, zaliczenia na strzał i gwiazdki są takie same we wszystkich trybach; Full i Full z HUD są identyczne co do klatki. Przesunięcia (przedmioty spadają do morza): na trasie W wata P2 ze strzału 1 jest w Full zaliczona 45 klatek wcześniej (252 → 207), a gra jest gotowa do strzału 2 o 36 klatek wcześniej, więc wszystkie dalsze kontakty i zaliczenia przesuwają się o 36 klatek; pluszak jest zaliczany 2–8 klatek wcześniej (A 275 → 273, W 203 → 195, X 325 → 322); zwycięstwo zapada w Full później (A 283 → 299, X 419 → 429). Pozostałe kontakty i zaliczenia są identyczne co do klatki.
- Stabilność ścisła (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab173.txt`, `runs/stab173_*.log`): PASS w obu oknach, 16 obiektów, 3,16 mm, 0,11°.
- Kadr Mobile (`runs/r173.png`): z tyłu kubeł waty, kubeł popcornu nad granatowym odważnikiem i turkusowa puszka; z lewej słupek z odważników ze słoikiem pomarańczowym, z prawej słupek z pudełkiem z pluszakiem i watą. Widać wszystkie sześć liczących się przedmiotów. Licznik pokazuje 0/6, a licznik kul ikonę kuli wybuchowej.
- Odległość (`runs/dist173.json`): 171 0,354, 172 0,354, 169 0,371, 112 0,388, 107 0,389; brak dosłownych i lustrzanych kopii. W świecie: 161 0,526, 162 0,528, 163 0,469, 164 0,564, 165 0,505, 166 0,466, 167 0,427, 168 0,447, 169 0,371, 170 0,463, 171 0,354, 172 0,354. Odległość dają słupki z odważników i odważnik na stole, bez lodu.
- Powtórka wszystkich tras z `tests/gameplay/solutions.json` (`runs/replay_all.log`, `runs/replay_out.json`): 173 poziomy, 797 strzałów, 0 błędów; hash fizyki `a143328fb2b1068f` bez zmian; hash poziomu 173 `f6fe996867ded580`.

## Odrzucone warianty

- Skupisko trzech lekkich przedmiotów bez przegródek, słupek z prawej, słoik (22001): zwykła kula zabierała całe skupisko w 39 z 90 gęstych celowań.
- Skupisko na środku stołu z przegródkami z odważników w kształcie plusa (22011–22014): zwykła kula zabierała najwyżej jeden przedmiot, ale wybuch wypychał przedmioty w stronę środka stołu i zostawały na nim; cały rząd tylko z jednego przedmiotu (8/9), z piasty 0/9.
- Rząd przy tylnej krawędzi z przegródkami (22021–22034): przegródki nachodziły na przedmioty albo zasłaniały je; na 22034 lewą puszkę zasłaniał słoik, a prawą podstawa słupka (celowania w nie trafiały w słoik albo słupek).
- Rząd przy x ±0,55–0,65 (22041–22043, przegląd 22100–22299): zasłonięty przez słupki w kadrze, a wybuch w boczny przedmiot zabierał często tylko dwa; odległość 0,27–0,36. Przy x ±0,40–0,50 (przegląd 22300–22499) wybuch w dowolny przedmiot zabiera cały rząd.
- Podwójny odważnik przed rzędem (22125, odległość 0,355): zasłaniał środkowy kubek w kadrze.
- Lewy słupek z sześciu odważników (22367, 22501, 22503, 22504): ścisłe okno 6,9–8,1 mm; z pięcioma (22502) 3,0 mm, a odległość wzrosła z 0,343 do 0,354.

## Odtworzenie

Archiwum [receipts_173.tar.gz](boardwalk_level_173/receipts_173.tar.gz) (SHA-256 `8e04cd71264789b3dbb583d395c838e9e13c3529fa8e70d5f4319989c6aa1082`, 282 plików w `SHA256SUMS`, 640 KB) zawiera `NOTES.md`, skrypty laboratorium (`lab/bu.py` i `lab/trb.py` budują fiksy, `lab/c1.py`–`lab/c7.py` receptury, `lab/sw1.py`–`lab/sw2.py` przeglądy odległości, siatki `bur.py`, `tb.py` i `iv3.py`, ręczne kontynuacje `hand.py`, wymuszone trasy `runforced173.sh`, solwer `solveb.sh`), skrypty Godota z `tools/agent173/`, fiksy 22001–22004, 22011–22014, 22021–22024, 22031–22034, 22041–22044, 22125, 22233, 22300, 22360, 22367, 22462, 22501–22505 oraz surowe wyniki w `runs/`.

```sh
lab/bld.sh lab/c6.py   # layout_tool.py build: fiksy 22501–22504 (22502 = poziom 173)
lab/bld.sh lab/c7.py   # fiks 22505 (limit 3★ ≤ 2)
SOLVE_BEAM=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 173 173 /tmp/solve173
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 173 173
```
