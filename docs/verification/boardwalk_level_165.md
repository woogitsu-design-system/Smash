# Boardwalk Alleys 165 · Iron Lane (lab 9517)

Kandydat laboratoryjny 9517 został poziomem 165 „Iron Lane”, piątym na stronie „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Zamyka pierwszą ćwiartkę świata. Lista produktów i `ball_sequence` w `level_165.json` są identyczne z `level_9517.json`. Różnią się tylko pola `id`, `title` i `design`. Projekt świata jest w [boardwalk_alleys.md](../research/boardwalk_alleys.md), a poprzedni poziom w [boardwalk_level_164.md](boardwalk_level_164.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `7e22e38` (164 poziomy; drzewo identyczne z `7d24a3d`, czyli PR #105). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

To pierwszy poziom świata z przyznanymi kulami i z liczącym się odważnikiem. Kule 1 i 4 są ciężkie (`ball_sequence` {1: heavy, 4: heavy}), kule 2, 3 i 5 są zwykłe.

- **Z lewej** stoi liczący się żelazny odważnik p01 (−0,55; −0,30). Za nim, w tej samej linii, stoi liczący się kubek napoju p02 (−0,55; −0,63). Kubek (0,56 m) jest wyższy od odważnika (0,36 m), więc widać go zza odważnika. To „żelazna alejka”: ciężka kula wpycha odważnik w kubek i oba spadają z tylnej krawędzi stołu.
- **Z prawej** stoi w osi działa alejka trzech lekkich przedmiotów na x 0,30, rosnących ku tyłowi: tuba żelków p03 (z 0,40; 0,34 m), wata cukrowa p04 (z 0,00; 0,52 m) i butelka p05 (z −0,40; 0,62 m). Na skraju z prawej z przodu stoi wieżyczka z dwóch małych drewnianych skrzynek p06 i p07, które się nie liczą, a na niej liczący się słoik pomarańczowy p08 (0,72; 0,40; środek na y 1,77).

Cel to `count(6)`. Poziom ma 5 kul, a progi to 3★ ≤ 3 i 2★ ≤ 4. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

Siatki celowań zmierzono w Lite na 165, a tam, gdzie zaznaczono, na 9517 (te same produkty):

- **Odważnik i ciężka kula.** Ciężka kula w przednią ścianę odważnika (x −0,65…−0,45, y 1,0–1,15, płaszczyzna z −0,12) zabiera odważnik i kubek: 20/20. Celowanie nad odważnik (y 1,25–1,3) trafia tylko w kubek. Celowanie y 0,95 trafia najpierw w stół.
- **Odważnik i zwykła kula.** Zwykła kula nigdy nie zdjęła odważnika: 0 z 30 celowań (x −0,65…−0,45, y 1,0–1,32, także górna krawędź). W 25 z nich odważnik przesunął się i strącił kubek. Dwa kolejne trafienia zwykłą kulą w górną krawędź (y 1,13–1,19) też go nie zdjęły (9/9). Ciężka kula 4 po zmarnowanej pierwszej zdejmuje samotny odważnik w 45/45 celowaniach (9517, trzy różne stany stołu po 15).
- **Alejka.** Zwykła kula w przednią tubę (x 0,20–0,43, y 0,95–1,19) zabiera całą alejkę i nic więcej: 24/24. Ciężka kula: 20/20, też tylko alejka.
- **Słoik na skrzynkach.** Zwykła kula w słoik zabiera tylko słoik (15/15), ciężka też (15/15). Kula w skrzynki zwykle zrzuca słoik (9517: 8 z 12), raz zabrała też dwa tylne przedmioty alejki.

Decyzja dotyczy pierwszej, ciężkiej kuli. Trasa na 3★: ciężka kula w odważnik (2 zaliczenia), potem zwykłe kule w alejkę (3) i w słoik (1), w dowolnej kolejności. Ciężka kula w alejkę daje od razu trzy zaliczenia i kusi bardziej niż odważnik (dwa), ale wtedy odważnik czeka na kulę 4. Każde takie otwarcie kończy się najwyżej na 2★ w czterech strzałach.

## Jak powstał układ

Fiksy mają numery 9401–9517. Receptury są w `lab/k1.py`–`lab/k12.py`, przeglądy odległości w `lab/hcA.py`–`lab/hcH.py`.

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| k1 9402 | Koncepcja z projektu świata: dwa liczące się odważniki w jednej linii | Ciężka kula nie zdjęła żadnego (0/9) | Odrzucone |
| k1 9401, 9411, 9412, 9414 | Liczący się odważnik przed dwiema puszkami | Ciężka kula zabiera wszystkie trzy (15/15 na 9411 i 9412), ale zwykła kula przesuwa odważnik i strąca tylną puszkę z krawędzi (11–15/15) | Odrzucone |
| k1 9413, k2 9421–9423 | Odważnik bez zaliczenia jako taran przed niskimi puszkami lub tubą | Ciężka kula 15/15, zwykła 1/15. Kadr Mobile z poziomu 164 pokazał, że niskie przedmioty za odważnikiem są z działa całkiem zasłonięte | Odrzucone (czytelność) |
| k3, k4 9431–9444 | Alejka słoików rosnących ku tyłowi (dżem przed dzbankiem lub słoikiem kulkowym) | Ciężka kula zabiera oba słoiki (21–28/30), ale zwykła kula w górną krawędź przedniego słoika (y 1,13) też zabiera oba (3–4/30) | Odrzucone (ucieczka) |
| k5, k6 9451–9464 | Liczący się odważnik przed wysokim przedmiotem, różne odległości od tylnej krawędzi | Odważnik na z −0,15 i −0,10 (x −0,38) nie spada po ciężkiej kuli (0/30). Na z −0,25 spada w 19/30 celowań siatki. Na z −0,30 i x −0,30 lub −0,38 spada tylko w 10 i 15 z 30 | Odważnik musi stać dalej z tyłu i z boku |
| k9 9491–9494 | Sama żelazna alejka (x −0,45…−0,55, z −0,30…−0,35, kubek za odważnikiem) | Ciężka kula w ścianę 20/20 na każdym fiksie, zwykła kula nigdy nie zdjęła odważnika (0/30) | Lewa strona gotowa |
| k7 9471, 9472 | Żelazna alejka, wieżyczka i para kubków lub butelek na kostkach lodu | Para z przodu zasłania tor kuli do odważnika (6/15). Strzały w parę strącały wieżyczkę albo kubek za odważnikiem | Odrzucone (trzy grupy to za dużo) |
| k8 9481–9483 | Wieżyczka z przodu pośrodku, alejka z prawej | Wieżyczka ociera się o tor ciężkiej kuli do odważnika (9/15) | Odrzucone |
| k10 9501 | Wieżyczka z lodowego słupa za alejką z prawej (0,70; −0,30) | Strzały w alejkę strąciły też puszkę z wieżyczki (9/20) | Odrzucone |
| k11, k12 9505–9515 | Wieżyczka z lodowego słupa z prawej z przodu | Boczne celowania w przednią tubę (x ≥ 0,35) spychają ją w słup i strącają puszkę (3–8/24) | Odrzucone |
| k12 9516 | Dwie drewniane skrzynki i puszka coli | Alejka czysta (24/24), ale odległość 0,312 | Odrzucone |
| k12 9517 | Dwie drewniane skrzynki i słoik pomarańczowy | Alejka czysta, odległość 0,325 | **Kandydat 9517** |

Numery fiksów nie powtarzały się. Odległości na etapie przeglądu liczył `lab/swl.py`, a końcową `lab/distance.py`.

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 165 w Lite, real-scene i z wiązką 6 nie znalazł trasy na 3 strzały (najlepiej 5/6). To pułapka zachłanności: ciężka kula w alejkę daje trzy zaliczenia, a w odważnik dwa, więc wiązka wypełnia się otwarciami w alejkę. Na 9517 wiązka 10 też nie wystarczyła. Z wiązką 16 (`SOLVE_BEAM=16`) solwer wygrał w trzech strzałach: ciężka kula w punkt (−0,55; 0,91; −0,63), która trafia odważnik, potem alejka (0,41; 0,97; 0,40) i słoik (0,84; 1,77; 0,39). Tak samo na 9517. Poziom 160 miał tę samą cechę (Lite i real-scene bez wygranej, wiązka 6 tak).
- 200 losowych tras na 9517 bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 40 na 3★, 94 na 2★, 21 na 1★, 45 bez gwiazdek. Każda trasa na 3★ zaczynała się od odważnika i kubka. 200 tras z celowaniem we wszystkie przedmioty: 21 na 3★, wszystkie z tym samym otwarciem.
- Wymuszone ciężkie otwarcia na 9517, po 80 losowych kontynuacji: środek alejki (0,3; 1,1; 0,57), góra alejki (0,3; 1,3; 0,57), nisko w alejkę (0,3; 0,9; 0,7), słoik (0,72; 1,77; 0,55), skrzynki (0,72; 1,2; 0,6), nad odważnikiem (−0,55; 1,3; −0,12), kubek nad odważnikiem (−0,55; 1,42; −0,63), nisko przed odważnik (−0,55; 0,86; 0,1) i pudło. Wynik to 0 tras na 3★ z 720. Po każdym z tych otwarć 2★ zostało osiągalne (10–55 tras na 80). Kontrolnie poprawne otwarcia: ściana odważnika (−0,55; 1,07; −0,12) dała 57/80 tras na 3★, a zewnętrzna krawędź (−0,78; 1,07; −0,12) 58/80.

## Trasy w trzech trybach

Celowania w zapisie binary32: odważnik (−0,55; 1,07; −0,12) to `-0.550000011920929, 1.0700000524520874, -0.11999999731779099`, alejka (0,3; 1,1; 0,57) to `0.30000001192092896, 1.100000023841858, 0.5699999928474426`, a słoik (0,72; 1,77; 0,55) to `0.7200000286102295, 1.7699999809265137, 0.550000011920929`.

| Trasa | Pierwsze kontakty (klatka) | Zaliczenia na strzał (klatki) | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: ciężka w odważnik → alejka → słoik | p01 (36), p03 (109), p08 (190) | p02, p01 (75, 93); p05, p04, p03 (155–173); p08 (190) | 3★, 3 strzały |
| B: ciężka w odważnik → słoik → alejka | p01 (36), p08 (110), p03 (176) | p02, p01; p08 (110); p05, p04, p03 (222–240) | 3★, 3 strzały |
| W: ciężka w alejkę → słoik → pudło → ciężka w odważnik | p03 (33), p08 (116), p01 (320) | p05, p04, p03; p08; nic; p02, p01 (359, 377) | 2★, 4 strzały |

Na 165 i na 9517 wszystkie trzy trasy dały w Lite, Full i Full z HUD identyczne pierwsze kontakty, klatki kontaktów, klatki zaliczeń i gwiazdki. Odważnik i kubek spadają z tylnej krawędzi, alejka też, a słoik ze skrzynek. Przesunięcia klatek od wody scenerii, znanego z 161, 163 i 164, tu nie było.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 9517 i na 165. Maksymalne przesunięcie wyniosło 0,12 mm, przechylenie 0,00°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (164 poziomy z HEAD) dla `level_165.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 127 (0,325), 158 (0,328), 164 (0,336), 135 (0,337) i 163 (0,340). Do 141–164 odległość wynosi od 0,328 (158) do 0,563 (142). Do poziomów z ciężką kulą i odważnikiem: 152 0,406, 156 0,478, 160 0,343.
- Kadr Mobile (`runs/r165.png` w archiwum, `tools/gameplay/render_level.sh 165`): z lewej granatowy odważnik z gwiazdką, a nad nim widać kubek z wieczkiem. Z prawej zielona tuba żelków, a nad nią niebieska wata i wierzch butelki. Obok stoją dwie skrzynki ze słoikiem pomarańczowym. Wszystkie sześć liczących się przedmiotów jest widocznych. Licznik pokazuje 0/6, a licznik kul pokazuje ikonę ciężkiej kuli. Na stole nie ma znacznika ochrony.
- Receptura `level(165, "boardwalk", "Iron Lane", count(6), 5, (3, 4), …, balls={1: "heavy", 4: "heavy"})` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_165.json` i dopisał 165 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `boardwalk_alleys` to teraz [161, 165].
- `tests/gameplay/solutions.json`: nowy wpis 165 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 165 zwycięstw na 3★ w 773 strzałach, 0 porażek i jeden nieaktualny hash (165). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `a8e6ec30edad0c2e` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Potem `level_hashes.gd` podał 165 aktualnych hashy.
- Testy: `test_data.gd` sprawdza zakres [161, 165]. `test_progression.gd`: wygrana na 164 prowadzi teraz do 165 i nie kończy strony. Nowy test `test_boardwalk_alleys_continues_after_level_164` sprawdza stary zapis ze stroną [161, 164] i ukończonym 164: gra wznawia się na 165, wyniki, monety i ulepszenie zostają, powtórka 164 wraca do 165, a wygrana na 165 kończy obecną stronę. `test_menus.gd` sprawdza zapis z ukończonym 164: mapa zostaje na stronie Boardwalk Alleys, wybiera grywalny 165, 161–164 są ukończone, 165 bieżący, a dalsze poziomy zablokowane.

Wyniki pełnego zestawu (`tools/sandbox.sh agent165 import && tools/ci/run_tests.sh /tmp/ssbox/agent165`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 90/90, 1076 asercji |
| Menu | 534 sprawdzenia, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Stockowy solwer w trybach Lite, real-scene i z wiązką 6 nie znajduje 3★. Wygrywa dopiero z wiązką 16. Przyczyną jest zamierzona pokusa: ciężka kula w alejkę zalicza więcej niż w odważnik. Zapisana trasa w `solutions.json` to ręczna trasa A.
- Decyzja jest prosta: ciężka kula musi trafić odważnik. Poziomy 152, 156 i 160 uczyły już, że żelazo zdejmuje tylko ciężka kula. Tu po raz pierwszy w świecie alejek ciężka kula pcha liczący się odważnik w głąb jego linii.
- Odważnik liczy się do celu, ale nic na stole tego nie wyróżnia. Licznik 0/6 i opis poziomu mówią, że trzeba go zdjąć.
- Strzał w skrzynki pod słoikiem raz zabrał też dwa tylne przedmioty alejki (1/12). To dodatkowe zaliczenie, które nie skraca trasy poniżej trzech strzałów.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_165.tar.gz](boardwalk_level_165/receipts_165.tar.gz) (SHA-256 `a5cc46247c77fc7808cefcb2984445c0b99f700714652d9a4dff02d31984daee`, 291 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `k1.py`–`k12.py`, przeglądy odległości `hcA.py`–`hcH.py`, `swl.py`, skrypty budowania i siatek `bld.sh`, `probe.sh`, `rnd.sh`, `dist.sh`, `gr.py`, `gs.py`, `hl.sh`, `hj.sh`, `hk.sh`, `s8.sh`, `s10.sh`, `s11.sh`, `s71.sh`, `s72.sh`, `forced.sh`, `modes.sh`, `m.sh`, `solve.sh`, `stab.sh` i `distance.py`), fiksy `fixtures/level_94*.json` i `level_95*.json`, skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent165/`) i surowe wyniki `runs/` (siatki, solwer, stabilność, losowe trasy, trzy trasy w trzech trybach, `dist165.json`, `replay_all.log`, `ci.log`, kadry `r9517.png` i `r165.png`). Część siatek k1 i pierwsza siatka k3 biegły po cztery naraz w jednym pudełku sandboxa; kilka z nich nie zwróciło wyników (9414, 9431–9433 w pierwszym podejściu), a pozostałe zapisano tak, jak wyszły. Późniejsze siatki miały osobne pudełka.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent165/measure.gd -- 165 "-0.55,1.07,-0.12;0.3,1.1,0.57;0.72,1.77,0.55" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent165/rnd.gd -- 165 80 101 "0.3,1.1,0.57" 1
SOLVE_BEAM=16 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 165 165 /tmp/solve165
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 165 165
```
