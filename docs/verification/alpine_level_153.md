# Alpine Trials 153 · Burst Above the Glass

Kandydat laboratoryjny 9204 stał się poziomem 153, trzynastym na stronie Alpine Trials. Plik `level_153.json` jest taki sam jak `level_9204.json`, poza polami `id`, `title` i `design`. Z tyłu stołu (z = −0,35) stoi brama: dwie kolumny z trzech żelaznych odważników (x = ±0,45), na nich długa drewniana skrzynia, a na jej środku żelazny odważnik jako docisk. Żaden z tych elementów nie liczy się do celu. Na skrzyni stoją dwa słoiki (p11 przy x = −0,42 i p13 przy x = 0,42), a na docisku trzeci (p14). Dwa kolejne słoiki stoją z przodu na stole (p04 przy x = −0,85 i p05 przy x = 0,85, z = 0,3). Wewnątrz bramy stoi chroniona butelka coli p03, która nie liczy się do celu. Jej utrata oznacza porażkę. Cel to pięć słoików. Poziom ma 5 kul i progi 3★ ≤ 3 oraz 2★ ≤ 4. Trzecia kula to przyznana kula burst (`ball_sequence` {3: burst}). Pozostałe są zwykłe.

Decyzja dotyczy kolejności. Kula burst pojawia się dopiero w trzecim strzale i jednym wybuchem zrzuca wszystkie trzy słoiki z bramy. Zwykła kula zalicza na bramie najwyżej jeden słoik, a z przodu dokładnie jeden. Gracz, który zachowa bramę na trzeci strzał, wygrywa na 3★. Gracz, który zacznie od słoików na bramie, kończy na 2★ albo 1★. Strzał w środek bramy trafia chronioną butelkę i kończy się porażką.

Wszystkie pomiary wykonano w Godot 4.6 stable `89cea1439` na Linuksie (headless, `--fixed-fps 60`), na bazie `f0f0af1`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Jak powstał układ

Kandydatów sprawdzano najpierw statycznie (`screen.py` z pakietu agent152b, odległość od 1–152 tą samą sygnaturą co `distance.py`), a dopiero potem w Godocie. W 141–152 nie było kuli burst. Chroniony przedmiot wystąpił tylko w 146 i 149, i nigdy razem z przyznaną kulą.

| Rodzina (ID lab) | Pomysł | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| c1 (9250–9254) | Kula burst w pierwszym strzale, skupiska puszek i słoików | Na 9252 jeden burst w płytę lodu zaliczył wszystkie 5 celów. Na 9253 jedna zwykła kula zaliczyła całą piramidę 3 puszek. | Odrzucone: brak decyzji |
| c2 (9255–9258) | Burst i chroniona butelka na rzadkim układzie | Odległość 0,18–0,23 od 141, 149 i 107 | Odrzucone statycznie |
| c3 (9290–9293) | Brama z lodowych filarów, butelka pod bramą | Na 9293 zwykła kula w filar zawala bramę i zalicza 3 górne cele bez porażki. Na 9290 odległość 0,225 od 152. | Odrzucone: burst niepotrzebny |
| c4/c5 (9294–9299) | Brama z kolumn ze skrzyń, burst w trzecim strzale | Na 9294 w siatce 75 zwykłych strzałów w górny rząd 15 zaliczyło wszystkie 3 puszki. Na 9295 i 9299 takich strzałów było 7 i 8. Słoiki u góry (9297): 0 takich strzałów, ale zwykła kula w przednią puszkę odbija się w kolumnę i zrzuca 3 słoiki (4 zaliczenia jednym strzałem). | Odrzucone |
| c6 (9247–9249, 9259) | Węższa brama, przednie słoiki poza linią kolumn | Na 9247 przód zalicza dokładnie jeden słoik. 23 z 66 strzałów w górną skrzynię kolumny zrzuca wszystkie 3 górne słoiki. | Odrzucone: brama za słaba |
| c7–c10 (9260, 9268, 9269, 9274–9279, 9201–9203) | Kolumny z żelaznych odważników, belka lodowa | Kolumny są sztywne, ale lekka belka lodowa spada po trafieniu w jej czoło (pomiar `dbg_9268_sweep`). Na 9268 7 z 75 zwykłych strzałów zalicza 3 słoiki. Na 9201 z dociskiem w siatce 114 trafień w czoło belki takich strzałów było 10. Przy słoikach na odważnikach (9274) burst zaliczał 3 słoiki tylko w 18 z 63 celowań. | Odrzucone |
| c11 (9204, 9205) | Kolumny z odważników, długa skrzynia zamiast belki, docisk na środku | Patrz niżej | 9204 → poziom 153 |

## Pojedyncze strzały (Lite, 153)

Siatki dotyczą celowań w punkty świata. Te same siatki na 9204 dały identyczne liczby.

| Próba | Siatka | Wynik |
| --- | --- | --- |
| Zwykła kula w górny rząd | x od −0,7 do 0,7 co 0,1, y 2,1–2,7 (105); x od −0,5 do 0,5, y 2,7–3,1 (55); czoło skrzyni x od −0,45 do 0,45 co 0,05, y 1,95–2,2 (114) | 274 celowania, najwyżej jedno zaliczenie na strzał |
| Zwykła kula w przednie słoiki | x ∈ {±0,7; ±0,8; ±0,85; ±0,9; ±1,0}, y 0,9–1,3, z = 0,3 (50) | 36 razy dokładnie jeden słoik, 14 razy nic (y = 0,9 trafia stół). Nigdy więcej. |
| Zwykła kula w bramę | x od −0,7 do 0,7, y 1,0–1,9, z = −0,35 (77) | Na bramie nic nie spada. 12 trafień w środek (|x| ≤ 0,15, y ≤ 1,45) to porażka przez butelkę. |
| Burst w górę bramy po obu przednich słoikach | x od −0,6 do 0,6 co 0,15, y 2,1–2,7 (63) | 40 zwycięstw (3 słoiki naraz). Pozostałe trafiają czoło skrzyni przy y ≤ 2,3 lub z boku i zaliczają 1–2 słoiki. |
| To samo, środek | x od −0,15 do 0,15 co 0,05, y 2,3–2,9 (49) | 47 zwycięstw, 2 razy p11 i p13 (y = 2,3, x = ±0,15) |
| Burst między przednimi słoikami po dwóch strzałach w bramę | x od −0,4 do 0,4, y 0,85–1,2, z = 0,3 (20) | Nigdy oba słoiki. 5 razy porażka (wybuch rusza butelkę). |

Gdy na bramie zostały już tylko dwa słoiki, jedna zwykła kula może zaliczyć oba. Solwer znalazł taki strzał (p13 i p14 po zdjęciu p11). Najlepsza trasa bez wybuchu na pełnej bramie daje jednak 4 zaliczenia w trzech strzałach. Kula burst z przodu zalicza jeden słoik, bo przednie słoiki dzieli 1,7 m przy promieniu wybuchu 1,15 m. 3★ wymaga więc obu przednich słoików zwykłymi kulami i wybuchu na pełnej bramie.

## Trasy w trzech trybach

Celowania w zapisie binary32 BE: lewy przedni słoik `bf59999a3f8000003e99999a` (−0,85; 1,0; 0,3), prawy przedni `3f59999a3f8000003e99999a` (0,85; 1,0; 0,3), burst w bramę `0000000040266666beb33333` (0; 2,6; −0,35). Trasa B używa też `0000000040400000beb33333` (0; 3,0; −0,35), `bf00000040266666beb33333` i `3f00000040266666beb33333` (±0,5; 2,6; −0,35). Trasa E to `000000003f933333beb33333` (0; 1,15; −0,35). Każdą trasę uruchomiono na 9204 i na ID 153 w trybach Lite, Full bez HUD i Full z HUD. Wszystkie 24 przebiegi dały dla danej trasy te same kontakty kuli, klatki, zaliczenia i wynik. Pozycje ocalałych brył różniły się o najwyżej 0,4 mm na trasach A i B. Na trasie C różnica 6,8 mm dotyczyła odważnika leżącego już za stołem.

| Trasa | Kontakty kuli (klatka) | Zaliczenia | Wynik |
| --- | --- | --- | --- |
| A: lewy przedni → prawy przedni → burst w bramę | p04 (34), p05 (110), docisk p12 (190) | p04, p05, potem p11 i p13 (237) oraz p14 (258), wszystkie rozbite | Zwycięstwo, 3★, 3 strzały, 2 kule w zapasie |
| B: p14 → p11 → burst w p13 → lewy przedni → prawy przedni | p14 (39), p11 (111), p13 (165), p04 (215), p05 (291) | po jednym słoiku na strzał | Zwycięstwo, 1★, 5 strzałów |
| C: lewy przedni → p14 → burst w bramę → prawy przedni | p04 (34), p14 (115), p12 (187), p05 (284) | p04, p14, potem p11 i p13 (234), p05 | Zwycięstwo, 2★, 4 strzały |
| E: zwykła kula w środek bramy | butelka p03 (36) | brak | Porażka po pierwszym strzale |

W trybach Full gra po zwycięstwie kończyła się z `Engine.time_scale` = 0,35, czyli ze standardowym spowolnieniem.

## Solwer, stabilność i podobieństwo

- Standardowy solwer (`slow_solvability.gd`, Lite) nie znalazł 3★. Z domyślną wiązką 3 na wersji z liczoną butelką wynik to 3/5 (455 symulacji). Z `SOLVE_BEAM=6` na ostatecznym układzie wynik to 4/5 (779 symulacji). Solwer wybiera najpierw słoiki na bramie, bo każdy strzał daje tam co najmniej tyle zaliczeń, co z przodu. Wartość wybuchu widać dopiero w trzecim strzale. 3★ potwierdza zapisana trasa A i siatki wyżej, a nie solwer.
- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły na 9204 i na 153. Maksymalne przesunięcie wyniosło 0,58 mm, przechylenie 0,02°. Nic nie zostało uszkodzone ani usunięte, a stan końcowy to READY.
- `distance.py` (kopia agent153, porównanie ze 152 poziomami z `HEAD`) dla `level_153.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 62 Paperweights (0,316), 107 Keep the Crate (0,339) i 113 Switchback Screen (0,344). Dla 141–152 odległości wynoszą od 0,377 (149) do 0,595 (144). Do 152 odległość wynosi 0,527.

## Integracja i powtórki

- Receptura `level(153, …, balls={3: "burst"})` w `tools/gameplay/level_recipes.py`. Butelka ma flagi `!^` (nie liczy się, chroniona), tak jak chroniony słoik w 149. `layout_tool.py build` zapisał `data/levels/level_153.json` i dopisał 153 do `level_plan.json` i `index.json` (z `ball_sequence`). Żaden inny plik poziomu się nie zmienił. Narzędzie zgłosiło `ok` dla 153.
- `data/worlds.json`: Alpine Trials obejmuje 141–153.
- `tests/gameplay/solutions.json`: nowy wpis 153 to trasa A z dokładnymi wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 153 zwycięstwa na 3★ w 744 strzałach, 0 porażek, jeden brakujący hash (153). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `6c5adfdff17d35dc` wpisano ręcznie, bez `merge_solutions.py --stamp`. Wpis 153 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 13 węzłów na stronie. Zapis z ukończonym 150 i 151 zostawia 153 zablokowany. Zapis z ukończonym 152 wybiera grywalny 153. `test_data.gd` sprawdza zakres [141, 153]. Nowy test `test_progression.test_alpine_trials_continues_after_level_152` sprawdza stary zapis ograniczony do 152: wznowienie na 153, zachowane wyniki, monety i ulepszenie oraz to, że 153 kończy stronę. Test dla 151 sprawdza teraz, że 152 prowadzi do 153.

Wyniki pełnego zestawu (`tools/sandbox.sh agent153 import && tools/ci/run_tests.sh /tmp/ssbox/agent153`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 78/78, 812 asercji |
| Menu | 254 sprawdzenia, 0 błędów |
| Hashe poziomów | 153 poziomy aktualne |
| Stabilność | 153 poziomy, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Stockowy solwer nie rozwiązuje 153 na 3★ (patrz wyżej). Jeśli zestaw wymaga rozwiązania znalezionego przez solwer, poziom potrzebuje wyjątku albo solwera, który planuje pod przyznane kule.
- Opis poziomu mówi wprost, że trzecia kula to burst i że bramę trzeba zostawić na nią. Czy gracz to zauważy w HUD przed pierwszym strzałem, rozstrzygnie dopiero test na urządzeniu.
- Wybuch trafiający czoło skrzyni z boku (y ≤ 2,3) zostawia słoik na docisku. Okno dla 3★ to celowanie w górę bramy, czyli w docisk lub słoiki.
- Nie było kadrów renderera Mobile dla 153 ani testu na Androidzie lub iOS.

## Odtworzenie

Archiwum [receipts_153.tar.gz](alpine_level_153/receipts_153.tar.gz) (SHA-256 `81ceba18b020724c945a50ce6c0f89ea55bc0052748e6b55a65dd9f402f0694c`) zawiera skrypty `measure.gd` i `probe.gd`, wrappery, `screen.py`, `distance.py`, receptury c1–c11, fiksy 92xx, surowe wyniki JSON i siatki, logi stabilności, solwera, powtórki i testów oraz `NOTES.md`. Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_153`. Skrypty `measure.gd` i `probe.gd` umieść w prywatnej kopii repozytorium pod `tools/agent153/`, a fiksy w `tests/gameplay/levels/`. Potem uruchom:

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent153/measure.gd -- 153 "-0.85,1.0,0.3;0.85,1.0,0.3;0,2.6,-0.35" fullhud A
```

Trzeci argument przyjmuje wartości `lite`, `full` (bez HUD) lub `fullhud`.
