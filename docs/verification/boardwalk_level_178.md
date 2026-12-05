# Boardwalk Alleys 178 · Burst at the Gate (fiks 39132)

Poziom 178 jest zwykłym poziomem: trzy grupy, minimum trzy strzały solwera, progi 3★ ≤ 3 i 2★ ≤ 4 przy pięciu kulach, obrotnica 90° po każdym strzale. Po 176 (ciężkie kule) i 177 (kule odbijające) łączy obrotnicę z przyznanymi kulami wybuchowymi: kule 1 i 2 są wybuchowe, więc strzał k pada po k−1 ćwierćobrotach, a kula wybuchowa 2 zawsze trafia na stół obrócony o 90°.

Lista produktów i platforma są identyczne z fiksem 39132; zmieniły się tylko `id`, `title` i `design`. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) przez `tools/sandbox.sh`. Pomiary laboratoryjne powstały na drzewie ze 177 poziomami (`fef7d6a`, ta sama zawartość poziomów co `main` po PR #119), a pomiary oznaczone „178” na drzewie roboczym z poziomem 178. Odległość liczono względem `fef7d6a`. Sonda i solwer w kopii laboratorium miały dopisany wydruk diagnostyczny włączany zmienną `SOLVE_DBG`; bez niej działają jak w repozytorium.

## Układ

Cel `count(6)`, 5 kul, 3★ ≤ 3, 2★ ≤ 4, kule 1 i 2 wybuchowe, obrotnica 90° po każdym strzale. Nie ma chronionego przedmiotu.

| Grupa | Przedmioty | Pozycja |
| --- | --- | --- |
| G, brama na stole | `jam_blue` H p01 (wewnętrzny), `jam_blue` Q p02 (zewnętrzny, przy krawędzi) | (0,55; 0), (0,9; 0) |
| L, niski słupek z przodu z prawej | `gummy_tub` p10 (y 1,91), `jam_red` p12 (y 2,25) | (0,45; 0,62) |
| T, wysoki słupek z tyłu z lewej | `gummy_tub` p16 (y 3,49), `jam_orange` p17 (y 3,83) | (−0,58; −0,5) |

Nieliczące się: pod L odważnik, worek z piaskiem i odważnik; pod T siedem odważników (szczyt 4,00 m); murek z odważnika p05 w (0,55; −0,37) za H.

Wybuch (promień 1,15, impuls 2,6 × (1 − d/r), uniesienie 0,35) pcha od trafionego przedmiotu w stronę partnera w układzie stołu, więc kąt obrotu liczy się tylko przez to, który słoik działo widzi (próby e1, 39001–39009: para na otwartym stole spadała od wybuchu prawie przy każdym kącie). Obrót działa jak (x, z) → (z, −x) na każde 90°.

- Przy 0° H stoi za kolumną L. Q widać tylko na zewnętrznej krawędzi.
- Przy 90° słoiki stoją z tyłu pośrodku w osi działa, H z przodu. Kula wybuchowa 2 w H zabiera oba.
- Przy 180° H chowa się za murkiem; Q widać tylko z wąskiego pasa przy krawędzi.
- Przy 270° Q stoi z przodu; H jest odsłonięty dla zwykłej kuli, gdy Q zniknie.

## Opóźnienie strzału

Sonda (`tools/agent178/probe.gd`) i solwer strzelają w pierwszej klatce gotowości stołu; losowe trasy i gracz strzelają później. Jak na 177, ryzykowne siatki (skan 0,05 m, trasy ręczne) liczono z `PROBE_DELAY=5`, a skan 0,05 m przy 0° także z opóźnieniem 0 (`runs/k0fine0_39121.txt`).

## Siatki celowań (`runs/bat2_39132.txt`; poziom 178 ma te same produkty)

| Siatka | Wynik |
| --- | --- |
| H przy 0° (20) | 20 nic (schowany za kolumną L) |
| Środek Q przy 0° (20) | 20 nic; zewnętrzna krawędź Q (x 1,0–1,15) zabiera sam Q |
| L przy 0°, rdzeń (25) | 24 cały L, 1 tuba żelków |
| T przy 0°, tuba żelków / góra (25 / 25) | 25/25 / 25/25 cały T |
| Kula wybuchowa 2 w H przy 90° po L (20) | 20/20 cała brama |
| To samo po T (20) | 20/20 cała brama |
| To samo po kuli 1 w środek Q (20) | 20/20 cała brama |
| Zwykła kula w H przy 180° po L i pudle (20) | 20 nic (murek) |
| Kula wybuchowa 2 w H przy 180° po T i L (20) albo po dwóch pudłach (20) | 20 nic / 20 nic |
| Kula wybuchowa 2 w Q przy 180° po T i L (20) albo po dwóch pudłach (20) | 4 sam Q, 16 nic / tak samo |
| Q przy 270° po T, L i pudle (20) | 19 sam Q, 1 cała brama |
| Q przy 180° z pasa przy krawędzi (`runs/hand_wasted2_178.txt`) | sam Q dla x −1,10…−1,15 (6 z 21), reszta za murkiem |
| T przy 180° po L i bramie: tuba żelków / góra (25 / 25) | 13 cały T, 11 nic, 1 część / 20 cały T, 5 część; celowanie niżej trafia w szczyt kolumny |
| L przy 180° po T i bramie (25) | 21 cały L, 2 nic, 2 część |

Gęste skany boczne (`runs/scan_39132.txt`; x −1,1…1,1 co 0,1, y 0,85…3,25 co 0,15, 391 celowań na strzał 1–4, kolejne strzały po pudłach) i skany przesunięte o pół kroku (`runs/scanoff_39132.txt`; OX 0,05, OY 0,075) nie znalazły strzału, który zabrałby dwie całe grupy. Przy 90° 11 celowań (7 w skanie przesuniętym) zabiera całą bramę kulą wybuchową 2; to zamierzony strzał. Skan przesunięty ma jedno celowanie (0,45; 2,725) przy 0°, które zabiera T i czerwony słoik L. Skan siatką 0,05 m z opóźnieniem 5 klatek (`runs/pts5_39132_s1.txt`–`s3.txt`, `lab/scan8.py`, 1591 celowań na strzał 1–3) też nie znalazł strzału zabierającego dwie całe grupy; przy 0° jedno celowanie (0,45; 2,7) zabiera T i czerwony słoik L, jak w skanie przesuniętym.

## Złe otwarcia i solwer

- **Wymuszone złe otwarcia** (`runs/forced39132.txt`, `runs/f39132_*.jsonl`, `lab/runforced178.sh`). Szesnaście prefiksów × 80 losowych kontynuacji × celowanie w liczące się (1) albo we wszystkie (0) = 2560 tras, 0 × 3★. Prefiksy:
  - kula wybuchowa 1 w: H (`jarH`), krawędź Q (`jarQ`, zabiera Q), górę Q (`qtop`), kolumnę L (`lcol`), kolumnę T (`tcol`), stół (`table`), pudło (`miss`), nad T (`overT`), przerwę między słupkami (`gap`);
  - siedem zmarnowanych kul wybuchowych 2: L, potem w T (`wLT`); T, potem w L (`wTL`); L, potem pudło (`wLmiss`); T, potem w murek (`wTwall`); L, potem w kolumnę L (`wLlcol`); T, potem w stół (`wTtable`); L, potem w kolumnę T (`wLtcol`).

  Przy celowaniu w liczące się 2★ wypadło w 3–34 z 80 kontynuacji po otwarciach kulą 1 i w 0 z 80 po zmarnowanej kuli 2.
- **Ręczne kontynuacje** (`runs/hand2star178.txt`, `runs/hand_wasted2_178.txt`, `lab/hand178.sh`, opóźnienie 5). Po każdym z dziewięciu złych otwarć kulą wybuchową 1 kula wybuchowa 2 w H (0; 1,07; −0,55), a potem słupki przy 180° i 270° w obu kolejnościach dają 2★ w 4 (18/18 tras). Po kuli wybuchowej 2 wydanej na drugi słupek 2★ w 4 daje tylko Q z pasa przy krawędzi przy 180° (−1,12; 1,05; 0) i H przy 270° (0; 1,0; 0,55); szerszy celownik (−1,05) pudłuje i kończy porażką. Po kuli wybuchowej 2 w nic (pudło, stół, kolumna) ta sama para strzałów daje 1★ w 5.
- **Losowe trasy bez wymuszenia** (`runs/r178_co1a.jsonl`, `r178_co1b.jsonl`, `r178_co0a.jsonl`, `r178_co0b.jsonl`): przy celowaniu w liczące się 30/200 × 3★, wszystkie zamierzoną trasą (T, brama, L: 20; L, brama, T: 10), oraz 15 × 2★, 15 × 1★, 140 porażek; przy celowaniu we wszystkie 0/200 × 3★ (3 × 1★, 197 porażek).
- **Solwer standardowy** (`runs/solve39132/`, `runs/solve_39132.txt`).
  - Lite wiązka 1: PASS 3★ w 3, (−0,56; 3,83; −0,51) → (0,11; 0,97; −0,91) → (−0,56; 1,91; −0,63). Najmniejsza wiązka, która wygrywa, to 1.
  - Lite wiązka 2: PASS w 3, (−0,56; 3,83; −0,51) → (0,01; 1,07; −0,91) → (−0,45; 1,91; −0,62).
  - Lite wiązka 3 (domyślna): PASS w 3, (−0,56; 3,83; −0,51) → (0,11; 0,97; −0,91) → (−0,34; 1,91; −0,63).
  - Lite wiązka 6: PASS w 3, (−0,44; 3,14; −0,50) → (−0,00; 1,07; −0,90) → (−0,34; 1,91; −0,62).
  - Real-scene, wiązka 6: PASS w 3, (−0,70; 3,14; −0,50) → (−0,00; 1,07; −0,90) → (−0,45; 2,25; −0,63).
- **Minimum** (`runs/solve39632/`): fiks 39632 to ten sam układ z limitem 3★ ≤ 2. Solwer nie wygrywa z wiązką 1, 2, 3, 6 ani 16, najlepiej 4/6.

## Tryby, stabilność, kadr, odległość

- **Trasy w Lite, Full i Full z HUD** (`runs/m178A_*.json`, `m178W_*`, `m178X_*`, `runs/modes178A.txt`, `modes178W.txt`, `modes178X.txt`):
  - A (T (−0,58; 3,6; −0,5), kula wybuchowa 2 w H (0; 1,07; −0,55), L (−0,45; 2,0; −0,62)): 3★ w 3. Pierwsze kontakty p16, p01, p10.
  - W (kula wybuchowa 1 w krawędź Q (1,05; 1,0; 0), która zabiera Q, kula wybuchowa 2 w H, T przy 180° (0,58; 3,93; 0,5), L przy 270° (−0,62; 2,0; 0,45)): 2★ w 4.
  - X (L (0,45; 2,0; 0,62), kula wybuchowa 2 w T (−0,5; 3,6; 0,58), Q z pasa przy 180° (−1,12; 1,05; 0), H przy 270° (0; 1,0; 0,55)): 2★ w 4.

  Pierwsze kontakty, zaliczenia na strzał i gwiazdki są takie same we wszystkich trybach. Full i Full z HUD są identyczne co do klatki. Lite i Full różnią się o kilka klatek na A (pierwszy kontakt p16 w klatce 126 i 122) i W (strzał 3 o 1–2 klatki), a na X strzały 3 i 4 przychodzą w Full 27–39 klatek wcześniej.
- **Stabilność ścisła** (`LAB_STRICT_SETTLE=1`, oraz z `LAB_LONG_SETTLE=1`, `runs/stab178.txt`, `runs/stab178_*.log`): PASS w obu oknach, 17 obiektów, 9,6 mm (poziomo 9,2, pionowo 2,7), 0,26°. Szczyt T osiada o ok. 1 cm w obu oknach, więcej niż 2,7 mm na 177.
- **Kadr Mobile** (`runs/r178.jpg`, po obrocie `runs/r178_k1.jpg`). Z lewej wysoki słupek z granatowych odważników z tubą żelków i pomarańczowym słoikiem na górze. Z prawej niski słupek z odważnika, worka i odważnika z tubą żelków i czerwonym słoikiem; obok niego przy krawędzi niebieski słoik Q. H stoi za kolumną L i nie jest widoczny przy 0° (pięć z sześciu liczących się w kadrze). Po jednym obrocie oba niebieskie słoiki widać w osi działa z tyłu pośrodku.
- **Odległość** (`runs/dist178.txt`, `runs/dist178.json`): 172 0,326, 153 0,327, 177 0,341, 102 0,346, 107 0,347; brak dosłownych i lustrzanych kopii. Powyżej progu ~0,3 i celu 0,32. W świecie: 172 0,326, 177 0,341, 169 0,355, 166 0,361, 163 0,404, 176 0,406, 167 0,406, 170 0,409, 171 0,409, 168 0,424, 173 0,447, 165 0,453, 174 0,457, 164 0,469, 175 0,470, 162 0,546, 161 0,572.
- **Powtórka wszystkich tras** z `tests/gameplay/solutions.json` (`runs/replay178_all.log`, `runs/replay178_all.json`): 178 poziomów, 813 strzałów, 0 błędów, 0 nieaktualnych hashy. Hash fizyki `a143328fb2b1068f` bez zmian. Hash poziomu 178 to `a9e23937f8fcbf21`, wpisany ręcznie. `merge_solutions.py --stamp` zmienia kolejność kluczy we wpisach 141–144, więc go nie użyto.

## Iteracja

Pomysł: kula wybuchowa zabiera parę przedmiotów niezależnie od kierunku, więc o kącie musi decydować widoczność wewnętrznego słoika. Receptury `lab/c1.py`–`lab/c13.py`, siatki `lab/gb8.py`, skany `lab/scan8.py`.

| Runda | Fiksy | Zmiana | Wynik |
| --- | --- | --- | --- |
| e1 | 39001–39009 | para na otwartym stole | wybuch zabiera oba przy prawie każdym kącie |
| c1 | 39011–39018 | brama H i Q między dwiema kolumnami | brama działa (przy 90° 6/9 całość), ale słupki w jednej linii sprzęgały się przy 0° |
| c2–c4 | 39021–39045 | słupki dalej, niższy L | kula w T muskała górę L; solwer wygrywał chaotycznym strzałem T przez L |
| c5 | 39051–39055 | T po przekątnej z tyłu z lewej | siatki czyste, ale przy 180° zwykła kula między słoikami obok siebie zabierała bramę (solwer w 3 złą trasą) |
| c6 | 39061–39064 | murek za H | brama schowana przy 180°, ale Q też, więc po zmarnowanej kuli 2 nie było 2★ |
| c7 | 39071–39074 | L i murek bliżej środka | Q widać z krawędzi przy 0° i 180°; solwer nie wygrywał (najlepiej 5/6) |
| c8 | 39081–39085 | H w 0,55, T z siedmiu odważników | trasy ręczne dobre, solwer nie wygrywał: remis przy dwóch strzałach rozstrzygany sumą promieni pozostałych liczących się wolał zostawić bramę |
| c9 | 39091–39094 | słupki dalej od środka (L (0,45; 0,62), T (−0,58; −0,5)) | solwer wygrywa; skan 0,05 m: worek na górze kolumny L odbijał kulę w T (2 celowania) |
| c10 | 39101–39106 | położenie T, górne przedmioty L | T z tyłu pośrodku gorzej (11–13 strzałów na dwa słupki); 39103 najlepszy |
| c11 | 39111 | kolorowe słoiki na szczytach, murek z dwóch worków | solwer b3/b6 wygrał drugą trasą: przy 180° zwykła kula w murek zrzucała worek na H |
| c12 | 39121–39123 | murek z odważnika | solwer wygrywa zamierzoną trasą; skan 0,05 m: 1 celowanie (0,25; 2,05) w krawędź worka L odbija kulę w T |
| **c13** | 39131–39133 | kolumna L z odważnika, worka i odważnika (39132) | skan 0,05 m bez strzału na dwa słupki; L z trzech odważników 1 taki strzał; L w x 0,40 trzy częściowe |

Wybrano 39132. Wyniki wcześniejszych rund są w `runs/` (`c*_map.json` mapują nazwy na fiksy, `c*_ang.txt`, `c*_bat.txt`, `bat2_<fiks>.txt`, `k0fine_<fiks>.txt`, `pts5_<fiks>_s*.txt`, `solve<fiks>/`, `r39092.jpg`).

## Odtworzenie

Archiwum [receipts_178.tar.gz](boardwalk_level_178/receipts_178.tar.gz) (SHA-256 `c1883c5a83a7590df92835336cea3f14f261a5d92137ab6eefd033955956ab73`, 305 plików w `SHA256SUMS`, 576 KB) zawiera:

- `NOTES.md`;
- skrypty laboratorium:
  - `lab/bld.sh` buduje fiksy z receptur `lab/c*.py`, `lab/e1.py`; `lab/minfix.py` tworzy fiksy z limitem o jeden niższym;
  - `lab/g178.py` (grupy i role celowania), siatki `lab/gb8.py`, `lab/bat1.sh`–`lab/bat3.sh`, trasy `lab/rt8.py`, kąty `lab/ang.py`, skany `lab/scan8.py` (gęsty, przesunięty i 0,05 m przez zmienne `X0 X1 SX Y0 Y1 SY OX OY PRE`);
  - `lab/runforced178.sh`, `lab/forced.sh`, `lab/rnd.sh`, `lab/hand178.sh`, `lab/modes.sh`, `lab/m.sh`, `lab/stab.sh`, `lab/solveb.sh`, `lab/suite8.sh`, `lab/distance.py`, `lab/dist.sh`;
- `tools/agent178/*.gd` (sonda z `PROBE_DELAY`, losowe trasy, pomiar trybów, hash, ślad);
- wybrane fiksy: 39051, 39081, 39092, 39111, 39121, 39132 i 39632;
- wyniki w `runs/` (rendery jako JPG, logi solwera skrócone do wierszy z wynikiem).

```sh
lab/bld.sh lab/c13.py && python3 lab/minfix.py 500 39132   # 39132 = poziom 178, 39632 = limit 3★ ≤ 2
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 178 178 /tmp/solve178
LAB_STRICT_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 178 178
PROBE_DELAY=5 X0=-0.2 X1=1.1 SX=0.05 Y0=1.6 Y1=2.8 SY=0.05 python3 lab/scan8.py 39132 <box>
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solutions_replay.gd -- all out=/tmp/replay_out.json
```
