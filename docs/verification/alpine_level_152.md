# Alpine Trials 152 · Iron Before the Jars (po szkicach 153 i 152 bez awansu)

Poziomem 152 został kandydat 9286 „Iron Before the Jars”. Jego pomiary są w [sekcji 9286](#152--iron-before-the-jars-lab-9286). Wcześniejsze szkice 153 i 152 opisują sekcje poniżej, bez zmian.

## Szkice 153 i 152 bez awansu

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

## 152 · Iron Before the Jars (lab 9286)

Kandydat laboratoryjny 9286 stał się poziomem 152, dwunastym na stronie Alpine Trials. Plik `level_152.json` jest taki sam jak `level_9286.json`, poza polami `id`, `title` i `design`. Na środku stołu, z tyłu (z = −0,6), stoi żelazny odważnik p02, który liczy się do celu. Po bokach (x = ±0,75, z = −0,2) stoją dwa słupki z dwóch lodowych filarów. Filary nie liczą się do celu, a na każdym słupku stoi słoik (p06 i p07). Cel to usunięcie wszystkich trzech przedmiotów. Poziom ma 5 kul i progi 3★ ≤ 3 oraz 2★ ≤ 4. Pierwsza kula to przyznana ciężka kula (`ball_sequence` {1: heavy}). Pozostałe są zwykłe.

Metalowego odważnika nie da się zniszczyć. Zalicza się dopiero wtedy, gdy spadnie ze stołu. Decyzja dotyczy tego, na co wydać ciężką kulę. Ciężka kula zrzuca odważnik jednym strzałem, a zwykła tylko go przesuwa. Słoiki pękają od zwykłej kuli.

Wszystkie pomiary wykonano w Godot 4.6 stable `89cea1439` na Linuksie (headless, `--fixed-fps 60`), na bazie `4f7ad56`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

### Jak powstał układ

1. Statyczne sito (`screen.py`: ostrzeżenia układu, odległość od 1–151 tą samą sygnaturą co `distance.py`, raport dostępu) zastąpiło wstępne przebiegi w Godocie. Rodzina „słupki ze słoikami” (9301–9308) dała 0,29–0,36 od 141–151.
2. Pierwsza wersja (9304) miała z przodu długą skrzynię zamiast odważnika. Odrzucono ją, a także jej warianty 9280–9284 ze skrzynią w z od 0,45 do −0,5. Zwykła kula wycelowana w górną krawędź skrzyni (y 1,16–1,24, |x| ≤ 0,3) najpierw ją pęka, a potem trafia drugi raz i niszczy. W siatce 72 celowań stało się tak w 13–21 przypadkach na wariant. Ciężka kula nie była więc potrzebna.
3. W rodzinie z odważnikiem (9285–9289) ciężka kula zrzucała go w każdym z 5 sprawdzonych celowań przy z = −0,45, −0,6 i −0,7. Przy z = −0,7 jeden zwykły strzał w górną krawędź (y 1,13–1,18, x = 0) przewracał odważnik za stół. Przy z = −0,45 i −0,6 taki strzał nie zrzucał go w żadnym celowaniu. Wybrano z = −0,6, bo ciężka kula ma tam większy zapas.

### Pojedynczy strzał w odważnik (Lite, 9286)

| Próba | Siatka | Wynik |
| --- | --- | --- |
| Zwykła kula, po ciężkiej w lewy słoik | x od −0,2 do 0,2 co 0,05, y od 0,90 do 1,26 (14 wysokości), 126 celowań | odważnik nie spadł ani razu |
| Ciężka kula, pierwszy strzał | ta sama siatka, 126 celowań | zalicza dokładnie p02 w 107 celowaniach. Nie zalicza przy y = 0,90 (kula trafia krawędź stołu) i przy wysokim trafieniu w wierzch (y 1,22–1,26). |
| Dwie zwykłe kule w górną krawędź | x ∈ {−0,1; 0; 0,1}, y 1,12–1,20 | zrzucają odważnik przy y 1,13–1,18 (x = 0) i 1,16–1,17 (x = ±0,1) |
| Zwykłe kule w środek ściany (0; 0,98; −0,6) | — | każdy strzał przesuwa odważnik o ok. 135 mm. Po trzech strzałach stoi w z = −1,006, nadal na stole. |

### Trasy w trzech trybach

Celowania to punkty świata. W zapisie binary32 BE są to: odważnik `000000003f7ae148bf19999a` (0; 0,98; −0,6), lewy słoik `bf400000400d70a4be4ccccd` (−0,75; 2,21; −0,2) i prawy słoik `3f400000400d70a4be4ccccd` (0,75; 2,21; −0,2). Dla trasy B górna krawędź odważnika to (0; 1,15; −0,6). Każdą trasę uruchomiono na 9286 i na ID 152 w trybach Lite, Full bez HUD i Full z HUD. Wszystkie 18 przebiegów dało te same kontakty kuli, klatki, zaliczenia i wynik dla danej trasy. Pozycje ocalałych brył różniły się o mniej niż 1 mm, a różnice większe dotyczyły tylko filara leżącego już za stołem.

| Trasa | Kontakty kuli (klatka) | Zaliczenia | Wynik |
| --- | --- | --- | --- |
| A: ciężka w odważnik → lewy słoik → prawy słoik | p02 (37), p06 (137), p07 (189) | p02 spada za stół w klatce 83 (bez zniszczenia), p06 i p07 pękają przy kontakcie | Zwycięstwo, 3★, 3 strzały, 2 kule w zapasie |
| B: ciężka w lewy słoik → prawy słoik → 2 × zwykła w górną krawędź odważnika | p06 (37), p07 (105), p02 (157), p02 (267) | p06, p07, a w klatce 310 p02 | Zwycięstwo, 2★, 4 strzały |
| C: ciężka w lewy słoik → prawy słoik → 3 × zwykła w środek ściany odważnika | p06, p07, p02 (157, 244, 337) | tylko p06 i p07 | Porażka po 5 strzałach. Odważnik stoi na stole w z = −1,006. |

Wybór ciężkiej kuli zmienia więc liczbę strzałów i gwiazdki. Ciężka kula w odważnik daje 3★ w trzech strzałach. Ciężka kula w słoik daje co najwyżej 2★, i to tylko po dwóch dokładnych trafieniach w górną krawędź. Po trafieniach w środek ściany kończy się porażką. Kolejność słoików w trasie A nie ma znaczenia: solwer wybrał prawy przed lewym. W trybach Full gra po zwycięstwie kończyła się z `Engine.time_scale` = 0,35, czyli ze standardowym spowolnieniem.

### Solwer, stabilność i podobieństwo

- Standardowy solwer (`slow_solvability.gd`, Lite) na 9286: 3★ w 3 strzałach, 203 symulacje, trasa (0; 0,98; −0,6) → (0,75; 2,21; −0,2) → (−0,75; 2,11; −0,2). Z `SOLVE_REAL=1` (pełna scena): 3★ w 3 strzałach, 203 symulacje. Pierwszy strzał był ten sam, a ostatni trafił dolny filar lewego słupka.
- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły na 9286 i na 152. Maksymalne przesunięcie wyniosło 0,3 mm, przechylenie 0,01°. Nic nie zostało uszkodzone ani usunięte, a stan końcowy to READY.
- `distance.py` (archiwalny skrypt agent152, porównanie z 151 poziomami z `HEAD`) dla `level_152.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 73 Ice Cream Parlour (0,300), 103 Switchback Ice (0,304) i 123 Cooling Loop (0,339). Dla 141–151 odległości wynoszą od 0,362 (144 Trestle Break) do 0,570, a 151 jest w odległości 0,366. Żaden z poziomów 141–151 nie przyznaje specjalnej kuli ani nie każe zrzucać odważnika.

### Integracja i powtórki

- Receptura `level(152, …, balls={1: "heavy"})` w `tools/gameplay/level_recipes.py`. `layout_tool.py build` zapisał `data/levels/level_152.json` i dopisał 152 do `level_plan.json` i `index.json` (z `ball_sequence`). Żaden inny plik poziomu się nie zmienił. Narzędzie zgłosiło `ok` dla 152.
- `data/worlds.json`: Alpine Trials obejmuje 141–152.
- `tests/gameplay/solutions.json`: nowy wpis 152 to trasa A z dokładnymi wartościami binary32 (`sims` 0). Hash `64a82c2a23261f88` pochodzi z powtórki Godota. Przed jego zapisem odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 152 zwycięstwa na 3★ w 741 strzałach, 0 porażek, jeden brakujący hash (152). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash wpisano bez `merge_solutions.py --stamp`. Wpis 152 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 12 węzłów na stronie, zapis z ukończonym 150 (151 bieżący, 152 zablokowany) oraz zapis z ukończonym 151, który wybiera grywalny 152. `test_data.gd` sprawdza zakres [141, 152]. Nowy test `test_progression.test_alpine_trials_continues_after_level_151` sprawdza stary zapis ograniczony do 151: wznowienie na 152, zachowane wyniki, monety i ulepszenie oraz to, że 152 kończy stronę. Test dla 150 sprawdza teraz, że 151 prowadzi do 152.

Wyniki pełnego zestawu (`tools/sandbox.sh agent152b import && tools/ci/run_tests.sh /tmp/ssbox/agent152b`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 77/77, 792 asercje |
| Menu | 233 sprawdzenia, 0 błędów |
| Hashe poziomów | 152 poziomy aktualne |
| Stabilność | 152 poziomy, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

### Otwarte kwestie

- Gracz, który wyda ciężką kulę na słoik i potem trafia odważnik w środek, przegrywa. Do 2★ prowadzą tylko dwa trafienia w górną krawędź. Opis poziomu mówi, że tylko ciężka kula zrzuca odważnik jednym strzałem. Czy to wystarczy jako podpowiedź, rozstrzygnie dopiero test na urządzeniu.
- Żelazny odważnik pierwszy raz liczy się do celu (wcześniej w 123, 134 i 140 był tylko przeszkodą). Nie sprawdzono, czy HUD lub opis wyraźnie to pokazuje.
- Nie było kadrów renderera Mobile dla 152 ani testu na Androidzie lub iOS.

### Odtworzenie

Archiwum [receipts_152.tar.gz](alpine_level_152/receipts_152.tar.gz) (SHA-256 `946ee641951f33a0d2aca5e71a6bfee77fdf5b04df52995be91c46049da76218`) zawiera skrypty `measure.gd` i `probe.gd`, wrappery, `screen.py`, `distance.py`, receptury c1–c6, fiksy 9280–9289 i 9304, surowe wyniki JSON i siatki, logi stabilności, solwera, powtórki i testów oraz `NOTES.md`. Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_152`. Skrypty `measure.gd` i `probe.gd` umieść w prywatnej kopii repozytorium pod `tools/agent152b/`, a fiksy w `tests/gameplay/levels/`. Potem uruchom:

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent152b/measure.gd -- 152 "0,0.98,-0.6;-0.75,2.21,-0.2;0.75,2.21,-0.2" fullhud A
```

Trzeci argument przyjmuje wartości `lite`, `full` (bez HUD) lub `fullhud`.
