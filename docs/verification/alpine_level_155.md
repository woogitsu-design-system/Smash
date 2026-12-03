# Alpine Trials 155 · Wait for the Turn (lab 9438)

Kandydat laboratoryjny 9438 został poziomem 155 „Wait for the Turn”, piętnastym na stronie Alpine Trials. Plik `level_155.json` jest taki sam jak `level_9438.json`, poza polami `id`, `title` i `design`. Poziom łączy pomost z poziomu 154 z obrotnicą 90°. Przy starcie pomost stoi bokiem do działa, a otwiera się dopiero po pierwszym obrocie.

Wszystkie pomiary wykonano w Godot 4.6 stable `89cea1439` na Linuksie (headless, `--fixed-fps 60`), na bazie `c9b62b4`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu. [Poziom 154](alpine_level_154.md#154--free-the-outer-leg-lab-9347) · [Laboratorium obrotnicy](../agents/turntable_lab.md)

## Układ i decyzja

Pomost z poziomu 154 jest obrócony o 90°. Przy kącie 0° długa drewniana skrzynia leży wzdłuż osi z (x = 0, z = −0,54) na dwóch słupkach z lodu: przednim p01 (z = −0,2) i tylnym p02 (z = −0,88). Na skrzyni stoją dwa liczące się żelazne odważniki p13 i p14. Szczelinę między słupkami wypełnia mała drewniana skrzynka p03. Kolumna z trzech małych skrzynek (x = 0,37, z = −0,3) stoi obok przedniego słupka. Druga taka kolumna stoi przed czołem pomostu (x = 0, z = 0,25) i zasłania je od strony działa. Dwa liczące się słoiki stoją na stole: `jam_orange` p05 (−0,6; 0,3) i `jam_blue` p06 (0,55; 0,5). Kolumny, słupki i skrzynie się nie liczą. Cel to 75% z czterech przedmiotów, czyli trzy (`remove_percent`, `required` 3). Poziom ma 5 zwykłych kul, progi 3★ ≤ 2 i 2★ ≤ 3 oraz `turn_step_degrees` 90.

Po każdym strzale stół obraca się o 90°. Po pierwszym obrocie pomost leży tak jak na poziomie 154. Zewnętrzny słupek p02 stoi wtedy z przodu po lewej (−0,88; 0), a kolumna z boku usztywnia wewnętrzny słupek od tyłu. Kula w p02 wybija go, a oba odważniki zsuwają się za lewą krawędź stołu (dwa zaliczenia). Przy 0° pomostu nie da się zwolnić. Strzał w przednią kolumnę, w czoło pomostu albo w odważniki z góry nic nie zalicza. Wygrywa więc słoik przy 0° i zewnętrzny słupek przy 90°: 3★ w dwóch strzałach. Stracone pierwsze otwarcie zostawia na drugi strzał (przy 90°) najwyżej dwa zaliczenia, a to za mało na 3★. Taka trasa kończy się na 2★ (słupek przy 90°, słoik przy 180°). W 151–154 obrotnicy nie było. Ostatnio była na 145 i 149, ale nigdy z podporą, którą odsłania dopiero obrót.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| 9401, 9402 | Strzał z odbiciem (kula bounce) do schowanego słoika | Zwykła kula też trafiała do kieszeni (3/15, bounce 2/15) | Odrzucone |
| 9410–9413 | Obrotnica 90° i pomost 154 obrócony wzdłuż z (9411 bez obrotu) | Przy 0° strzały w bok przedniego słupka zrzucały odważniki za tylną krawędź (2 i 3 zaliczenia, 9412) | Szczelina do zamknięcia |
| 9414–9416 | Geometria 154 obrócona, mała skrzynka w szczelinie, 3 słoiki | 9415: przy 0° 94 celowania w pomost bez zaliczenia odważnika, słoik i zewnętrzny słupek przy 90° 19/20 razy 3★. Odległość 0,271 (116). 9416 (szersza skrzynka): 12/20 | Za blisko 116 |
| 9417–9422 | Warianty z trzema słoikami | Podwójne zaliczenia słoików i słoiki trącane przez odbity pomost | Odrzucone |
| 9423 | Dwa słoiki, kolumna z 3 odważników | Odległość 0,315. Przy 0°: przód 0/40, tył 1/30, boki 1/24 | Kierunek działa |
| 9430, 9431 | Kostka lodu w szczelinie | Strzały w przedni słupek zwalniały pomost już przy 0° (9/40 razy 2) | Odrzucone |
| 9434 | Kolumna z 2 odważników, słoiki bliżej środka | Odległość 0,291 (116) | Za blisko |
| 9435 | Kolumna z 3 małych skrzynek | Odległość 0,307. Solwer Lite, real-scene i wiązka 6: słoik, potem słupek przy 90°. Narzucone otwarcie w przedni słupek (0; 1,3; −0,1) dało jednak 3★ w 11/120 tras. Drugi strzał w `jam_blue` przy 90° ocierał się o poluzowany słupek. | Odrzucone |
| 9436 | 9435 z `jam_blue` przesuniętym do (0,55; 0,5) | Odległość 0,311. Narzucone otwarcia (−0,08; 1,3; −0,1) i (−0,2; 1,15; −0,88) dały 3★ w 13/120 i 5/120 tras. Sonda: kula w przedni słupek przy 0° wypycha szereg słupek–skrzynka–słupek do tyłu, a słupek wylatuje. Pomost wali się powoli, także po werdykcie i w czasie obrotu. p11 spada, a p10 zsuwa się na `jam_orange`. Te zaliczenia trafiają do drugiego strzału. | Odrzucone |
| 9437 | 9436 i kolumna z 3 odważników przed czołem pomostu | Odległość 0,288 (116) | Za blisko |
| 9438 | 9436 i kolumna z 3 małych skrzynek przed czołem pomostu | Patrz niżej | 9438 → poziom 155 |

## Siatki pojedynczych strzałów (Lite, 9438)

Siatki przy 0° kończą się celowym pudłem (1,9; 4,4; 0). Dzięki temu zaliczenia z powolnego zawalenia po werdykcie też są widoczne.

| Próba | Siatka | Wynik |
| --- | --- | --- |
| Czoło pomostu przy 0° | x od −0,2 do 0,2, y 0,95–2,15, z = −0,1 (40) | 40 × 0 |
| Tylny słupek z boku przy 0° | x ∈ {±0,12; ±0,2; ±0,3}, y 0,95–2,0, z = −0,88 (30) | 27 × 0, 3 × 1 (słoik po odbiciu) |
| Boki szczeliny przy 0° | x ∈ {±0,27; ±0,35; ±0,45}, y 0,95–1,6, z = −0,5 (24) | 13 × 0, 11 × 1 (słoik) |
| Przednia kolumna przy 0° | x od −0,2 do 0,2, y 0,95–1,95, z = 0,43 (30) | 28 × 0, 2 × 1 (słoik) |
| Słupek zewnętrzny przy 90° po słoiku p05 | x ∈ {−0,83; −0,88; −0,93}, y 0,95–1,35, z = 0,1 (15) | 15 × 3★ |
| To samo w trybie Full | te same 15 celowań | 14 × 3★. Przy (−0,83; 1,35) spadł tylko p14 (Lite: 3★) |
| Słupek wewnętrzny, góra, kolumna, pod pomostem przy 90° po słoiku | 36 + 10 + 9 + 16 celowań | zawsze 1 zaliczenie (tylko słoik) |
| Po straconym otwarciu przy 0° (kolumna (0; 1,3; 0,43), góra (0; 2,02; −0,3), szczyt kolumny (0; 1,75; 0,43)): siatki przy 90° | O 15, I 36, T 10, B 9, U 16 i po 25 celowań w każdy słoik w jego pozycji przy 90° (3 × 136) | najwyżej 2 zaliczenia, nigdy 3 |

Żaden strzał przy 0° nie zaliczył odważnika ani w swoim strzale, ani po pudle.

## Ucieczki: solwer i losowe trasy

- Standardowy solwer (`slow_solvability.gd`) na 9438 wygrał 3★ w dwóch strzałach. Każda wersja zaczynała od słoika p05, a kończyła zewnętrznym słupkiem przy 90°. Lite: (−0,71; 0,97; 0,30) → (−0,88; 1,11; 0), 270 symulacji. Real-scene (`SOLVE_REAL=1`): (−0,71; 0,97; 0,30) → (−0,97; 1,11; 0). `SOLVE_BEAM=6`: (−0,60; 0,97; 0,30) → (−0,88; 1,11; 0), 468 symulacji. Na ID 155 solwer Lite dał tę samą trasę co na 9438.
- Losowe trasy (`rnd.gd` w stylu F9: losowa bryła na stole, 5 punktów celowania, bieżąca poza) bez narzuconego otwarcia: 240 tras (120 po wszystkich bryłach, 120 tylko po liczących się). Żadna nie dała 3★, choć 77 zaczęło się od słoika.
- Losowe trasy po narzuconym straconym otwarciu: 17 otwarć po 120 tras, razem 2040. Były to czoło pomostu (0; 1,1/1,3/1,6; −0,1), (±0,05–0,08; 1,2–1,35; −0,1), góra (0; 2,02; −0,3), (0; 2,1; −0,78), (−0,25; 1,8; −0,5), tylny słupek z boku (±0,2; 1,15; −0,88), (0,3; 1,45; −0,88) i przednia kolumna (0; 1,0/1,75; 0,43), (±0,15; 1,35–1,5; 0,43), (0; 1,95; 0,3). Żadna trasa nie dała 3★. Najlepszy wynik to 2★. To ten sam zestaw, który na 9435 i 9436 dawał ucieczki, plus nowe celowania w kolumnę.
- Celowanie w boczną kolumnę (0,37; 1,2; −0,2) nie jest stracone. Kula odbija się w `jam_blue` (120/120 zaliczeń w pierwszym strzale), a 4/120 tras kończy się 3★.

## Trasy w trzech trybach

Celowania w zapisie binary32 BE: słoik p05 `bf19999a3f7851ec3e99999a` (−0,6; 0,97; 0,3), zewnętrzny słupek przy 90° `bf6147ae3f9333333dcccccd` (−0,88; 1,15; 0,1). Pozostałe: p06 (0,55; 0,97; 0,5), przednia kolumna (0; 1,3; 0,43), góra (0; 2,02; −0,3), p05 przy 180° (0,6; 0,97; −0,3). Każdą trasę uruchomiono na 9438 i na ID 155 w trybach Lite, Full bez HUD i Full z HUD. Wyniki 155 i 9438 są identyczne. Dla danej trasy wszystkie przebiegi dały te same pierwsze kontakty, te same zaliczenia i ten sam wynik. Full bez HUD i Full z HUD były identyczne co do klatki. Numery klatek po zwolnieniu różnią się między Lite a Full o −19 do +70.

| Trasa | Pierwsze kontakty (Lite, klatka) | Zaliczenia | Wynik (Lite = Full = Full z HUD) |
| --- | --- | --- | --- |
| A: p06 → zewnętrzny słupek przy 90° | p06 (33), p02 (158) | p06, p14, p13 | 3★, 2 strzały (identyczne co do klatki) |
| E: p05 → zewnętrzny słupek przy 90° | p05 (33), p02 (146) | p05, p14, p13 | 3★, 2 strzały |
| B: kolumna → zewnętrzny słupek → p05 przy 180° | p09 (34), p02 (125), p05 (295) | brak, p14 i p13, p05 | 2★, 3 strzały |
| C: góra → zewnętrzny słupek → p05 przy 180° | p12 (34), p02 (198), p05 (351) | brak, p14 i p13, p05 | 2★, 3 strzały |

## Stabilność, podobieństwo i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły na 9438 i na 155. Maksymalne przesunięcie wyniosło 1,5 mm (poziomo) i 0,6 mm (pionowo), przechylenie 0,09°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (kopia agent153 dla 154 poziomów z `HEAD`) dla 9438: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 114 Jam Switchyard (0,308), 151 (0,308) i 116 (0,332). Dla 141–154 odległości wynoszą od 0,308 (151) do 0,544 (145). Do 154 jest 0,402.
- Receptura `level(155, …, percent(75), 5, (2, 3), …, turn_step_degrees=90)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_155.json` i dopisał 155 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił. `data/worlds.json`: Alpine Trials obejmuje 141–155.
- `tests/gameplay/solutions.json`: nowy wpis 155 to trasa E z dokładnymi wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 155 zwycięstw na 3★ w 748 strzałach, 0 porażek, jeden brakujący hash (155). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `c0a6331365569e82` wpisano ręcznie. Wpis 155 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 15 węzłów na stronie. Zapisy z ukończonym 150–153 zostawiają 155 zablokowany. Zapis z ukończonym 154 wybiera grywalny 155. `test_data.gd` sprawdza zakres [141, 155]. Test `test_alpine_trials_continues_after_level_153` sprawdza teraz, że 154 nie kończy strony. Nowy test `test_progression.test_alpine_trials_continues_after_level_154` sprawdza stary zapis ograniczony do 154: wznowienie na 155, zachowane wyniki, monety i ulepszenie oraz to, że 155 kończy stronę.

Wyniki pełnego zestawu (`tools/sandbox.sh agent155 import && tools/ci/run_tests.sh /tmp/ssbox/agent155`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 80/80, 852 asercje |
| Menu | 302 sprawdzenia, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Decyzja wymaga odczytania, że pomost otworzy się po obrocie. Opis poziomu mówi to wprost. Czy gracz zrozumie to z kadru i animacji obrotu, rozstrzygnie dopiero test na urządzeniu.
- W trybie Full jedno z 15 celowań w zewnętrzny słupek (−0,83; 1,35; 0,1), czyli górny wewnętrzny róg, zrzuciło tylko jeden odważnik. Lite dał tam 3★. Środek słupka działa w obu trybach.
- Celowanie w boczną kolumnę przy 0° odbija kulę w `jam_blue`. To dobra strona (zaliczenie), a nie ucieczka.
- Nie było kadrów renderera Mobile dla 155 ani testu na Androidzie lub iOS.

## Odtworzenie

Archiwum [receipts_155.tar.gz](alpine_level_155/receipts_155.tar.gz) (SHA-256 `6b1e687f164a685be57aa6afb13dfff3de4c4d83e215d915646c35f0d116063b`) zawiera `NOTES.md`, narzędzia z `lab/` (`screen.py`, `distance.py`, `g.py`, `bat90.sh`, `grid0m.sh`, `wrong90.sh`, `chain3.sh`, `modes3.sh`, `rnd.sh`, `rs.py`, `sm.py`, receptury `t*.py`), skrypty `measure.gd`, `probe.gd` i `rnd.gd`, fiksy 9401–9438 oraz surowe wyniki z `runs/` (siatki, losowe trasy, pomiary JSON, logi solwera, stabilności, powtórki i testów). Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_155`. Skrypty `.gd` umieść w prywatnej kopii repozytorium pod `tools/agent155/`, a fiksy w `tests/gameplay/levels/`. Ścieżki w skryptach `lab/` wskazują `/tmp/agent155`. Przykład:

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent155/measure.gd -- 155 "-0.6,0.97,0.3;-0.88,1.15,0.1" fullhud E
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent155/rnd.gd -- 155 60 100 "0,1.3,0.43"
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 155 155
```
