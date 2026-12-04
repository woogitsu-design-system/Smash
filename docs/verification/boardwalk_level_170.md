# Boardwalk Alleys 170 · szkice kamienia milowego bez awansu

Żaden szkic nie został poziomem 170. Kamień milowy świata miał mieć trasę na 3★ w 5–6 strzałach solwera ([projekt świata](../research/boardwalk_alleys.md)) i łączyć dwa lub trzy pomysły z poziomów 161–169. W laboratorium zbudowano i zmierzono fiksy 14001–14652. Mechanika pojedynczych grup działała, ale żaden układ z pięcioma jednostkami trasy nie przetrwał standardowego solwera. Solwer Lite znajdował 3★ w 2–4 strzałach, bo lekkie przedmioty jednej grupy zrzucały całą inną grupę. Jedyny fiks z wynikiem solwera 5 (14631) miał zepsute siatki celowań. Kampania, testy i dane poziomów się nie zmieniły.

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt). Laboratorium powstało na drzewie roboczym z HEAD `ffba7ce` (169 poziomów). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu. Poprzedni poziom: [boardwalk_level_169.md](boardwalk_level_169.md).

## Pomysł: jednostki i sloty obrotnicy

Przy obrotnicy 90° i pięciu strzałach strzały padają przy 0°, 90°, 180°, 270° i 360°. Linia wzdłuż osi z (alejka przy 0°) stoi w osi przy 0°, 180° i 360°, a rząd wzdłuż osi x przy 90° i 270°. Plan zakładał pięć jednostek:

- **L**: lekka alejka z lewej, w osi przy 0°/180°/360°.
- **G**: słoik dżemu przed dwoma kartonami soku z prawej. Przy 0° słoik jest bramą (dwa strzały), a przy 180° stoi z tyłu i spada razem z kartonami (jeden strzał). To pomysł „poczekaj na obrót” ze 169.
- **Q** i **R**: rzędy z przodu i z tyłu, które po obrocie stają w osi.
- **piąta jednostka**: wieża pośrodku (169), słoik pośrodku, alejka na ladzie albo na słupkach.

Trasa miała wyglądać tak: L przy 0°, rząd przy 90°, G przy 180°, drugi rząd przy 270°, piąta jednostka przy 360°. Minimum to 5 strzałów tylko wtedy, gdy żaden strzał nie zalicza dwóch jednostek naraz. W pomiarach takie podwójne zaliczenia zdarzały się w każdym układzie.

## Pomiary

Grupy osobno działały (fiksy z pierścieniem w odległości 0,78 od środka):

- **G przy 180°** (słoik z tyłu): kartony soku zabierają słoik w 15/15 celowań (14048), popcorn z watą też 15/15 (14045), puszki tylko w 10/15 (14041). **G przy 0°**: sam słoik w 11–12 z 20 celowań, 2–4 tarany całej linii (`runs/gate14041_48.txt`).
- **14201**: L przy 0° 9/9, L przy 180° 8/9, G przy 180° 9/9, rzędy na słupkach z odważnika i worka 9/9 przy 90° i przy 270° (`runs/bat14201.txt`).

Każdy pełny układ przegrywał z solwerem (`runs/solver_summary.txt`):

| Lab | Układ | Odległość (najbliższy) | Wynik | Werdykt |
| --- | --- | --- | --- | --- |
| 14001–14028 | Dwie bramy ze słoikami, „wiatrak” ramion | 0,13–0,28 (148, 129, 106) | Ramiona wiatraka zasłaniają się po obrocie: przy 90° Q zabierał przedmiot L, a przy 0° strzał w słoik trafiał przedni rząd | Za blisko, kolizje |
| 14031–14034, 14051–14064 | Pierścień czterech ramion i wieża pośrodku | do 0,305 | Przy 90° tylny przedmiot L przecina tor R, a przy 180° słupki R zasłaniają G | Przebudowa |
| 14100–14189 (przegląd), 14201, 14211–14217, 14221 | Pierścień z wieżą pośrodku | do 0,326 (14201) | Strzał w wieżę zabiera oba przedmioty tylko w 2–14 z 24 celowań. Szczyt wieży spada na tylny rząd: w 1–5 z 24 celowań zabiera całą wieżę i cały rząd (`runs/tower_T0.txt`). Solwer Lite na 14221 wygrał w 3 strzałach, bo lodowa wieża przewróciła się na L i R | Odrzucone |
| 14300–14459 (przegląd) | Składniki pierścienia | do 0,366 | Odległość daje lód: rząd R na dwóch kostkach lodu i alejka L podniesiona na belce | Tylko przegląd |
| 14501–14504 | L na długiej skrzyni | 0,29–0,35 | Skrzynia zostaje po zdjęciu L i przy 90° zasłania Q: 3/9 | Odrzucone |
| 14511–14532 | Niski słoik pośrodku, L na workach, R na lodzie | 0,33–0,35 | 14531: G przy 180° 9/9, Q i R 9/9, środkowy słoik przy 360° 6/9 (`runs/bat14531.txt`). Solwer Lite i wiązka 6 wygrały w 3 strzałach: kula muska popcorn Q, a ten zrzuca L i lodowe słupki R | Odrzucone |
| 14541–14544 | Słoik na dwóch odważnikach pośrodku | 0,27–0,33 | Solwer Lite wygrał w 3 strzałach: słoik spada na R, a przy 90° pozostałość L wpada w G i Q | Odrzucone |
| 14551–14563 | Zwężony przód (Q na ±0,21), puszki orzechowe | 0,25–0,34 | Solwer Lite wygrał w 3–4 strzałach: taran przez górną krawędź słoika (za nim wyższe kartony) i pozostałość L przy 90° | Odrzucone |
| 14611–14616 | Trzecia alejka na ladzie pośrodku | 0,20–0,27 (127) | Solwer Lite wygrał w 2–4 strzałach. Linie do tylnych przedmiotów bocznych alejek przechodzą blisko środka, więc przedni rząd musi mieścić się w \|x\| ≤ 0,2 | Odrzucone |
| 14621–14634 | „Trybuna”: trzy alejki z przodu, dwa rzędy na słupkach z tyłu | 0,29–0,34 | 14631: solwer Lite wygrał dokładnie w 5 strzałach, ale siatki nie działały. Środkowa alejka rzadko spadała w całości, bo kula leciała dalej w rzędy. Przy 180° słupki zasłaniały G (1/9), a przy 90° L i środkowa alejka spadały razem (2/12) (`runs/bat14631.txt`). Pozostałe warianty: 3 strzały | Odrzucone |
| 14641–14644 | Trzy alejki rozdzielone murkami, rzędy na końcach murków | 0,26–0,30 | Solwer Lite wygrał w 3–4 strzałach (strzał z boku w alejkę G), a 14643 dał FAIL (najlepiej 9/10) | Odrzucone |
| 14651, 14652 | Sam pierścień czterech ramion (cel 4 strzały) | – | Solwer Lite wygrał w 2 strzałach | Odrzucone |

Rozważono też obrotnicę 45° (pięć kierunków linii w pięciu strzałach). Pięć cięciw w odległości około 0,75 od środka wymaga sąsiednich pozycji co 45°, a wtedy ramiona na siebie nachodzą. Krok inny niż 45° i 90° odrzuca `level_loader.gd`. Ten pomysł nie wyszedł poza obliczenia na papierze.

## Wnioski

- Lekkie przedmioty Boardwalk (popcorn 0,2 kg, wata 0,15 kg, kartony) po trafieniu przelatują przez stół o promieniu 1,08. Przy pięciu grupach odległych o 0,5–0,8 m solwer zawsze znajdował strzał, który zalicza dwie grupy. Na 169 wystarczyły trzy grupy i murek.
- Przy obrotnicy 90° i pięciu strzałach trzy sloty z (0°, 180°, 360°) i dwa sloty x (90°, 270°) ograniczają trasę. Jeśli każda jednostka ma tylko swój typ slotu, trasę skraca jedynie podwójne zaliczenie dwóch jednostek z. Wieża dostępna w każdym slocie łamie ten układ. Pary dwóch przedmiotów można zdjąć przez przerwę także w poprzek (jak na 161), więc też go łamią.
- Słoik jako osobna jednostka jest kruchy. Każdy strzał, który przy okazji zrzuci słoik, zalicza dwie jednostki.
- Lód i wysokie słupki dają odległość (do 0,37 od kampanii), ale lodowe słupki i wieże przewracają się na sąsiednie grupy.

## Odtworzenie

Archiwum [receipts_170.tar.gz](boardwalk_level_170/receipts_170.tar.gz) (SHA-256 `3ef4cfd32a1c38088b7b1c7c0254f25f8df8c73ff527c3e01e00f1f0df8983ee`, 106 plików w `SHA256SUMS`, 147 KB) zawiera:

- `NOTES.md`;
- receptury `lab/c1.py`–`c17.py` oraz przeglądy `s1.py` i `s2.py`, które odtwarzają wszystkie fiksy przez `lab/bld.sh`;
- skrypty siatek `bat1.py`–`bat4.py`, `gt.py`, `tt.py`, `det.py`, `distance.py` i `dfast.py` (kampania 1–169);
- 23 fiksy z kluczowych etapów w `fixtures/`;
- skrypty Godota w `tools/` (w laboratorium pod `res://tools/agent170/`);
- surowe wyniki w `runs/`: przeglądy odległości, siatki, podsumowanie solwera, logi solwera i kadr Mobile `r14061.jpg`.

```sh
lab/bld.sh lab/c15.py   # layout_tool.py build do kopii laboratoryjnej repozytorium
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 14631 14631 /tmp/solve14631
```
