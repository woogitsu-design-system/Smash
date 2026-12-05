# Boardwalk Alleys 175 · Over the Glass (fiks 33467)

Poziom 175 jest zwykłym poziomem tuż po kamieniu milowym 174 i ma być oddechem: trzy grupy, minimum trzy strzały solwera, progi 3★ ≤ 3 i 2★ ≤ 4 przy pięciu kulach, same zwykłe kule i bez obrotnicy. Po kulach ciężkich (171), odbijających (172) i wybuchowych (173–174) wraca chroniony przedmiot, pierwszy raz od 164. Na 164 szklana butelka coli leżała na stole przed alejką; tu stoi na niskim słupku przed wieżą, a pułapką jest wysokość strzału w wieżę.

Lista produktów i platforma są identyczne z fiksem 33467; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) w laboratorium na drzewie ze 174 poziomami (`6ea1272`), a pomiary oznaczone „175” na drzewie roboczym z poziomem 175. Odległość liczono względem `6ea1272` (poziomy 1–174). Żaden pomiar nie pochodzi z telefonu.

## Układ

Cel `count(6)` i szkło na stole, 5 kul, 3★ ≤ 3, 2★ ≤ 4, bez przyznanych kul i bez obrotnicy.

| Grupa | Przedmioty | Pozycja |
| --- | --- | --- |
| G, szkło (chronione) | `cola_glass` p09 (środek y 1,55, szczyt y 1,86) na dwóch `sandbag` obróconych o 90° | (0; 0,50) |
| C, wieża środkowa | `plush_box` p16 (y 2,19), `cotton_candy_tub` p19 (y 2,68) | (0; −0,35) |
| L, lewy słupek | `gummy_tub` p20 (y 2,49), `cotton_candy_tub` p21 (y 2,92) | (−0,80; −0,35) |
| R, prawy słupek | `plush_box` p15 (y 1,97), `cotton_candy_tub` p18 (y 2,46) | (0,80; −0,35) |

Nieliczące się: pod C odważnik, worek obrócony o 90°, odważnik, worek obrócony o 90°; pod L odważnik, worek, odważnik, worek, odważnik (worki obrócone o 90°); pod R odważnik, stojący worek, odważnik.

Szkło pęka przy impulsie 3,0, więc każda kula, która go dotknie, kończy poziom porażką. Kula wychodzi z działa nisko (oś obrotu y 0,735) i jeszcze się wznosi, gdy mija szkło, dlatego kula w środek pluszaka trafia w szkło, choć z kamery pluszak stoi nad nim. Jedyna trasa na 3★ to trzy słupki, każdy jedną kulą, w dowolnej kolejności, a wieża górą nad szkłem.

## Siatki celowań (`runs/bat33467.txt`, `runs/bat33467b.txt`, `runs/vs_33467*.txt`, `runs/sing_33467.txt`, fiks 33467)

| Siatka | Wynik |
| --- | --- |
| Wieża, góra pluszaka i dół waty (x −0,16…0,16, y 2,35–2,55; 25) jako otwarcie | 25/25 cała wieża |
| To samo po zdjęciu L i R (25) | 25/25 cała wieża |
| To samo po zdjęciu R (25) | 25/25 cała wieża |
| Środek pluszaka (x −0,16…0,16, y 1,98–2,22; 25) | 19 porażek (szkło), 4 nic, 1 jeden przedmiot wieży, 1 jeden przedmiot R; 0 całej wieży bez porażki |
| Pionowy przekrój wieży (x −0,2…0,2, y 1,9–3,1; 65) | y ≤ 2,2 porażka; y 2,3–2,6 cała wieża; y ≥ 2,7 zwykle sama wata |
| Środek i góra waty wieży (y 2,75–2,95; 25) | 21 sama wata, 4 cała wieża |
| Pluszak po zdjęciu samej waty (`runs/vs_33467_aftercot.txt`, y 1,9–2,6) | y ≤ 2,2 porażka, y 2,3–2,6 pluszak; nic się nie blokuje |
| L, tuba żelków (x −0,92…−0,68, y 2,47–2,63; 25) jako otwarcie i po C i R | 24 cały L, 1 jeden przedmiot |
| L, niższe celowania w tubę (y 2,36–2,43) | trafiają w odważnik pod tubą, zwykle nic |
| L, wata (y 2,92–3,10; 25) | 25 sama wata |
| R, pluszak (x 0,68…0,92, y 1,80–2,14; 25) jako otwarcie, po C i po C i L | 24 cały R, 1 jeden przedmiot |
| R, wata (y 2,50–2,65; 25) | 19 sama wata, 6 cały R |
| R, cała wysokość po wieży (x 0,6…1,0, y 1,70–2,75; 55) | 41 cały R, 13 jeden przedmiot, 1 porażka (x 0,6, y 1,70: odbicie od odważnika) |
| Szkło (5 celowań solwera) | 5/5 porażka |

Żadne celowanie w boczny słupek nie zabrało wieży ani drugiego słupka. Kula w kolumnę prawego słupka (0,8; 1,4; −0,35) też zabiera cały R.

## Złe otwarcia i solwer

- Wymuszone złe otwarcia (`runs/forced33467.txt`, `runs/f33467_*.jsonl`, fiks 33467 = poziom 175): 13 otwarć (szkło, środek pluszaka wieży, tuż nad szkłem (0; 1,95; 0,50), góra waty wieży, nad wieżą, kolumna wieży, wata L, niska tuba żelków, kolumna L, wata R, stół z przodu, stół między słupkami, pudło) × 80 losowych kontynuacji × celowanie w liczące się / we wszystkie = 2080 tras, 0 × 3★. Szkło, środek pluszaka i strzał tuż nad szkło przegrywają od razu (480/480 porażek). Po pozostałych dziesięciu otwarciach 2★ pojawiło się w 4–11 z 80 kontynuacji przy celowaniu w liczące się. Ręczne kontynuacje (`runs/hand2star33467.txt`: trzy słupki w trzech kolejnościach) dały 2★ w 4 strzałach po wszystkich dziesięciu. Kolumna prawego słupka (0,8; 1,4; −0,35) w pierwszym zestawie okazała się dobrym strzałem (cały R, 6/80 × 3★) i została zastąpiona.
- Losowe trasy bez wymuszenia (`runs/r175_co*.jsonl`): 10/200 × 3★ przy celowaniu w liczące się, każda od strzału, który zabrał cały słupek; 137/200 skończyło się porażką przez szkło. Przy celowaniu we wszystkie 0/200 × 3★.
- Solwer standardowy na 175 (`runs/solve_s175_*.txt`): Lite wiązka 1 PASS 3★ w 3 (0; 2,52; −0,35) → (0,66; 1,97; −0,35) → (−0,80; 2,76; −0,35); wiązka 2 PASS w 3 (0; 2,33; −0,35) → (0,80; 2,11; −0,35) → (−0,80; 2,49; −0,35); wiązka 3 PASS w 3 (0,80; 2,30; −0,35) → (0; 2,33; −0,35) → (−0,80; 2,49; −0,35); wiązka 6 PASS w 3 (0; 2,52; −0,35) → (0,80; 2,30; −0,35) → (−0,69; 2,49; −0,35); real-scene (wiązka 6) PASS w 3 (0; 2,52; −0,35) → (0,80; 2,11; −0,35) → (−0,80; 2,76; −0,35). Wystarcza wiązka 1: zachłanne otwarcie to wieża w dół waty, nad szkłem. Fiks 34467 (ten sam układ z limitem 3★ ≤ 2, `runs/solve_c33467b*.txt`, `runs/solve_sw2min.txt`): FAIL z wiązką 1, 2, 3, 6 i 16 (najlepiej 4/6), więc minimum to 3 strzały, a każda grupa wymaga własnego strzału.

## Tryby, stabilność, kadr, odległość

- Trasy w Lite, Full i Full z HUD (`runs/m33467*_*.json`): A (wieża, L, R) 3★ w 3; W (góra waty wieży, pluszak, R, L) 2★ w 4; X (środek pluszaka) porażka po jednym strzale. Pierwsze kontakty, zaliczenia na strzał i wynik są takie same we wszystkich trybach; Full i Full z HUD są identyczne co do klatki (różnią się tylko polami `hud`, `mode` i `world_children`). Przesunięcia (przedmioty spadają do morza): na trasie A pluszak wieży jest w Full zaliczony 2 klatki wcześniej (99 → 97), przedmioty R zmieniają kolejność zaliczenia (wata 338 → 340, pluszak 376 → 328), a stan zwycięstwa zapada 26 klatek wcześniej (384 → 358); na trasie W wata wieży jest zaliczona 3 klatki wcześniej (116 → 113), pluszak ze strzału 2 39 klatek wcześniej (243 → 204), gra jest gotowa do strzału 3 o 37 klatek wcześniej (248 → 211), do strzału 4 o 73 klatki wcześniej (378 → 305), a zwycięstwo zapada 63 klatki wcześniej (500 → 437); na trasie X wata jest zaliczona klatkę wcześniej, a porażka zapada klatkę wcześniej (138 → 137).
- Stabilność ścisła (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab175_*.log`): PASS w obu oknach, 21 obiektów, 2,79 mm, 0,11°.
- Kadr Mobile (`runs/r175.jpg`): trzy słupki w poprzek tyłu stołu; z lewej tuba żelków i wata, pośrodku pudełko z pluszakiem i wata, z prawej pudełko z pluszakiem i wata; przed środkowym słupkiem na workach butelka coli ze znacznikiem ochrony. Widać wszystkie sześć liczących się przedmiotów i szkło. Znacznik ochrony zasłania dolną połowę środkowego pluszaka (góra pudełka i uszy misia są widoczne) i zarazem wskazuje przegrywającą wysokość. Licznik pokazuje 0/6 z tarczą, a licznik kul 5.
- Odległość (`runs/dist175.json`): 174 0,361, 169 0,368, 166 0,377, 168 0,381, 163 0,391; brak dosłownych i lustrzanych kopii. W świecie: 161 0,608, 162 0,601, 163 0,391, 164 0,529, 165 0,541, 166 0,377, 167 0,432, 168 0,381, 169 0,368, 170 0,442, 171 0,488, 172 0,437, 173 0,405, 174 0,361. Odległość dają słupki z odważników i worków, bez lodu.
- Powtórka wszystkich tras z `tests/gameplay/solutions.json` (`runs/replay_all.log`, `runs/replay_out.json`): 175 poziomów, 804 strzały, 0 błędów; hash fizyki `a143328fb2b1068f` bez zmian; hash poziomu 175 `66ad159867c2483b`.

## Przebieg i odrzucone warianty

- **Pierwsze szkice** (33001–33004, `lab/c1.py`): szkło na dwóch workach przed wysoką wieżą (5–6 warstw). Celowania w wieżę przelatywały nad szkłem, więc nie było pułapki (`runs/sing_33004.txt`: 10 celowań w wieżę 33004, żadne nie trafiło szkła, 9 zabrało całą wieżę); odległość do 174 0,31–0,38.
- **Przegląd 1** (33100–33159, `lab/sw1.py`, `runs/tw_sw1_*.txt`): pięć słupków szkła × dwie odległości × wieże z 3–5 warstw. Wieża z pięciu warstw nie miała pułapki (wszystkie celowania solwera w pluszaka zabierały wieżę: 33104, 33105, 33110, 33111). Wieża z trzech warstw (33100, 33101, 33107, 33112, 33113) albo szkło na trzech workach lub dwóch odważnikach przed wieżą z czterech warstw (33114, 33115, 33138, 33139) zostawiały najwyżej jedno z dziesięciu celowań solwera w wieżę, które ją zabierało. Dwa worki pod szkłem i wieża z czterech warstw (33108) dały okno ok. 0,25 m (`runs/vs_33108.txt`).
- **Przegląd 2** (33200–33499, `lab/sw2.py`, `runs/sw2_dist.txt`, `runs/sw2_map.txt`): losowe boczne słupki. Solwer Lite z wiązką 1 wygrał w 3 na wszystkich 24 najdalszych (`runs/solve_sw2b1.txt`). Z limitem 2 strzałów (wiązka 6, `runs/solve_sw2min.txt`) 22 nie wygrały, a 34362 i 34416 wygrały w 2: ciężki dzbanek lemoniady na lewym słupku spadał na wieżę. Wybrano 33467 (0,361).

## Odtworzenie

Archiwum [receipts_175.tar.gz](boardwalk_level_175/receipts_175.tar.gz) (SHA-256 `aa839d0c1b3c49370c1b5ef267761b60bca8c603ff30e9bd016af441d039b0a7`, 140 plików w `SHA256SUMS`, 526 KB) zawiera `NOTES.md`, skrypty laboratorium (`lab/b175.py` buduje fiksy, receptury `lab/c1.py`, `lab/sw1.py`, `lab/sw2.py`, `lab/minfix.py` tworzy fiksy z limitem o jeden niższym, siatki `bat.py`, `vs.py`, `tw.py`, `sing.py`, ręczne kontynuacje `hand175.py`, wymuszone trasy `runforced175.sh` i `forced.sh`, solwer `solvemany.sh`, tryby `modes.sh`, odległość `distance.py` i `dfast.py`), skrypty Godota z `tools/agent175/`, wybrane fiksy oraz surowe wyniki w `runs/` (kadry jako JPG).

```sh
lab/bld.sh lab/sw2.py && python3 lab/minfix.py 1000 33467   # fiksy 33200–33499 (33467 = poziom 175), 34467 = limit 3★ ≤ 2
lab/solvemany.sh 1 check 33467 34467
SOLVE_BEAM=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 175 175 /tmp/solve175
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 175 175
```
