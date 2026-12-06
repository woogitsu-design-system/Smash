# Harbor Load Line 181 · Below the Line (lab 45163)

Kandydat laboratoryjny 45163 został poziomem 181 „Below the Line”, pierwszym poziomem rozdziału 10 i nowej, dziesiątej strony mapy „Harbor Load Line” (id `harbor_load_line`). To pierwszy poziom kampanii z celem `lower_height` z [Etapu 0](harbor_etap0.md). Lista produktów w `level_181.json` jest identyczna z `level_45163.json`. Różnią się tylko pola `id`, `title` i `design`. Strona używa istniejącej scenerii Harbor, jej muzyki, skórki stołu i palety.

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) przez `tools/sandbox.sh`, na bazie `9a685c7` (PR #124). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Cel: `lower_height`, wszystkie 4 liczące się przedmioty, lina na y 1,7. Poziom ma 5 zwykłych kul, progi 3★ ≤ 2 i 2★ ≤ 3, bez obrotnicy i bez chronionego przedmiotu. 11 obiektów.

- **Grupa A (z prawej, x 0,6; z 0,1).** Nieliczący się słupek: żelazny odważnik p01 i blok pianki p04 (`marshmallow_block`). Na nim liczący się `ring_toss_crate` p08, obrócony o 90° (szczyt 1,90). Na skrzynce liczące się pudełko z pluszakiem p10 (`plush_box`), przesunięte do przodu na z 0,32, nad wystającą część skrzynki (szczyt 2,36).
- **Grupa B (z lewej, x −0,6; z 0,1).** Ten sam słupek (p02, p05), liczący się `ring_toss_crate` p09 (szczyt 1,90). Na nim liczący się kubeł waty cukrowej p11 (`cotton_candy_tub`), przesunięty na zewnątrz na x −0,82 (szczyt 2,42).
- **Przegroda.** Pośrodku (0; 0,1) stoją trzy nieliczące się odważniki obrócone o 90° (p03, p06, p07), na tej samej głębokości co grupy.

Lina (1,7) przecina obie skrzynki: na starcie każdy liczący się przedmiot ma szczyt nad liną (najniższy 1,90), a reguła loadera `0,80 + 0,05 < 1,7 < 2,42` jest spełniona.

- **Kula nisko w słupek** (w skrzynkę albo w piankę pod nią) zabiera całą grupę: skrzynka i przedmiot z góry spadają razem. Część ląduje na stole pod liną i liczy się jako opuszczona, reszta spada ze stołu i liczy się jako usunięta.
- **Kula w przedmiot na górze** zabiera tylko jego. Skrzynka zostaje na słupku nad liną i potrzebuje drugiej kuli.
- Przegroda, odważniki u podstaw, stół i pudło niczego nie zaliczają (poza rzadkimi przypadkami, opisanymi niżej).

Trasa na 3★ to po jednej kuli w dolną część każdego słupka, w dowolnej kolejności. Każde inne otwarcie zostawia dwie grupy na dwa strzały i daje najwyżej 2★. Lekcja jest jedna: „w podstawę, nie w szczyt”.

### Baterie celowań (Lite, kula wystrzelona po READY)

| Cel | Celowania | Wynik |
| --- | ---: | --- |
| A, skrzynka (siatka x ±0,15, y ±0,12) | 35 | 33 cała grupa (11 z przedmiotem opuszczonym na stół), 2 sama skrzynka: dokładny środek (0,6; 1,68; 0,1) i (0,65; 1,68; 0,1) |
| A, pluszak | 20 | 20 sam pluszak |
| A, pianka pod skrzynką | 21 | 20 cała grupa (15 z opuszczonym), 1 częściowo |
| B, skrzynka | 35 | 34 cała grupa, 1 sama skrzynka |
| B, wata cukrowa | 20 | 20 sama wata |
| B, pianka pod skrzynką | 15 | 13 cała grupa (7 z opuszczonym), 2 sama wata |

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| e1 45001–45006 | Szkic z projektu: paczki na słupku, szklany słoik jako dolny liczący się | Szklany dolny przedmiot pęka, a przedmiot z góry zostaje w powietrzu uśpiony. Cienki górny przedmiot (`cookie_pack`): kula w niego trafia w krawędź skrzynki | Odrzucone |
| e2 45011–45014 | Dwie grupy: odważnik + skrzynka + paczka/pluszak, lina 1,5 | Decyzja czysta w obu grupach (A 24/25, B 25/25), odległość 0,293 | Za blisko |
| e3–e5 45021–45052 | Słupki dwuwarstwowe, galaretka (`jelly_block`) pod skrzynką | Odległość 0,34–0,35. Kula w galaretkę też opuszcza grupę | Rodzina |
| 45064 | e5 z liną 1,7 | Galaretka (odbicie 0,55) odbija kulę przez stół w drugą grupę: zwycięstwo jednym strzałem w 1–9 celowaniach | Odrzucone |
| e7, e8 45071–45084 | Inne pozycje grup, słupki z pianki | Kula ślizga się po narożniku skrzynki i leci w drugą grupę | Odrzucone |
| e9 45091 | Przegroda z trzech odważników między grupami | 0 strzałów na dwie grupy w gęstym skanie i siatce. Kula w środek skrzynki B zostawia watę na słupku (4/35) | Kandydat |
| e10–e12 45101–45125 | Warianty B; wata przesunięta na x −0,82 | B 35/35. Ale na trasach nic nie zostaje na stole: wszystko spada (gra jak `remove_count`, lina tylko ozdobą) | Odrzucone |
| e13 45131–45134 | Liczący się odważnik jako ładunek | Kula i tak spycha odważnik ze słupka | Odrzucone |
| e14 45141–45144 | Grupy przesunięte do przodu (z 0,1), przegroda z tyłu (z −0,1) | Około połowy strzałów w podstawę opuszcza przedmiot na stół. Przegroda z tyłu przepuszcza odbicia: 2/391 i 11/1476 strzałów na dwie grupy | Odrzucone |
| e15 45151–45154 | Przegroda na głębokości grup | 0 strzałów na dwie grupy | Kandydat |
| e16 45161–45164 | Pluszak przesunięty do przodu nad wystającą część skrzynki | Kula w środek skrzynki A zostawiała pluszaka na słupku; teraz 2/35. Więcej opuszczeń (A, pianka 15/21) | **Kandydat 45163** |

## Solwer i losowe trasy

- Solwer Lite na 45163: wiązki 1, 2, 3 i 6 oraz real-scene (wiązka 6) wygrywają na 3★ w dwóch strzałach. Najmniejsza wygrywająca wiązka to 1. Trasy: wiązka 1 i 3 (−0,60; 1,40; 0,10) → (0,60; 1,22; 0,10), wiązka 2 (−0,60; 1,40; 0,10) → (0,60; 1,81; 0,10), wiązka 6 (0,60; 1,40; 0,10) → (−0,60; 1,22; 0,10), real-scene (0,60; 1,31; 0,10) → (−0,60; 1,22; 0,10). Zawsze otwiera skrzynka albo pianka, nigdy przedmiot z góry. Dobre otwarcie jest więc najlepszym zachłannym otwarciem.
- Na poziomie 181 (`slow_solvability.gd`, domyślna wiązka 3): 3★ w 2 strzałach, 205 symulacji, ta sama trasa co wiązka 1.
- Z limitem 1 strzału (fiks 45663, 3★ ≤ 1) solwer nie wygrywa z wiązką 1, 2, 3, 6 ani 16. Najlepiej 2/4.
- 200 losowych tras bez wymuszenia (opóźnienie 5 klatek po READY), celowanie w liczące się przedmioty: 57 × 3★, 98 × 2★, 45 × 1★, 0 porażek. Celowanie we wszystkie przedmioty: 19 × 3★, 24 × 2★, 48 × 1★, 109 porażek (kule wydane na odważniki i przegrodę).
- 11 wymuszonych złych otwarć po 80 losowych kontynuacji, osobno z celowaniem w liczące się i we wszystkie przedmioty (1760 kontynuacji): pluszak (dwa celowania i środek), wata (dwa celowania), szczyt i dół przegrody, pudło, odważnik A, odważnik B, stół. Wynik: 0 tras na 3★. Celowanie w liczące się dało po każdym otwarciu 16–49 tras na 2★, celowanie we wszystkie 2–15.

| Otwarcie | Liczące się: 2★ / 1★ / 0★ | Wszystkie: 2★ / 1★ / 0★ |
| --- | --- | --- |
| pluszak (0,6; 2,21; 0,32) | 45 / 35 / 0 | 8 / 25 / 47 |
| wata (−0,82; 2,24; 0,1) | 31 / 49 / 0 | 8 / 17 / 55 |
| pluszak wyżej (0,6; 2,3; 0,32) | 46 / 34 / 0 | 15 / 18 / 47 |
| wata wyżej (−0,82; 2,32; 0,1) | 39 / 41 / 0 | 10 / 21 / 49 |
| środek pluszaka (0,6; 2,13; 0,32) | 34 / 46 / 0 | 7 / 31 / 42 |
| szczyt przegrody (0; 1,75; 0,1) | 18 / 61 / 1 | 2 / 24 / 54 |
| dół przegrody (0; 1,0; 0,1) | 19 / 61 / 0 | 6 / 25 / 49 |
| pudło (1,9; 4,4; 0) | 23 / 56 / 1 | 5 / 23 / 52 |
| odważnik A (0,6; 0,98; 0,1) | 49 / 31 / 0 | 8 / 22 / 50 |
| odważnik B (−0,6; 0,98; 0,1) | 41 / 39 / 0 | 10 / 25 / 45 |
| stół (0; 0,85; 0,7) | 16 / 64 / 0 | 8 / 24 / 48 |

Strzał w odważnik u podstawy czasem zalicza jeden przedmiot (w losowych seriach zawsze jeden, w trasie ręcznej w Full A opuszcza pluszaka, B nic).

- Ręcznie (Full) po każdym złym otwarciu: szczyt i dół przegrody, pudło, stół, odważnik A, odważnik B, środek pluszaka, wata wyżej, pluszak (trasa W) i wata (trasa W2), a potem A (0,6; 1,40; 0,1) i B (−0,6; 1,40; 0,1). Każda dała 2★ w 3 strzałach. Nie ma chronionego przedmiotu, a pięć kul daje dwa zapasowe strzały, więc żaden pojedynczy strzał nie przegrywa poziomu.

## Skany

Liczba celowań zabierających dwie całe grupy jednym strzałem (i celowań z co najmniej 3 zaliczeniami):

| Skan | Celowania | Dwie grupy | ≥ 3 zaliczenia |
| --- | ---: | ---: | ---: |
| gęsty 0,1 m, strzał 1 | 391 | 0 | 0 |
| gęsty 0,1 m, strzał 2 (po pudle) | 391 | 0 | 0 |
| przesunięty o pół kroku (OX 0,05, OY 0,075) | 391 | 0 | 0 |
| po otwarciu w A | 391 | 0 | 0 |
| po otwarciu w B | 391 | 0 | 0 |
| siatka 0,05 m, `PROBE_DELAY=5`, strzał 1 | 1476 | 0 | 0 |
| siatka 0,05 m, `PROBE_DELAY=5`, strzał 2 | 1476 | 0 | 0 |

## Trasy w trzech trybach i werdykty

| Trasa | Pierwsze kontakty (klatka Lite / Full) | Postęp po strzałach | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| R3 (zapisana): pianka A (0,6; 1,31; 0,1) → pianka B (−0,6; 1,31; 0,1) | p04 (34 / 34), p05 (151 / 148) | 2, 4 | 3★, 2 strzały |
| R1 (solwer): B (−0,6; 1,40; 0,1) → A (0,6; 1,22; 0,1) | p05 (34 / 34), p04 (125 / 128) | 2, 4 | 3★, 2 strzały |
| R2: A (0,6; 1,40; 0,1) → B (−0,6; 1,22; 0,1) | p04 (34 / 34), p05 (134 / 148) | 2, 4 | 3★, 2 strzały |
| W: pluszak (0,6; 2,21; 0,32) → A → B | p10 (35 / 35), p04 (119 / 119), p05 (269 / 232) | 1, 2, 4 | 2★, 3 strzały |
| W2: wata (−0,82; 2,24; 0,1) → B → A | p11 (36 / 36), p05 (117 / 117), p04 (220 / 231) | 1, 2, 4 | 2★, 3 strzały |

- Full i Full z HUD są identyczne co do klatki na wszystkich trasach, łącznie ze zbiorami `removed` i `lowered` w każdym werdykcie.
- Pierwsze kontakty, postęp po każdym strzale i gwiazdki są takie same we wszystkich trzech trybach.
- Na trasie R3 zbiory też są identyczne w trzech trybach: po strzale 1 usunięty p10, opuszczony p08; po strzale 2 usunięte p10 i p11, opuszczone p08 i p09. Dlatego R3 jest trasą zapisaną w `solutions.json`.
- **Odstępstwo.** Na trasach R1, R2 i W2 Lite i Full różnią się podziałem na usunięte i opuszczone. Ten sam przedmiot w jednym trybie zostaje na stole pod liną, a w drugim spada ze stołu: R1 strzał 2 skrzynka p08 (Full opuszczona, Lite usunięta), R2 strzał 2 skrzynka p09 i wata p11 (Full: p09 usunięta, p11 opuszczona; Lite odwrotnie), W2 strzał 2 skrzynka p09 (Full opuszczona, Lite usunięta). Postęp i gwiazdki się nie zmieniają, bo oba sposoby się liczą. Lite rozjeżdża się z Full już po pierwszym strzale (np. R1: p09 leży na (−0,53; 0,99; −0,50) w Lite i (−0,56; 1,00; −0,74) w Full), tak jak na 161–180 klatki zaliczeń różniły się o kilka klatek.
- **Werdykt w spoczynku.** W żadnym werdykcie na 15 przebiegach (5 tras × 3 tryby) nie było liczącego się, jeszcze niezaliczonego przedmiotu w ruchu (> 0,12 m/s albo > 0,35 rad/s). Poruszały się tylko przedmioty już usunięte przez tracker, toczące się po pomoście albo w wodzie. Najdłuższe rozstrzyganie strzału trwało 2,68 s (W2 Full, strzał 3), daleko od limitu 4 + 2 s.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 45163: 11 obiektów, przesunięcie 3,6 mm w poziomie i 2,4 mm w pionie, przechył 0,23°, w laboratorium największe przesunięcie 4,34 mm. Nic nie zostało usunięte ani uszkodzone. Skrzynki stoją 0,20 m nad liną, więc nic nie zalicza się bez strzału.
- `distance.py` (180 poziomów z `c415729`): najbliższe są 67 (0,338), 180 (0,341), 160 (0,344), 176 (0,350) i 163 (0,356). Narzędzie nie uwzględnia typu celu ani liny.
- `brown_share.py 181`: 0 % brązowych (11 kolorowych elementów).
- Kadr Mobile 540 × 960 (`tools/gameplay/render_level.sh 181`, `render/r181.jpg` w archiwum): widać wszystkie cztery liczące się przedmioty (watę i pluszaka na górze, dwie skrzynki z butelkami). Lina to cienki ciemnobrązowy pierścień, który przecina obie skrzynki na wysokości ich górnej połowy. Licznik pokazuje 0/4, pod nim baner „Bring the cargo below the rope”. Po strzale w A (`render/r181_after.jpg`) pluszak leży na piance pod liną, a licznik pokazuje 2/4. Lina jest czytelna na tle skrzynek i morza, słabiej na tle drewnianego straganu z lewej.
- Receptura `level(181, "harbor", "Below the Line", lower(4, 1.7), 5, (2, 3), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_181.json` i dopisał 181 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: nowa strona `harbor_load_line` z zakresem [181, 181], odblokowana po ukończeniu `boardwalk_alleys`. Pola `environment_scene`, `music`, `platform_skin`, `cannon_default_skin` i `palette` są takie jak w `harbor`, a `fallback_world` to `harbor`. Mechanika: „Bring the cargo below the rope”. Klucz `WORLD_HARBOR_LOAD_LINE` był już w `i18n/strings.csv` (Etap 0).
- `tests/gameplay/solutions.json`: nowy wpis 181 to trasa R3 w zapisie binary32 (`sims` 0), dopisany ręcznie, bez `merge_solutions.py --stamp`. Pełna powtórka `slow_solutions_replay.gd -- all` dała 181 zwycięstw na 3★ w 822 strzałach i 0 porażek. Fizyka `a143328fb2b1068f` się nie zmieniła. Hash poziomu `c1253eee1657884a` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie; `level_hashes.gd` zwraca 181 aktualnych, 0 nieaktualnych i 0 bez rozwiązania.
- Testy: `test_data.gd` sprawdza dziesięć stron, zakres [181, 181] i to, że Harbor Load Line używa scenerii, muzyki, skórki i palety Harbor i odblokowuje się po Boardwalk Alleys. `test_progression.gd`: Harbor Load Line jest ostatnią grywalną stroną, 181 należy do niej i używa świata `harbor`; wygrana na 180 daje `next_level` 181, kończy Boardwalk Alleys i odblokowuje `harbor_load_line`, a stary zapis wznawia grę na 181; wygrana na 181 kończy stronę i kampanię (`next_level` 0). `test_menus.gd`: dziesięć stron mapy, Boardwalk Alleys ma stałe 20 węzłów, strona 10 zaczyna się od 181, a zapis z ukończonym 180 otwiera stronę 10 z 181 jako bieżącym poziomem.

Wyniki pełnego zestawu (`tools/sandbox.sh lead import && tools/ci/run_tests.sh /tmp/ssbox/lead`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów (`unit/run_all`, `cannon`, pięć scenerii, `test_flow`, `test_level_hashes`, `test_stability`, `test_turntable`, `test_water`, `integration/test_playable`, `products/test_catalog`, `ui/test_hud`, `ui/test_menus`) | 16 z 16 PASS, kod wyjścia 0 |
| `test_flow.gd` | 0 porażek |
| `test_level_hashes.gd` | 0 porażek |
| `test_stability.gd` | 181 poziomów, 0 porażek |
| `test_menus.gd` | 1006 sprawdzeń, 0 porażek |

Testy Pythona: `python3 -m unittest discover -s tests/gameplay -p "test_*.py"` przechodzi 104 testy, a `-s tests/ci` przechodzi 5.

## Odstępstwa od projektu i pytania

- Szkic z projektu (lina 1,45, słupek z dwiema paczkami i stojąca `wood_crate_long`) nie działał: stojąca długa skrzynia rozbija się zamiast położyć ([Etap 0](harbor_etap0.md)), a jeden słupek z dwiema paczkami wygrywa każdym strzałem. Poziom ma dwie symetryczne grupy i przegrodę, lina jest na 1,7.
- Lina przecina liczące się skrzynki (1,46–1,90). Gracz widzi, że skrzynka „wystaje” nad linę, ale nie widzi, że cała jest liczona po szczycie.
- Większość zaliczeń skrzynek to usunięcia (spadają ze stołu), a opuszczenie na stół pojawia się głównie przy strzałach w piankę (A 15/21, B 7/15). W Lite i Full ten sam przedmiot bywa raz opuszczony, raz usunięty.
- Kula w sam środek skrzynki A zostawia pluszaka na słupku (2/35 celowań).
- Poziom jest symetryczny i łatwy (57/200 losowych tras na 3★), zgodnie z rolą otwarcia.

## Archiwum

`harbor_level_181/receipts_181.tar.gz` (sumy w `SHA256SUMS`): notatki laboratorium, skrypty laboratorium, narzędzia `tools/agent181/*.gd`, wybrane fiksy (45011, 45064, 45091, 45122, 45144, 45151, 45163, 45663) i surowe wyniki (baterie, skany, wymuszone i losowe trasy, trasy w trzech trybach, stabilność, powtórka, kadry).
