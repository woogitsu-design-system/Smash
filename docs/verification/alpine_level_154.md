# Alpine Trials 154 · szkice obrotnicy bez awansu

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
