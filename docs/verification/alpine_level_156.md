# Alpine Trials 156 · Down the Alley (lab 9662)

Kandydat laboratoryjny 9662 został poziomem 156 „Down the Alley”, szesnastym na stronie Alpine Trials. Plik `level_156.json` jest taki sam jak `level_9662.json`, poza polami `id`, `title` i `design` oraz progiem 2★. W laboratorium próg 2★ wynosił 4 strzały, a na poziomie wynosi 3, tak jak na 154 i 155. Progi gwiazdek nie zmieniają fizyki. Liczba zaliczeń w każdej trasie jest więc taka sama.

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`), na bazie `3ea43c5`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu. [Poziom 155](alpine_level_155.md) · [Poziom 152](alpine_level_152.md)

## Układ i decyzja

Pośrodku stołu stoi niezaliczany żelazny klocek p01 (0; −0,16). Za nim w jednej linii stoją dwa liczące się słoiki: `jam_orange` p02 (0; −0,53) i `jam_blue` p03 (0; −0,88), tuż przy tylnej krawędzi. Dwa niezaliczane żelazne odważniki obrócone o 90° (±0,42; −0,64) tworzą ściany alejki. Liczący się żelazny odważnik p06 stoi sam na stole z prawej (0,78; −0,2). Liczący się słoik `orange_jar` p10 stoi z lewej z przodu (−0,75; 0,3) na wieży z lodowego słupka i dwóch dużych drewnianych skrzyń. Cel to 75% z czterech przedmiotów, czyli trzy. Poziom ma 5 kul. Pierwsza i trzecia to przyznane ciężkie kule (`ball_sequence` {1: heavy, 3: heavy}). Progi to 3★ ≤ 2 i 2★ ≤ 3.

Decyzja dotyczy celu pierwszej ciężkiej kuli. Na poziomie 152 ciężka kula trafiała w odważnik. Tu odważnik p06 też schodzi tylko po ciężkiej kuli, ale daje jedno zaliczenie. Ciężka kula w klocek p01 pcha go alejką, a klocek spycha oba słoiki za tylną krawędź. To dwa zaliczenia jednym strzałem. Zwykła kula nie zrzuca żelaza ze stołu i nie dosięga słoików w alejce. Wygrywa więc ciężka kula w klocek i zwykła kula w wieżę: 3★ w dwóch strzałach. Każde inne pierwsze otwarcie daje najwyżej jedno zaliczenie. Drugi strzał jest zwykły i daje najwyżej jedno zaliczenie, więc po dwóch strzałach są najwyżej dwa. Druga ciężka kula (strzał 3) pozwala wtedy otworzyć alejkę i skończyć na 2★.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| 9501, 9502 | Ściana 2 × 2 żelaznych odważników, słoiki za każdą kolumną | Ciężka kula zalicza zwykle jeden słoik, bo przesuwa tylko jedną kolumnę. Zwykła kula: 0/28 | Odrzucone |
| 9503–9506, 9530, 9531 | Jedna żelazna kolumna (1–3 wysokości), dwa słoiki w linii za nią | Ciężka kula nisko: dwa zaliczenia (9503: 4/4, 9530: 14/24). Zwykła kula: 0 zaliczeń w 44 i 56 celowaniach. Kadr Mobile pokazuje pokrywki słoików nad klockiem. Odległość 0,18–0,21 (149, 141) | Prymityw działa, układ za rzadki |
| 9510–9545, 9550–9565 | Dodatkowe wieże, piedestały, druga alejka | Odległość 0,21–0,28 | Za blisko |
| 9604 | Druga, boczna alejka z jednym słoikiem; odważnik na dwóch odważnikach | Ciężka kula w krawędź bocznego klocka odbiła się w tylny słoik środkowej alejki (2 zaliczenia, 1/20). Zwykła kula zrzucała podniesiony odważnik (7/9) | Odrzucone |
| 9630, 9632 | Jedna alejka bez ścian, odważnik na stole, wieża z lewej | 9632: zwykła kula w górną krawędź zrzuca odważnik (6/25). Ciężka kula w wewnętrzny róg odważnika odbiła się w odsłonięty tylny słoik (2 zaliczenia) | Alejka potrzebuje ścian |
| 9640 | Ściany alejki (±0,42; −0,6), odważnik (0,78; −0,2) | Odległość 0,315. 1920 tras po 16 straconych otwarciach: 0 × 3★. Strzał w sam środek klocka zostawiał jednak p02 na krawędzi stołu (Full 13/15, Lite 41/54) | Do dostrojenia |
| 9646–9658 | Alejka przesunięta do tyłu | Słoiki nachodziły na siebie (błąd walidacji) | Nieważne |
| 9660–9663 | Klocek −0,13…−0,16, słoiki −0,53/−0,88 | 9662 i 9663: Lite 54/54 × 2, Full 25/25 × 2 | 9662 → poziom 156 |

## Siatki pojedynczych strzałów (Lite, 9662)

Każde celowanie kończy celowe pudło (1,9; 4,4; 0). Dzięki temu zaliczenia z powolnego zawalenia po werdykcie też są widoczne.

| Próba | Siatka | Wynik |
| --- | --- | --- |
| Ciężka kula w klocek | x od −0,18 do 0,18 (9), y 0,95–1,12 (6), z = 0,08 (54) | 54 × 2 |
| To samo w trybie Full | x ∈ {−0,12; −0,04; 0; 0,04; 0,12}, y 0,95–1,08 (25) | 25 × 2 |
| Ciężka kula nad klockiem w pokrywki | 21 celowań (z = −0,4 i −0,75) | 15 × 2, 6 × 0 |
| Ciężka kula w odważnik p06 | 25 celowań na przedniej ścianie | 22 × 1, 3 × 0 |
| Ciężka kula w wieżę | 27 celowań (słupek, skrzynie, słoik) | 16 × 1, 11 × 0 |
| Ciężka kula w ściany alejki | 36 celowań | 13 × 1, 23 × 0 |
| Zwykła kula w klocek | 35 celowań | 35 × 0 |
| Zwykła kula w odważnik p06 | 25 celowań, także górna krawędź | 25 × 0 |
| Zwykła kula w pokrywki nad klockiem | 21 celowań | 20 × 0, 1 × 1 (p03) |
| Zwykła kula w ściany alejki | 36 celowań | 36 × 0 |
| Zwykła kula w wieżę | 27 celowań | 21 × 1, 6 × 0 |

Żaden strzał poza ciężką kulą w alejkę nie dał dwóch zaliczeń, ani w swoim strzale, ani po pudle.

## Ucieczki: solwer i losowe trasy

- Standardowy solwer (`slow_solvability.gd`) na 9662 wygrał 3★ w dwóch strzałach i zawsze zaczynał od ciężkiej kuli w alejkę. Lite: (0,31; 0,98; −0,64) → (−0,75; 1,30; 0,30), 175 symulacji. Pierwszy strzał zahacza o prawą krawędź klocka. Real-scene (`SOLVE_REAL=1`): (0,31; 0,98; −0,64) → (−0,91; 1,63; 0,30). `SOLVE_BEAM=6`: (0,00; 1,07; −0,88) → (−0,85; 2,51; 0,30), 298 symulacji. Pierwszy strzał przechodzi nad klockiem w słoiki. Na ID 156 solwer Lite dał tę samą trasę co na 9662.
- Losowe trasy (`rnd.gd`: losowa bryła na stole, 5 punktów celowania, bieżąca poza) bez narzuconego otwarcia: 240 tras. 37 dało 3★ i każda zaczęła od dwóch zaliczeń w alejce.
- Losowe trasy po narzuconym straconym otwarciu: 17 otwarć po 120 tras, razem 2040. Były to odważnik p06 (0,78; 0,98; −0,02), (0,63; 0,98; −0,02), (0,7; 1,12; −0,02), (0,9; 1,05; −0,02), wieża (−0,75; 1,1/1,63/2,05/2,51; 0,5), ściany (±0,42; 0,98–1,05; −0,38), (−0,5; 1,05; −0,38), (0,34; 1,05; −0,38), za wysoko w klocek lub nad nim (0; 1,3; 0,08/−0,4/−0,75), stół przed klockiem (0; 0,92; 0,08) i pudło (1,9; 4,4; 0). Żadna trasa nie dała 3★. Najlepszy wynik to 2★.
- Celowanie (0,13; 1,18; −0,4) nie jest stracone. Ciężka kula ociera się o górę klocka i trafia w słoiki (120/120 tras z dwoma zaliczeniami po pierwszym strzale, 46/120 kończy się 3★).

## Trasy w trzech trybach

Celowania w zapisie binary32: klocek (0; 0,98; 0,08) to `0.0, 0.9800000190734863, 0.07999999821186066`, środkowa skrzynia wieży (−0,75; 1,63; 0,3) to `-0.75, 1.6299999952316284, 0.30000001192092896`. Każdą trasę uruchomiono na 9662 i na ID 156 w trybach Lite, Full bez HUD i Full z HUD. Wyniki 156 i 9662 są identyczne. Dla danej trasy wszystkie przebiegi dały te same pierwsze kontakty, te same zaliczenia i ten sam wynik. Full bez HUD i Full z HUD były identyczne co do klatki. Numery klatek po upadku wieży lub po trzecim strzale różnią się między Lite a Full o −26 do −12.

| Trasa | Pierwsze kontakty (Lite, klatka) | Zaliczenia | Wynik (Lite = Full = Full z HUD) |
| --- | --- | --- | --- |
| A: ciężka w klocek → skrzynia wieży | p01 (35), p08 (105) | p03 i p02, p10 | 3★, 2 strzały |
| E: ciężka w klocek → słoik na wieży (−0,75; 2,51; 0,3) | p01 (35), p10 (107) | p03 i p02, p10 | 3★, 2 strzały (identyczne co do klatki) |
| B: ciężka w odważnik → skrzynia wieży → ciężka w klocek | p06 (36), p08 (118), p01 (235) | p06, p10, p03 | 2★, 3 strzały |
| C: ciężka w skrzynię wieży → odważnik → ciężka w klocek | p08 (34), p06 (84), p01 (132) | brak, brak, p03 i p02 | gra trwa po 3 strzałach (2 z 3) |
| D: ciężka w lewą ścianę → skrzynia wieży → ciężka w klocek | p05 (37), p08 (105), p01 (222) | brak, p10, p03 i p02 | 2★, 3 strzały |

## Stabilność, podobieństwo i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły na 9662 i na 156. Maksymalne przesunięcie wyniosło 1,9 mm (poziomo) i 0,3 mm (pionowo), przechylenie 0,07°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (kopia agent155 dla 155 poziomów z `HEAD`) dla 9662: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 113 Switchback Screen (0,315), 107 (0,330) i 141 (0,335). Dla 141–155 odległości wynoszą od 0,335 (141) do 0,557 (142). Do 152 jest 0,377, a do 155 0,355.
- Receptura `level(156, …, percent(75), 5, (2, 3), …, balls={1: "heavy", 3: "heavy"})` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_156.json` i dopisał 156 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił. `data/worlds.json`: Alpine Trials obejmuje 141–156.
- `tests/gameplay/solutions.json`: nowy wpis 156 to trasa A z dokładnymi wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 156 zwycięstw na 3★ w 750 strzałach, 0 porażek, jeden brakujący hash (156). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `4b3bf302531b85ad` wpisano ręcznie. Wpis 156 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 16 węzłów na stronie. Zapisy z ukończonym 150–154 zostawiają 156 zablokowany. Zapis z ukończonym 155 wybiera grywalny 156. `test_data.gd` sprawdza zakres [141, 156]. Test `test_alpine_trials_continues_after_level_154` sprawdza teraz, że 155 nie kończy strony. Nowy test `test_progression.test_alpine_trials_continues_after_level_155` sprawdza stary zapis ograniczony do 155: wznowienie na 156, zachowane wyniki, monety i ulepszenie oraz to, że 156 kończy stronę.

Wyniki pełnego zestawu (`tools/sandbox.sh agent156 import && tools/ci/run_tests.sh /tmp/ssbox/agent156`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 81/81, 872 asercje |
| Menu | 329 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Stabilność kampanii | 156 poziomów, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Decyzja wymaga skojarzenia, że ciężka kula przesunie klocek, a klocek zepchnie słoiki. Opis poziomu mówi to wprost. Kadr Mobile (`r156.png` w archiwum) pokazuje pokrywki obu słoików nad klockiem. Czy gracz zrozumie to bez opisu, rozstrzygnie dopiero test na urządzeniu.
- Okno skutecznego celowania ciężką kulą w klocek jest szerokie: 54/54 celowań Lite i 25/25 Full dla y 0,95–1,12. Celowanie wyżej (y ≥ 1,3) przechodzi nad klockiem i nic nie zalicza.
- Po stracie pierwszej ciężkiej kuli gra prowadzi do 2★, bo trzecia kula też jest ciężka. Bez niej taki błąd kończyłby się porażką.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_156.tar.gz](alpine_level_156/receipts_156.tar.gz) (SHA-256 `ef14fb7921293702810df1617da55379d1cb81373f05a0a57f2b8a73cbcf73fa`, 548 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `p*.py`, `dq.py`, `screen.py`, `distance.py`, `g.py`, `sg.py`, `grids*.py`, `chain.sh`, `modes.sh`, `fullC.sh`, `rnd.sh`, `rs.py`, `solve.sh`, `stab.sh`), skrypty `measure.gd`, `probe.gd` i `rnd.gd`, fiksy 9501–9763 oraz surowe wyniki z `runs/` (siatki, losowe trasy, pomiary JSON, logi solwera, stabilności, powtórki i testów, kadr Mobile). Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_156`. Skrypty `.gd` umieść w prywatnej kopii repozytorium pod `tools/agent156/`, a fiksy w `tests/gameplay/levels/`.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent156/measure.gd -- 156 "0,0.98,0.08;-0.75,1.63,0.3" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent156/rnd.gd -- 156 60 100 "0.78,0.98,-0.02"
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 156 156
```
