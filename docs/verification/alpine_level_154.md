# Alpine Trials 154 · szkice obrotnicy bez awansu

> **Aktualizacja (druga próba).** Kandydat 9347 z inną mechaniką (zwolnienie lodowej podpory i cel procentowy) został poziomem 154 „Free the Outer Leg”. Szczegóły są w sekcji [154 · Free the Outer Leg (lab 9347)](#154--free-the-outer-leg-lab-9347). Opis obrotnicy poniżej dotyczy pierwszej, odrzuconej próby.

Żaden szkic nie został poziomem 154. Badano obrotnicę 45° z parami lekkich puszek, które ustawiają się w jednej linii z działem tylko przy wybranym kącie. Prymityw działa: kula w przednią puszkę ustawionej pary zalicza obie. Każda wersja z odległością układu około 0,3 od kampanii miała jednak drogę ucieczki. Pułapkowy pierwszy strzał w parę dawał 3★ przez rykoszet od pustego cokołu, zawalenie wieży z lodu albo przewrócenie wysokich butelek. Wersje bez cokołów zachowywały się czyściej, ale ich odległość od 107 i 141 wynosiła tylko 0,26–0,28. Krótka próba kuli bounce za ekranem też nie dała zaliczenia. Indeks kampanii, plan, strona mapy, rozwiązania i testy pozostały bez zmian.

Wszystkie pomiary wykonano w Godot 4.6 stable `89cea1439` na Linuksie (headless, `--fixed-fps 60`), na bazie `d9a9007`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu. [Poziom 153](alpine_level_153.md) · [Laboratorium obrotnicy](../agents/turntable_lab.md)

## Pomysł

Stół obraca się o 45° po każdym strzale. Pary A (czerwone) i B (turkusowe) stoją ukośnie. A ustawia się w linii po pierwszym obrocie, a B po drugim. Przy kącie 0° w linii stoją za to pary mieszane A1–B1 i A2–B2. Cel to pięć puszek przy 3★ ≤ 3. Trasa na 3★ to najpierw samotny cel C, potem para A przy 45° i para B przy 90°. Kusząca podwójna para przy 0° miała zabierać po jednej puszce z obu par i kończyć się najwyżej 2★. W 141–153 obrotnica była na 145 i 149, ale nigdy z ustawianiem par.

Geometrię szukano płaskim modelem drzewa gry (`tree2.py`, `search2.py`–`search5.py`). Łańcuch liczono przy odchyleniu bocznym < 0,06 m i odstępie < 0,75 m. W wariancie optymistycznym liczono też każde odchylenie < 0,40 m. Kandydat przechodził, gdy tylko trasa od C dawała 3 strzały, a każdy inny pierwszy strzał co najmniej 4.

## Pomiary

| Lab | Układ | Odległość (globalnie / 141–153) | Wynik | Werdykt |
| --- | --- | --- | --- | --- |
| 9206, 9207 | Słoiki w linii, przebicie kulą | – | Tylny słoik zaliczony tylko w 1/15–5/20 celowań | Odrzucone (poprzednia sesja) |
| 9208, 9209 (fiks prymitywu) | Pary `tin_can` na stole | 0,267 | Para w linii (odstęp 0,4–0,5 m): 2 zaliczenia w 9/9 celowań. Para ukośna przy 0°: 1 zaliczenie, ale celowanie 0,1 m w stronę drugiej puszki dało 2 w 2/4 i 3/12 próbach. Para ukośna po obrocie o 45°: 2 zaliczenia w 9/9. | Prymityw działa |
| 9210 | Pary na pojedynczych odważnikach, C na 2 kostkach lodu | 0,307 (107) / 0,338 (152) | Patrz niżej. Solwer: 3★ przez pułapkę, bo odłamki zrzuciły górną kostkę pod C. | Odrzucone |
| 9214 | Jak 9210, C na lodzie i odważniku | 0,301 / 0,354 | Solwer: 3★ przez pułapkę. Strzał w C przy 45° odbił się od odważnika i zrzucił A2 z przedniej krawędzi (1 na 35 celowań w siatce). | Odrzucone |
| 9216 | Jak 9210, C na odważniku i 2 kostkach lodu | 0,310 / 0,362 | Solwer Lite: 4/5 (350 symulacji), `SOLVE_BEAM=6`: 4/5 (629). `SOLVE_REAL=1`: 3★ przez pułapkę. Siatka Lite (pułapka, 15 celowań w A2 przy 45°, 15 w B2 przy 90°) dała 134/225 zwycięstw. Kula odbija się od pustego cokołu A1 i trafia wieżę C. | Odrzucone |
| 9218 | Nowa geometria (C z przodu przy 45° i 90°), C na 3 kostkach lodu | 0,305 / 0,324 | 240 losowych tras: wygrywa tylko start od C. Solwer: 3★ przez pułapkę, bo niski strzał w cokół A2 przy 0° zalicza A2, B2 i B1. 300 tras z niskimi celowaniami: 1 ucieczka. | Odrzucone |
| 9219 (1. użycie) | Pary A na lodzie, B na odważnikach | 0,308 / 0,344 | 240 losowych tras: 5 zwycięstw bez startu od C | Odrzucone |
| 9220 | Szersze tory (odstępy do 0,85 m), butelka na 3 kostkach lodu | 0,297 / 0,331 | Solwer: 3★ przez pułapkę. Przy 45° pusty cokół A2 zasłania A1, a wieża C zawaliła się w klatce 620. 300 tras: 3 ucieczki. | Odrzucone |
| 9211 (2. użycie) | Pary `orange_bottle` na stole, słoik C na lodzie | 0,329 / 0,329 | Solwer: 3★ w 2 strzałach. A2 przy 0° zalicza 4 cele, bo wysokie butelki przewracają się na sąsiadów. | Odrzucone |
| 9208, 9209, 9219 (2. użycie) | Pary `gummy_tub` na stole | 0,323–0,330 | Solwer: 3★ przez pułapkę we wszystkich. Kubki 0,4 kg zostają na stole i ustawiają się w nowe linie. | Odrzucone |
| 9209 (3. użycie) | Płaskie puszki, butelka na 3 kostkach lodu | 0,302 / 0,302 | Solwer: 3★ w 2 strzałach. A2 zalicza A2, B2 i A1, a wieża C się wali. | Odrzucone |
| 9211, 9219 (3. użycie) | Płaskie puszki, płaskie C | 0,263 / 0,267 | Solwer: 3★ w 2 strzałach. Tor A2–B2 o długości 1,0 m daje potrójne zaliczenia. | Odrzucone (też za blisko) |
| 9208, 9211 (4. użycie) | Kula bounce: skrzynia jako ekran, słoik za nią, tylna ściana z 3 odważników | – | Kula bounce i zwykła: 0/19 celowań zaliczyło słoik | Nie kontynuowano |

Pula wolnych ID laboratoryjnych (9208–9211, 9214, 9216, 9218–9220) skończyła się, więc odrzucone fiksy nadpisywano. Archiwum zawiera ostatnią wersję każdego pliku, a receptury `f*.py` odtwarzają wszystkie wcześniejsze przez `screen.py`.

### 9210: trasa zamierzona działa

Celowania: C `(0,82; 1,79; −0,04)`, A2 przy 45° `(−0,04; 1,38; 0,8)`, B2 przy 90° `(−0,345; 1,38; 0,755)`. Lite, Full bez HUD i Full z HUD dały te same kontakty (p11 w klatce 36, p07 w 141, p09 w 253) i zaliczenia. Wynik to 3★ w 3 strzałach. Pułapka A1 przy 0° daje A1+B1, a potem po jednym celu: 2★ w 4 strzałach we wszystkich trzech trybach. Podwójna para A2+B2 przy 0° też kończy się 2★ w 4 strzałach (puste cokoły zasłaniają niskie strzały, potrzebne y = 1,46). Przy pozostałych 60 kolejnościach trzech celów (celowanie w środek, +0,03 m) wygrała tylko kolejność C → A2 → B2. W siatce odporności C zawsze dawało jedno zaliczenie (20/20). Para A przy 45° dawała 2–3 zaliczenia przy każdym trafieniu puszki (18/20). B przy 90° wygrywała 16 razy na 20. Oba ścisłe okna przeszły (0,1 mm). Poziom upadł przez ucieczkę wskazaną przez solwer (tabela wyżej).

## Wnioski

- Lekka puszka (0,2 kg) to jedyny czysty prymityw. Trafiona spada ze stołu albo wpada w następną. Kubek 0,4 kg zostaje na stole, a wysoka butelka przewraca się na sąsiadów.
- W trasie pułapkowej pusty cokół zawsze stoi w torze ocalałego partnera, bo partnerzy dzielą tor przy swoim kącie. Rykoszet od niego daje dodatkowe zaliczenia. Wieże z lodu pod C są celem odłamków.
- Płaskie puszki mają odległość tylko 0,26–0,28 od 107 i 141. Lodowe wieże i cokoły, które dają około 0,3, otwierają ucieczki.
- Kolejny kandydat na 154 potrzebuje innej mechaniki albo sposobu na odległość, który nie dokłada przeszkód w torach, na przykład stałego elementu w osi obrotu. To pozostaje niezmierzone.

## Odtworzenie

Archiwum [receipts_154.tar.gz](alpine_level_154/receipts_154.tar.gz) (SHA-256 `1ea6818c6a7e02685dc551e493523a105c01b6fb8c3d32300457a7b4e40b4a2f`) zawiera `NOTES.md`, narzędzia z katalogu `lab/` (`screen.py`, `distance.py`, `tree2.py`, `search2.py`–`search5.py`, `esc.py`, `esc2.py`, `perm.py`, `aims.py`, receptury `f*.py`), skrypty `measure.gd` i `probe.gd`, fiksy 92xx oraz surowe wyniki z `runs/` (sondy, logi stabilności, rozwiązania solwera, pomiary JSON). Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_154`. Skrypty umieść w prywatnej kopii repozytorium pod `tools/agent154/`, a fiksy w `tests/gameplay/levels/`. Ścieżki w skryptach `lab/` wskazują `/tmp/agent154`. Przykład:

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent154/measure.gd -- 9210 "0.82,1.79,-0.04;-0.04,1.38,0.8;-0.345,1.38,0.755" fullhud A
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 9210 9210
```

## 154 · Free the Outer Leg (lab 9347)

Druga próba użyła mechaniki spoza 151–153 i spoza obrotnicy: zwolnienia podpory z lodu i celu procentowego. Kandydat laboratoryjny 9347 stał się poziomem 154 „Free the Outer Leg”, czternastym na stronie Alpine Trials. Plik `level_154.json` jest taki sam jak `level_9347.json`, poza polami `id`, `title` i `design`.

Po lewej stronie stołu leży długa drewniana skrzynia (x = −0,54). Stoi na dwóch słupkach z lodu: wewnętrznym p01 (x = −0,2) i zewnętrznym p02 (x = −0,88). Na skrzyni stoją dwa liczące się żelazne odważniki (p15 przy x = −0,3 i p16 przy x = −0,78). Za wewnętrznym słupkiem stoi kolumna z trzech żelaznych odważników (x = −0,3, z = −0,38). Usztywnia ona ten słupek od tyłu. W szczelinie między słupkami stoi mała drewniana skrzynka p07. Po prawej stronie są trzy słoiki: p04 na stole (0,37; 0,56), p17 na kolumnie z trzech odważników (0,75; −0,04) i p18 na kolumnie z trzech odważników (0,16; −0,56). Słupki, skrzynie i kolumny nie liczą się do celu. Cel to 60% z pięciu liczących się przedmiotów, czyli trzy (`remove_percent`, `required` 3). Poziom ma 5 zwykłych kul i progi 3★ ≤ 2 oraz 2★ ≤ 3.

Decyzja dotyczy wyboru podpory. Kula w wolny zewnętrzny słupek wybija go spod skrzyni. Skrzynia przechyla się na zewnątrz, a oba odważniki zsuwają się za krawędź stołu, co daje dwa zaliczenia jednym strzałem. Słupek wewnętrzny opiera się o kolumnę, więc kula go nie wybija i strzał jest stracony. Strzał prosto w odważniki też jest stracony, bo kula ich nie zrzuca, a kolumna zatrzymuje skrzynię. Zwykła kula nie zrzuca odważnika ze stołu. Wygrywa więc zewnętrzny słupek i dowolny słoik w dwóch pierwszych strzałach (3★). Każde otwarcie, które nic nie zalicza, zostawia na drugi strzał najwyżej dwa zaliczenia z trzech wymaganych, więc kończy się na 2★ lub gorzej. Bez zwolnienia trzeba zbić wszystkie trzy słoiki, co daje 1★ w czterech strzałach. W 151–153 nie było celu procentowego ani podpory z lodu. Cel procentowy był ostatnio na 143 i 145, a lodowa podpora na 144.

Wszystkie pomiary wykonano w Godot 4.6 stable `89cea1439` na Linuksie (headless, `--fixed-fps 60`), na bazie `9d32196`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

### Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| 9301–9303 | Pomost na słupkach pękniętych od startu (`~`), trzy puszki | Rozbity słupek znika w jednej klatce i nie budzi śpiącej skrzyni. Skrzynia wisi w powietrzu (9301, strzał na y = 1,08). | Odrzucone: podpory muszą być wybijane, nie rozbijane |
| 9304 | Ten sam pomost na całych słupkach | Zewnętrzny słupek: 15/15 celowań daje 3 puszki. Wewnętrzny: 0–3 zaliczenia (3 w 3/15), bo puszki toczą się przez stół. Górne strzały: najczęściej 1–2, raz 3 (28 celowań). | Kierunek przechyłu działa |
| 9308–9310, 9314–9319 | Bariera z odważników przy wewnętrznym końcu, słoiki po drugiej stronie | Bariera 2 odważniki wysoko: wewnętrzny słupek 10/15 razy 0, najwyżej 2. Na 9310 losowe trasy po pułapce dały 9 ucieczek na 360 (strzał w tylny słoik zaliczał oba słoiki w jednej linii). Na 9318 standardowy solwer wygrał 3★ górnym strzałem w puszki. W siatce 52 górnych strzałów 18 zaliczyło wszystkie trzy puszki. | Odrzucone: lekkie przedmioty na pomoście |
| 9320–9323 | Puszki toffi, leżące puszki | Górne strzały zaliczały 3 w 8–13 z 40 celowań. Trafiony lekki przedmiot leci ponad 10 m i potrąca sąsiadów. | Odrzucone |
| 9324–9329 | Liczące się odważniki na pomoście, słupki lub kostki z lodu | Słupki (9324): zewnętrzny słupek 13/15 razy 2, wewnętrzny 15/15 razy 0, ale 33/40 górnych strzałów zaliczało 1–2, bo pomost zsuwał się do tyłu. Kostki (9325–9329): górne strzały 0, ale zewnętrzna kostka 0–1, bo obie kostki wyślizgują się spod pomostu. | Odrzucone |
| 9330–9332 | Słupki i kolumna oporowa za pomostem | Kolumna za wewnętrznym odważnikiem (9331): zewnętrzny słupek 14/15 razy 2, wewnętrzny 15/15 razy 0, górne strzały 40/40 razy 0. Kolumna na środku (9330): 9/15. Dwie kolumny (9332): 0/15. | 9331 to prymityw |
| 9333–9341 | 9331 i słoiki na kolumnach, cel procentowy | 9340 (trzy słoiki, 60%): solwer Lite i real-scene wygrał 3★ przez zewnętrzny słupek. W trybie Full drugi odważnik w 4 z 15 zwolnień spadał na pierwszy obok stołu. Jego środek był na wysokości 0,66 m, a próg zaliczenia to 0,65 m, więc odważnik się nie liczył. 9341 odrzucono, bo słoiki stały w jednej linii. | Odrzucone: zawodne w Full |
| 9344, 9345 | Odbicie lustrzane (pomost po lewej) | Full: zewnętrzny słupek 15/15 razy 2. Na 9345 kula trafiająca wewnętrzny słupek z boku od strony szczeliny odbijała się i wybijała zewnętrzny. To dało 3 ucieczki na 140 celowań w siatkach wewnętrznego słupka i przestrzeni pod pomostem, np. (−0,42; 1,25; 0,15). | Szczelina do zamknięcia |
| 9346 | Odważnik obrócony o 90° w szczelinie | Zewnętrzny słupek tylko 8/15 razy 2 | Odrzucone |
| 9347 | Mała skrzynka w szczelinie | Patrz niżej | 9347 → poziom 154 |

### Siatki pojedynczych strzałów (Lite, 9347)

| Próba | Siatka | Wynik |
| --- | --- | --- |
| Zewnętrzny słupek | x ∈ {−0,83; −0,88; −0,93}, y 0,95–1,35, z = 0,1 (15) | 15 × 2 odważniki |
| To samo w trybie Full | te same 15 celowań | 15 × 2 odważniki |
| Wewnętrzny słupek | x od −0,05 do −0,42, y 0,88–1,38, z ∈ {0,15; −0,05; −0,2} (90) | 90 × 0 |
| Wewnętrzny słupek w trybie Full | x ∈ {−0,15; −0,2; −0,25; −0,42}, y ∈ {1,0; 1,15; 1,3} (12) | 12 × 0 |
| Odważniki i skrzynia z góry | x od −0,1 do −1,0, y 1,94–2,18 (40) | 40 × 0 |
| Czoło kolumny oporowej | x od −0,1 do −0,5, y 1,0–1,8, z = −0,2 (25) | 25 × 0 |
| Pod pomostem | x od −0,35 do −0,75, y 0,9–1,38, z ∈ {0,1; −0,2} (50) | 49 × 0, raz 2 (x = −0,75, tuż przy zewnętrznym słupku) |
| Słoiki (±0,16 m w poziomie, ±0,14 m w pionie) | po 25 na słoik | p04: 18 × 1 i 7 × 0. p17: 18 × 1, 6 × 0 i raz 2 (oba tylne słoiki). p18: 21 × 1 i 4 × 0. Żaden strzał w słoik nie ruszył pomostu. |

### Ucieczki: solwer i losowe trasy

- Standardowy solwer (`slow_solvability.gd`) na 9347 i na 154 wygrał 3★ w dwóch strzałach. Każda wersja zaczynała od zewnętrznego słupka. Lite: (−0,88; 1,11; 0) → słoik p17, 305 symulacji. Real-scene (`SOLVE_REAL=1`): (−0,88; 1,30; 0) → p18. `SOLVE_BEAM=6`: (−0,97; 1,11; 0) → p04, 563 symulacje.
- Losowe trasy (`rnd.gd` w stylu F9: losowa bryła na stole, 5 punktów celowania, bieżąca poza) bez narzuconego otwarcia: 240 tras (120 po wszystkich bryłach, 120 tylko po liczących się). 4 trasy dały 3★ i wszystkie zawierały strzał w p02.
- Losowe trasy po narzuconym złym otwarciu: wewnętrzny słupek (−0,2; 1,15; 0,1), (−0,12; 1,0; 0,1) i bok od strony szczeliny (−0,42; 1,25; 0,15), górne strzały (−0,3; 2,02; 0) i (−0,78; 2,02; 0), kolumna oporowa (−0,3; 1,4; −0,2) oraz skrzynka w szczelinie (−0,54; 1,1; 0,1). Na każde otwarcie 120 tras, razem 840. Żadna nie dała 3★. Każde otwarcie dało 0 zaliczeń, a najlepszy wynik to 2★.

### Trasy w trzech trybach

Celowania w zapisie binary32 BE: zewnętrzny słupek `bf6147ae3f9333333dcccccd` (−0,88; 1,15; 0,1), słoik p18 `3e23d70a40033333bf0f5c29` (0,16; 2,05; −0,56). Pozostałe: wewnętrzny słupek (−0,2; 1,15; 0,1), góra pomostu (−0,54; 2,02; 0), p04 (0,37; 0,97; 0,56), p17 (0,75; 2,05; −0,04). Każdą trasę uruchomiono na 9347 i na ID 154 w trybach Lite, Full bez HUD i Full z HUD. Dla danej trasy wszystkie przebiegi dały te same pierwsze kontakty, te same zaliczenia i ten sam wynik. Full bez HUD i Full z HUD były identyczne co do klatki. Numery klatek po pierwszym zwolnieniu różnią się między Lite a Full o −6 do +38. Odważniki spadają obok sceny, która w Lite nie istnieje.

| Trasa | Pierwsze kontakty (Lite, klatka) | Zaliczenia | Wynik (Lite = Full = Full z HUD) |
| --- | --- | --- | --- |
| A: zewnętrzny słupek → p18 | p02 (35), p18 (192) | p16, p15, p18 | 3★, 2 strzały |
| E: p04 → zewnętrzny słupek | p04 (32), p02 (114) | p04, p16, p15 | 3★, 2 strzały |
| B: wewnętrzny słupek → zewnętrzny → p18 | p01 (35), p02 (92), p18 (249) | brak, p16 i p15, p18 | 2★, 3 strzały |
| C: góra pomostu → zewnętrzny słupek → p18 | p15 (36), p02 (90), p18 (259) | brak, p16 i p15, p18 | 2★, 3 strzały |
| D: wewnętrzny słupek → p04 → p17 → p18 | p01 (35), p04 (89), p17 (170), p18 (235) | brak, potem po jednym słoiku | 1★, 4 strzały |

### Stabilność, podobieństwo i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły na 9347 i na 154. Maksymalne przesunięcie wyniosło 0,66 mm, przechylenie 0,03°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (kopia agent153 dla 153 poziomów z `HEAD`) dla 9347: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 120 Summit Exchange (0,306), 119 (0,322) i 110 (0,339). Dla 141–153 odległości wynoszą od 0,378 (153) do 0,530 (146).
- Receptura `level(154, …, percent(60), 5, (2, 3), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_154.json` i dopisał 154 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił. `data/worlds.json`: Alpine Trials obejmuje 141–154.
- `tests/gameplay/solutions.json`: nowy wpis 154 to trasa A z dokładnymi wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 154 zwycięstwa na 3★ w 746 strzałach, 0 porażek, jeden brakujący hash (154). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `08e5fdb08ce821c1` wpisano ręcznie. Wpis 154 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 14 węzłów na stronie. Zapisy z ukończonym 150, 151 i 152 zostawiają 154 zablokowany. Zapis z ukończonym 153 wybiera grywalny 154. `test_data.gd` sprawdza zakres [141, 154]. Nowy test `test_progression.test_alpine_trials_continues_after_level_153` sprawdza stary zapis ograniczony do 153: wznowienie na 154, zachowane wyniki, monety i ulepszenie oraz to, że 154 kończy stronę.

Wyniki pełnego zestawu (`tools/sandbox.sh agent154b import && tools/ci/run_tests.sh /tmp/ssbox/agent154b`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 79/79, 832 asercje |
| Menu | 277 sprawdzeń, 0 błędów |
| Hashe poziomów | 154 poziomy aktualne |
| Stabilność | 154 poziomy, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

### Otwarte kwestie

- Decyzja wymaga odczytania, że kolumna usztywnia wewnętrzny słupek. Opis poziomu mówi to wprost. Czy gracz zobaczy to w kadrze przed pierwszym strzałem, rozstrzygnie dopiero test na urządzeniu.
- Strzały pod pomost tuż przy zewnętrznym słupku też go wybijają (raz na 50 w siatce). To ta sama, dobra strona, a nie ucieczka po złym otwarciu.
- Słoik p04 na stole, trafiony nisko, czasem nic nie zalicza (7/25). Tylny słoik p17 trafiony z lewej raz zaliczył też p18.
- Klatki w trybie Full różnią się od Lite (dłuższe uspokajanie po upadku odważników obok sceny), a zaliczenia i wyniki są te same. Nie było kadrów renderera Mobile dla 154 ani testu na Androidzie lub iOS.

### Odtworzenie

Archiwum [receipts_154b.tar.gz](alpine_level_154/receipts_154b.tar.gz) (SHA-256 `b084530cff0f4483e30854ee39724887a430edb8f27b86333b22b630876f51de`) zawiera `NOTES.md`, narzędzia z `lab/` (`screen.py`, `distance.py`, `g.py`, `dg.sh`, `battery.sh`, `chain9347.sh`, `chain2.sh`, `modes.sh`, `rnd.sh`, `rs.py`, `search_j.py`, receptury `f*.py`), skrypty `measure.gd`, `probe.gd` i `rnd.gd`, fiksy 9301–9347 oraz surowe wyniki z `runs/` (siatki, losowe trasy, pomiary JSON, logi solwera, stabilności, powtórki i testów). Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_154b`. Skrypty `.gd` umieść w prywatnej kopii repozytorium pod `tools/agent154b/`, a fiksy w `tests/gameplay/levels/`. Ścieżki w skryptach `lab/` wskazują `/tmp/agent154b`. Przykład:

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent154b/measure.gd -- 154 "-0.88,1.15,0.1;0.16,2.05,-0.56" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent154b/rnd.gd -- 154 60 100 "-0.2,1.15,0.1"
```
