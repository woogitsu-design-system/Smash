# Harbor Load Line 182 · Lay Them Down (lab 47293)

Kandydat laboratoryjny 47293 został poziomem 182 „Lay Them Down”, drugim poziomem strony mapy „Harbor Load Line” (id `harbor_load_line`, zakres [181, 182]). Lista produktów w `level_182.json` jest identyczna z `level_47293.json`. Różnią się tylko pola `id`, `title` i `design`.

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) przez `tools/sandbox.sh`, na bazie `154a72b` (poziom 181 w `main`). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Cel: `lower_height`, wszystkie 3 liczące się przedmioty, lina na y 1,2. Poziom ma 5 zwykłych kul, progi 3★ ≤ 2 i 2★ ≤ 3, bez obrotnicy i bez chronionego przedmiotu. 7 obiektów.

- **Grupa A (pośrodku, x 0; z 0,3).** Liczący się worek z piaskiem p01 postawiony na sztorc (`sandbag:sx`, szczyt 1,28) stoi na stole. Za nim, w odstępie 0,25 m, stoi liczący się `orange_bottle` p02 (z −0,265, szczyt 1,42).
- **Grupa B (z lewej, x −0,65; z 0,25).** Nieliczący się blok pianki p03 (`marshmallow_block`), na nim liczący się worek p05 na sztorc (szczyt 1,58).
- **Lodowy słupek.** Z tyłu, między grupami (−0,33; −0,1), nieliczące się `ice_pillar` p04 i p06 oraz `ice_cube` p07 (szczyt 2,44).

Lina (1,2) przecina oba worki i butelkę. Na starcie każdy liczący się przedmiot ma szczyt nad liną (najniższy 1,28), a reguła loadera `0,80 + 0,05 < 1,2 < 2,44` jest spełniona.

- **Kula w górną połowę worka A** kładzie go w miejscu (szczyt około 1,14), a worek przewraca butelkę. Butelka zostaje na stole pod liną albo spada ze stołu.
- **Kula w środek worka A** (y około 1,03) tylko go przesuwa do tyłu. Worek stoi dalej nad liną (szczyt 1,28). To pułapka poziomu.
- **Kula w worek B** zrzuca go z pianki na stół, gdzie leży pod liną. Kula nisko w piankę zwykle niczego nie zalicza i może przewrócić lodowy słupek na butelkę.
- Butelka jest schowana za workiem. Kula wycelowana w nią ociera worek i kładzie całą grupę A, więc nie jest złym strzałem.

Trasa na 3★ to po jednej wysokiej kuli w każdy worek, w dowolnej kolejności. Lekcja jest jedna: „połóż go — górą, nie w środek”.

### Baterie celowań (Lite, kula wystrzelona po READY)

| Cel | Celowania | Wynik |
| --- | ---: | --- |
| A, y 1,12 (x ±0,06) | 14 | 11 cała grupa, 2 nic, 1 sam worek |
| A, y 1,16 | 14 | 13 cała grupa, 1 sam worek |
| A, y 1,20 / 1,24 / 1,28 | 14 / 14 / 14 | 14 / 14 / 14 cała grupa |
| A, środek (0; 1,03 ±0,03; 0,3), x ±0,08 | 10 | 10 nic (worek stoi) |
| B, worek (−0,65; 1,46 ±0,06; 0,25), x ±0,08 | 15 | 15 cała grupa (14 opuszczona, 1 usunięta) |
| B, pianka nisko (−0,65; 0,95 ±0,04; 0,25) | 15 | 9 nic, 4 butelka, 1 butelka opuszczona, 1 worek B |
| lodowy słupek (siatka y 1,1–2,1) | 15 | 10 nic, 3 butelka, 1 butelka opuszczona, 1 worek A |
| A po pchnięciu w środek, siatka 45 (x −0,08…0,24, y 1,16–1,32) | 45 | 32 cała grupa |

## Jak powstał układ

Szkic z projektu (dwie stojące skrzynie w alejce, słoik na słupku, lina ≈ 1,5) zakładał, że przednia skrzynia przewróci się na tylną. Pomiar tego nie potwierdził.

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| e1 47001–47012 | Pojedyncze przedmioty na sztorc na (0; 0,35) | Worek na sztorc: wysoko (y ≥ 1,11) kładzie się (1,14), w środek i nisko ślizga się i stoi (1,28). Skrzynie, karton, deska, taca, puszka, `crate_long`: wyrzucone ze stołu albo pęknięte | Worek |
| e2, e3 47021–47036 | Domino z dwóch worków | Tylny worek łapie przedni, oparty nad liną (1,29–1,39) | Odrzucone |
| e4 47041–47052 | Worek + lekki stojący przedmiot za nim | `orange_bottle` w odstępie 0,25 m: wysoka kula kładzie oba | Para A |
| e5, e9, e10 47061–47106 | Przedmiot na worku | Przedmiot z góry zjeżdża z workiem i zostaje nad liną | Odrzucone |
| e11, e12 47111–47126 | Butelka na podstawce; łańcuch worek → butelka → butelka | Podstawka łapie worek; butelki podpierają się | Odrzucone |
| e13–e16 47131–47166 | Pary obok siebie, przesunięte | Jeden strzał kładzie najwyżej jeden worek; kolejność niepewna | Odrzucone |
| e17–e21 47171–47216 | Worek na słupku | Spada na stół od każdego trafienia. Wieża za nim łapie go opartego nad liną | Grupa B |
| 47231 | A (0,45; 0,3) z butelką, B na odważniku i piance, lód | Pchnięcie A w środek przesuwa worek w bok, poza butelkę: po takim otwarciu najwyżej 1★ | Odrzucone |
| e24, e25 47241–47253 | A na x 0 | Bez przesunięcia w bok. 47251: kula w piankę zostawia worek B leżący na odważniku (1,53), 63/80 porażek po tym otwarciu | Odrzucone |
| e26, e28 47261–47284 | B na samej piance, przegroda z lodu przed workami | Odległość 0,304 (131) | Kandydat |
| e29 47291–47294 | Lodowy słupek z tyłu (−0,33; −0,1) | 47291 (dwie pianki): B spada ze stołu, kula w piankę też zalicza B. 47293: odległość 0,336 | **Kandydat 47293** |
| e30 47301–47303 | Słupek na z 0,05–0,2 | Rzadkie odbicie A → B bez zmian (1/81) | Odrzucone |

## Solwer i losowe trasy

- Solwer Lite na 47293: wiązki 1, 2, 3 i 6 oraz real-scene (wiązka 6) wygrywają na 3★ w dwóch strzałach. Najmniejsza wygrywająca wiązka to 1. Trasy: wiązka 1 (0; 1,18; 0,30) → (−0,65; 1,48; 0,25), wiązka 2 i 6 (0; 1,18; 0,30) → (−0,72; 1,34; 0,25), wiązka 3 (0; 1,18; 0,30) → (−0,65; 1,34; 0,25), real-scene (0; 1,18; 0,30) → (−0,65; 1,19; 0,25). Zawsze otwiera wysoka kula w worek A.
- Z limitem 1 strzału (fiks 47793, 3★ ≤ 1) solwer nie wygrywa z wiązką 1, 2, 3, 6 ani 16. Najlepiej 2/3.
- 200 losowych tras bez wymuszenia (opóźnienie 5 klatek po READY), celowanie w liczące się przedmioty: 49 × 3★, 47 × 2★, 61 × 1★, 43 porażki. Porażki to głównie powtarzane pchnięcia worka A w środek. Celowanie we wszystkie przedmioty: 3 × 3★, 14 × 2★, 40 × 1★, 143 porażki.
- 9 wymuszonych otwarć po 80 losowych kontynuacji, osobno z celowaniem w liczące się i we wszystkie przedmioty (1440 kontynuacji). Wynik: 0 tras na 3★.

| Otwarcie | Liczące się: 2★ / 1★ / 0★ | Wszystkie: 2★ / 1★ / 0★ |
| --- | --- | --- |
| środek A (0; 1,03; 0,3) | 16 / 35 / 29 | 4 / 10 / 66 |
| środek A niżej (0; 0,98; 0,3) | 16 / 32 / 32 | 1 / 12 / 67 |
| środek A z boku (0,06; 1,06; 0,3) | 26 / 29 / 25 | 5 / 11 / 64 |
| pianka nisko (−0,65; 0,95; 0,25) | 14 / 22 / 44 | 1 / 6 / 73 |
| dół worka B (−0,6; 1,0; 0,25), zalicza B | 24 / 43 / 13 | 16 / 22 / 42 |
| szczyt lodu (−0,33; 2,2; −0,1) | 21 / 37 / 22 | 1 / 16 / 63 |
| dół lodu (−0,33; 1,2; −0,1) | 4 / 39 / 37 | 3 / 11 / 66 |
| pudło (1,9; 4,4; 0) | 18 / 36 / 26 | 0 / 9 / 71 |
| stół (0; 0,85; 0,7) | 19 / 27 / 34 | 2 / 12 / 66 |

- Ręcznie (Full) po ośmiu złych otwarciach (trzy środki A, pianka, szczyt i dół lodu, pudło, stół), a potem A i B (−0,65; 1,48; 0,25): każda trasa dała 2★ w 3 strzałach. Po piance i po dole lodu spadający lód przesuwa butelkę o około 0,17 m w prawo. Kula w środek szerokości worka kładzie wtedy sam worek (13/14), więc ręczna trasa celuje w A w (0,1; 1,24; 0,3). Siatka 45 celowań po tych otwarciach: cała grupa A przy x 0,08–0,12 i y 1,20–1,28. Po pozostałych otwarciach A celuje w (0; 1,24; 0,3).
- Nie ma chronionego przedmiotu, a pięć kul daje trzy zapasowe strzały, więc żaden pojedynczy strzał nie przegrywa poziomu.

## Skany

Liczba celowań zabierających dwie całe grupy jednym strzałem (i celowań z co najmniej 3 zaliczeniami):

| Skan | Celowania | Dwie grupy | ≥ 3 zaliczenia |
| --- | ---: | ---: | ---: |
| gęsty 0,1 m, strzał 1 | 391 | 0 | 0 |
| gęsty 0,1 m, strzał 2 (po pudle) | 391 | 0 | 0 |
| przesunięty o pół kroku (OX 0,05, OY 0,075) | 391 | 0 | 0 |
| po otwarciu w A | 391 | 0 | 0 |
| po otwarciu w B | 391 | 0 | 0 |
| siatka 0,05 m, `PROBE_DELAY=5`, strzał 1 | 1476 | 1 | 1 |
| siatka 0,05 m, `PROBE_DELAY=5`, strzał 2 | 1476 | 1 | 1 |

**Odstępstwo.** W siatce 0,05 m z opóźnieniem 5 klatek jedno celowanie, (−0,2; 1,4; 0), wygrywa jednym strzałem. Kula ociera lewą krawędź worka A, worek A się kładzie, a kula odbija się w lewo w worek B. W siatce 9 × 9 wokół tego punktu (x ±0,06, y ±0,08) zdarza się to w 1 z 81 celowań na z 0 i w 1 z 81 na z 0,3. Przesunięcie lodowego słupka na z 0,05–0,2 (47301–47303) tego nie zmienia; na 47251 i 47261–47266 było tak samo. Solwer nie znajduje tej wygranej z limitem 1 strzału do wiązki 16.

## Trasy w trzech trybach i werdykty

| Trasa | Pierwsze kontakty (klatka Lite / Full) | Postęp po strzałach | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| R1 (zapisana): A (0; 1,24; 0,3) → B (−0,65; 1,48; 0,25) | p01 (33 / 33), p05 (112 / 109) | 2, 3 | 3★, 2 strzały |
| R2: B → A | p05 (34 / 34), p01 (114 / 111) | 1, 3 | 3★, 2 strzały |
| R3: A (0; 1,22; 0,3) → B (−0,65; 1,52; 0,25) | p01 (33 / 33), p05 (134 / 134) | 2, 3 | 3★, 2 strzały |
| W: środek A → A → B | p01 (33 / 33), p01 (122 / 122), p05 (196 / 196) | 0, 2, 3 | 2★, 3 strzały |
| W2: pianka → A w środek szerokości → B | stół (32 / 32), p01 (212 / 165), p05 (283 / 264) | 0, 1, 2 | po 3 strzałach 2/3 (A potrzebuje drugiej kuli na butelkę) |
| W3: szczyt lodu → A → B | p07 (36 / 36), p01 (125 / 125), p05 (204 / 201) | 0, 2, 3 | 2★, 3 strzały |

- Full i Full z HUD są identyczne co do klatki na wszystkich trasach, łącznie ze zbiorami `removed` i `lowered` w każdym werdykcie.
- Pierwsze kontakty, postęp po każdym strzale i gwiazdki są takie same we wszystkich trzech trybach.
- Na trasie R1 zbiory są identyczne w trzech trybach: po strzale 1 opuszczone p01 i p02, po strzale 2 opuszczone p01, p02 i p05, nic nie usunięte. Dlatego R1 jest trasą zapisaną w `solutions.json`. Identyczne są też R3, W i W3.
- **Odstępstwo.** Trasa solwera z wiązki 1 (A na y 1,18) w Lite opuszcza butelkę, a w Full butelka spada ze stołu. Na R2 jest tak samo z butelką, a na W2 worek B w Lite spada ze stołu, a w Full zostaje na stole. Postęp i gwiazdki się nie zmieniają, bo oba sposoby się liczą.
- **Werdykt w spoczynku.** W żadnym werdykcie na 27 przebiegach (6 tras × 3 tryby i 9 tras ręcznych w Full) nie było liczącego się, jeszcze niezaliczonego przedmiotu w ruchu (największa prędkość 0,0001 m/s). Najdłuższe rozstrzyganie strzału trwało 3,17 s (R2 Lite, strzał 2), poniżej limitu 4 + 2 s.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na poziomie 182: 7 obiektów, przesunięcie 2,8 mm w poziomie i 3,1 mm w pionie, przechył 0,31°, w laboratorium największe przesunięcie 4,19 mm. Nic nie zostało usunięte ani uszkodzone. Najniższy liczący się szczyt (1,28) jest 0,08 m nad liną.
- `distance.py` (181 poziomów z `154a72b`): najbliższe są 131 (0,336), 91 (0,340), 164 (0,344) i 125 (0,353). Poziom 181 jest w odległości 0,455. Narzędzie nie uwzględnia typu celu ani liny.
- `brown_share.py 182`: 0 % brązowych, 56,7 % lodu, 43,3 % kolorowych.
- Kadr Mobile 540 × 960 (`tools/gameplay/render_level.sh 182`, `render/l182_idle.png` w archiwum): widać oba stojące worki z czerwoną gwiazdką, szczyt butelki nad workiem A, różową piankę pod workiem B i niebieski lodowy słupek. Lina to cienki ciemny pierścień, który przecina oba worki. Licznik pokazuje 0/3 i baner „Bring the cargo below the rope”. Po strzale w A (`render/l182_after1.png`) worek leży na stole, butelka leży obok, a licznik pokazuje 2/3. Najwyższym elementem jest lodowy słupek, który nic nie liczy.
- Receptura `level(182, "harbor", "Lay Them Down", lower(3, 1.2), 5, (2, 3), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_182.json` i dopisał 182 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `harbor_load_line` to teraz [181, 182].
- `tests/gameplay/solutions.json`: nowy wpis 182 to trasa R1 w zapisie binary32 (`sims` 0), dopisany ręcznie, bez `merge_solutions.py --stamp`. Pełna powtórka `slow_solutions_replay.gd -- all` dała 182 zwycięstwa na 3★ w 824 strzałach i 0 porażek. Fizyka `a143328fb2b1068f` się nie zmieniła. Hash poziomu `41bec0412b060e1f` wpisano ręcznie.
- Testy: `test_data.gd` sprawdza zakres [181, 182]. `test_progression.gd`: wygrana na 181 daje teraz `next_level` 182 i nie kończy strony; nowy test sprawdza, że stary zapis po 181 wznawia grę na 182, powtórka 181 nie zmienia postępu, a wygrana na 182 kończy `harbor_load_line` i kampanię (`next_level` 0). `test_menus.gd`: zapis z ukończonym 181 otwiera stronę 10 z 182 jako bieżącym, grywalnym poziomem (181 ukończony, reszta zablokowana).

Wyniki pełnego zestawu (`tools/sandbox.sh lead import && tools/ci/run_tests.sh /tmp/ssbox/lead`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów (`unit/run_all`, `cannon`, pięć scenerii, `test_flow`, `test_level_hashes`, `test_stability`, `test_turntable`, `test_water`, `integration/test_playable`, `products/test_catalog`, `ui/test_hud`, `ui/test_menus`) | 16 z 16 PASS, „ALL GREEN” |
| `test_level_hashes.gd` | 182 poziomy, każde rozwiązanie zgodne z treścią |
| `test_stability.gd` | 182 poziomy, 0 porażek |
| `test_menus.gd` | 1013 sprawdzeń, 0 porażek |

Testy Pythona: `python3 -m unittest discover -s tests/gameplay -p "test_*.py"` przechodzi 104 testy, a `-s tests/ci` przechodzi 5.

## Odstępstwa od projektu i pytania

- Szkic z projektu (alejka dwóch stojących skrzyń, słoik na słupku, lina ≈ 1,5) nie działał: skrzynie na sztorc nie kładą się, a dwa worki nie tworzą domina. Poziom ma jedną parę „worek → butelka” i drugi worek na piance, a lina jest na 1,2. To nadal inny układ niż 181 (tam dwa symetryczne słupki i strzał w podstawę; tu strzał górą w stojący ładunek, a strzał w środek jest pułapką).
- Rzadkie odbicie A → B (1/1476 w siatce z opóźnieniem 5 klatek) zostaje. Solwer go nie znajduje.
- Strzał nisko w piankę albo w dół lodu przewraca lód na butelkę i przesuwa ją w prawo. 2★ jest wtedy nadal możliwe, ale wymaga celowania w A trochę w prawo; losowe kontynuacje po dole lodu dają tylko 4/80 × 2★.
- Pułapka „środek worka” jest silna: 43/200 losowych tras bez wymuszenia kończy się porażką, głównie przez powtarzane pchnięcia worka A.
- Lodowy słupek jest dekoracją, która podnosi odległość od innych poziomów (z 0,304 do 0,336) i jest najwyższym elementem w kadrze.

## Archiwum

`harbor_level_182/receipts_182.tar.gz` (sumy w `SHA256SUMS`): notatki laboratorium, skrypty laboratorium, narzędzia `tools/agent182/*.gd`, wybrane fiksy (47042, 47231, 47251, 47282, 47291, 47293, 47302, 47793) i surowe wyniki (solwer, baterie, skany, wymuszone i losowe trasy, trasy ręczne, trasy w trzech trybach, stabilność, powtórka, odległość, kadry).
