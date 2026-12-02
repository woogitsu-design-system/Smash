# Alpine Trials 152 · szkice 153 i 152 bez awansu

Żaden szkic nie został poziomem 152. Szkic 153 „Bottle Over Can” zmierzono pod numerem laboratoryjnym 9271, a wstrzymany szkic 152 „Cola and Carton” pod numerami 9272 i 9273. Oba przeszły oba okna stabilności. Na 153 przewidziane pierwsze kontakty się potwierdziły, ale nie wpływają na zaliczenia. Oba celowania zaliczają tylną butelkę, a każda kolejność dwóch strzałów daje 3★. Oba układy są też bardzo bliskie poziomom 141–151. Indeks kampanii, plan, strona mapy, rozwiązania i testy pozostały bez zmian.

Wszystkie pomiary wykonano w Godot 4.6 stable `89cea1439` na Linuksie (headless, `--fixed-fps 60`), na bazie `16b97d6`. To scalony PR #89 z tym samym drzewem co `28502f9`. Każdy przebieg startował w świeżym świecie, w trybie Lite, Full bez HUD lub Full z HUD. Żaden pomiar nie pochodzi z telefonu. [Szkice 151–153](alpine_151_153_drafts.md) · [Poziom 151](alpine_level_151.md)

## 153 · Bottle Over Can (lab 9271)

Receptura `soda_blue:sx@-0.36,0.42! cola_glass@-0.4,-0.43 cola_glass@0.55,0.36` odtwarza szkic `level_153.json` (inne są tylko pola `id` i `layout_status`). Cel to obie butelki coli. Puszka leży na boku przed lewą butelką i nie liczy się do celu. Plansza ma 5 zwykłych kul, a progi wynoszą 3★ ≤ 3 i 2★ ≤ 4.

Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły. Maksymalne przesunięcie wyniosło 0,00 mm. Nic nie zostało uszkodzone ani usunięte, a stan końcowy to READY.

### Pierwszy strzał

Celowania pochodzą ze słów planu (binary32 BE) i zostały użyte bez poprawek. Lite, Full i Full z HUD dały te same kontakty, klatki, zaliczenia i pozy.

| Celowanie | Punkt (m) | Pierwszy kontakt kuli | Zaliczenie | Stan po strzale |
| --- | --- | --- | --- | --- |
| Wysokie, `becccccd3fae147bbedc28f6` | (−0,4; 1,36; −0,43) | p02 (butelka) w (−0,3857; 1,3233; −0,2857), klatka 37 | p02, zniszczona w klatce 37 | READY w klatce 69. Puszka p01 i butelka p03 bez ruchu. |
| Niskie, `becccccd3f851eb8bedc28f6` | (−0,4; 1,04; −0,43) | p01 (puszka) w (−0,2896; 0,9843; 0,566), klatka 33 | p02, zniszczona w klatce 38 | READY w klatce 101. Uszkodzona puszka spadła za stół na (0,32; 0,25; −2,12). p03 bez ruchu. |
| Prawe, `3f0ccccd3f90a3d73eb851ec` | (0,55; 1,13; 0,36) | p03 w (0,5257; 1,1019; 0,503), klatka 33 | p03 | READY w klatce 98. p01 i p02 bez ruchu. |

Model miał rację co do pierwszego kontaktu. Wyższy tor trafia butelkę, a niższy puszkę. Niższy strzał też jednak zalicza tylną butelkę, pięć klatek po kontakcie z puszką. Model zakładał, że po kontakcie z puszką strzał nie zaliczy celu. Ta hipoteza okazała się fałszywa.

### Trasy na 3★

| Trasa | Wynik w Lite, Full i Full z HUD |
| --- | --- |
| wysokie → prawe | Zwycięstwo, 3★, 2 strzały, 3 kule w zapasie |
| niskie → prawe | Zwycięstwo, 3★, 2 strzały (puszka spadła ze stołu) |
| prawe → wysokie | Zwycięstwo, 3★, 2 strzały |

W trybach Full gra kończyła się z `Engine.time_scale` = 0,35, czyli ze standardowym spowolnieniem po osiągnięciu celu.

### Przegląd wysokości w Lite

Wykonano 13 pojedynczych strzałów w punkt x = −0,4, z = −0,43, przy wysokościach od 0,84 do 1,40 m.

| y (m) | Pierwszy kontakt | Zaliczenie p02 |
| --- | --- | --- |
| 0,84, 0,88 | stół | nie |
| 0,92 | stół | tak |
| 0,96–1,28 (9 wysokości) | puszka p01 | tak |
| 1,32, 1,40 | butelka p02 | tak |

Każdy strzał, który dosięga butelki ponad krawędzią stołu, ją zalicza. Wybór „nad puszką czy w puszkę” zmienia tylko to, czy niezaliczana puszka spadnie. Na zaliczenia, liczbę strzałów i gwiazdki nie ma wpływu. Opis szkicu („Aim above the blue can to reach the rear bottle”) nie odpowiada więc pomiarom.

### Podobieństwo

Archiwalny `distance.py` z pakietu 9270 dostał argument ze ścieżką kandydata i porównuje go z 151 poziomami z `HEAD`. Żaden poziom nie ma tego samego ani lustrzanego układu. Najbliższe są 149 Quarter-turn Shield (0,086) i 141 Screen and Gap (0,110). Dla porównania najbliższy poziom kampanii dla 151 był w odległości 0,295. Układ powtarza schemat 141: przeszkoda z przodu po lewej, cel z tyłu po lewej i wolny cel po prawej.

## 152 · Cola and Carton (lab 9272 i wariant 9273)

Receptura szkicu `cola_glass@-0.18,0.58 juice_carton@-0.10,-0.51 soda_blue@0.56,0.22` odtwarza `level_152.json` bajt w bajt, poza polem `id`. Oba okna stabilności przeszły na 9272 z przesunięciem 0,00 mm.

Odległość od 141–151 wynosi od 0,154 do 0,514. Najbliższe są 148 Bottle Before Box (0,154), 137 (0,164), 141 (0,171), 146 (0,196) i 149 (0,220). W Lite zwykła kula w celowaniach A (lewa krawędź butelki) i B (niska ściana kartonu) najpierw trafia butelkę p01 i zalicza tylko ją. Celowanie C trafia i zalicza tylko puszkę p03.

Spróbowano jednej zmiany, która miała wyróżnić planszę. Na 9273 pierwszy strzał to przyznana ciężka kula (`ball_sequence` {1: heavy}). Żaden z poziomów 141–151 nie przyznaje specjalnej kuli. Próg 3★ wynosi tam 2 strzały, a 2★ 3 strzały, przy 5 kulach.

| Próba 9273 | Wynik w Lite, Full i Full z HUD |
| --- | --- |
| Ciężka kula w B | Pierwszy kontakt p01 w klatce 32. Zaliczone p01 i p02. |
| Ciężka kula w B, potem zwykła w C | Pierwszy kontakt p03 w klatce 97. Zwycięstwo, 3★ w 2 strzałach. |
| Ciężka kula w A | Pierwszy kontakt p01 w klatce 32. Zaliczona tylko p01. |
| Ciężka kula w C (tylko Lite) | Zaliczona tylko p03 |

Wariant tworzy rzeczywisty wybór. Tylko ciężka kula w linii butelki i kartonu daje dwa zaliczenia. Zwycięska trasa powtarza jednak zapisaną trasę 148. Tam też pierwszy strzał idzie w przednią lewą butelkę stojącą przed celem, a drugi w puszkę po prawej, z wynikiem 3★ w dwóch strzałach. Sylwetka planszy się nie zmieniła i pozostaje w odległości 0,154 od 148 i 0,171 od 141. Tej zmiany nie uznano za wyraźnie odmienną od 141–151.

## Wniosek i następny krok

Poziom 152 nie powstał. Na 153 różnica wysokości celowania nie zmienia wyniku, a układ jest najbliższy 149 i 141 spośród dotychczas mierzonych kandydatów. Na 152 ciężka kula daje prawdziwy wybór, ale trasa powtarza 148, a układ pozostaje bliski 141 i 148.

Kolejny kandydat powinien mieć inną sylwetkę, z odległością od 141–151 co najmniej rzędu 0,3 (jak 151). Musi też mieć wybór, który zmienia zaliczenia lub liczbę strzałów, a nie tylko pierwszy kontakt. Pomysł z przyznaną ciężką kulą (nieużywaną w 141–151) można przenieść na nowy układ.

## Symulacja a urządzenie

Wszystkie wyniki pochodzą z symulacji Godot na Linuksie. Nie było testu na Androidzie ani iOS ani kadrów renderera Mobile.

## Odtworzenie

Archiwum [receipts.tar.gz](alpine_level_152/receipts.tar.gz) zawiera skrypty `measure.gd` (kopia skryptu agent151), `m.sh`, `summ.py` i `distance.py`, receptury i fiksy 9271–9273, 43 surowe wyniki JSON z podsumowaniem, logi stabilności i odczyty odległości. Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS`. Instrukcja jest w `README.txt`. Fiksy umieść w prywatnej kopii repozytorium w `tests/gameplay/levels/`, a `measure.gd` w `tools/agent152/`, po czym uruchom:

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent152/measure.gd -- 9271 "-0.4,1.04,-0.43;0.55,1.13,0.36" fullhud low_AB
```
