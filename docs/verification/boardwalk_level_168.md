# Boardwalk Alleys 168 · Before the Turn (lab 9855)

Kandydat laboratoryjny 9855 został poziomem 168 „Before the Turn”, ósmym na stronie „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Lista produktów i `platform` (z `turn_step_degrees` 90) w `level_168.json` są identyczne z `level_9855.json`. Różnią się tylko pola `id`, `title` i `design`. Projekt świata jest w [boardwalk_alleys.md](../research/boardwalk_alleys.md), a poprzedni poziom w [boardwalk_level_167.md](boardwalk_level_167.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt). Laboratorium powstało na `1615417` (167 poziomów); `main` po scaleniu PR #108 (`d3713d7`) ma te same dane poziomów. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Poziomy 165–167 miały przyznane kule (ciężką, odbijającą, wybuchową). Poziom 168 ma tylko zwykłe kule, a decyzję daje układ na obrotnicy: stół obraca się o 90° po każdym strzale, który nie kończy poziomu. Strzały padają więc przy 0°, 90°, 180° i 270°. To pierwsza obrotnica w Boardwalk Alleys (wcześniej 110, 113, 120, 123, 134, 145, 149, 155).

- **Z lewej** stoi alejka w osi działa (x −0,70): liczące się kubeł popcornu p04 (z 0,45), karton soku p05 (z 0,05) i butelka p06 (z −0,35). Przy 180° alejka znowu stoi w osi działa, po prawej stronie, butelką do przodu.
- **Z tyłu** stoją dwa nieliczące się słupki w poprzek strzału (z −0,30; x 0,10 i 0,76). Każdy ma od dołu worek z piaskiem, żelazny odważnik, dwa worki i odważnik, wszystkie obrócone o 90°. Na nich stoją liczące się wata cukrowa p19 (środek na y 2,44) i butelka p20 (y 2,49). Przy 90° słupki stoją w osi działa (x −0,30), watą do przodu.
- **Z prawej z przodu** stoi liczący się słoik pomarańczowy p07 (0,40; 0,62) przed nieliczącym się stosem czterech worków z piaskiem (0,40; 0,15; góra na y 1,68). Przy 180° słoik stoi za stosem i za słupkami. Przy 270° znowu stoi z przodu, po lewej.

Cel to `count(6)`. Poziom ma 5 zwykłych kul, a progi to 3★ ≤ 3 i 2★ ≤ 4. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

Siatki celowań zmierzono w Lite na 9855 (te same produkty co 168), a siatki słupków na 9844 (te same słupki, słoik i stos 0,1 m bardziej w lewo):

- **Alejka.** Kula w przedni kubeł przy 0° zabiera całą alejkę: 16/16 (x −0,76…−0,64; y 0,95–1,25). Przy 180°, po słoiku i słupkach, kula w przednią butelkę zabiera całą alejkę: 9/9.
- **Słupki w osi (90°).** Jedna kula zabiera watę i butelkę: 15 z 20 celowań. Pozostałe 5 to niskie celowania (y 2,24), które trafiają w górny odważnik i nic nie zaliczają (9844).
- **Słupki w poprzek (0° i 180°).** Jedna kula nigdy nie zabrała obu przedmiotów: 0 ze 136 celowań (17 × 4 przy każdym kącie, y 2,24–2,54; 9844).
- **Słoik przy 0°.** 10 z 12 celowań zabiera tylko słoik, 2 zabierają też butelkę alejki. W gęstej siatce (36 celowań) żadne nie zabrało słoika z całą alejką.
- **Słoik przy 180°.** Po otwarciu alejką i słupkach żadne celowanie nie zaliczyło słoika: 0 z 29 (słoik, stos) i 0 z 98 w gęstej siatce (x −0,90…0,14, y 1,0–1,6, płaszczyzna z 0,15). Razem 0 ze 127.

Trasa na 3★ jest jedna: słoik przy 0°, słupki przy 90°, alejka przy 180°. Otwarcie alejką, naturalny wybór, zostawia słoik ukryty za stosem przy trzecim strzale. Słoik wraca dopiero przy 270°, czyli w czwartym strzale, więc wynik to najwyżej 2★.

## Jak powstał układ

Fiksy mają numery 9801–9993. Receptury `b1.py`–`b16.py` i `d1.py`–`d5.py` są w `lab/`, wspólne funkcje w `lib.py`, a `d2.py` to szablon ze słupkami i stosem. Po przerwie numery 9841–9845 (`d5.py`) i 9851–9855 (`b16.py`) użyto drugi raz. Wcześniejsze fiksy o tych numerach (`b1.py`, `b2.py`) odtwarza `lab/bld.sh` z receptury.

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| b1 9841–9844 | Płaski stół: alejka z ciężkim słoikiem na końcu, poprzeczny rząd, słoik | Odległość 0,15–0,25 (148, 162, 164) | Odrzucone |
| b2–b5 9851–9886 | Rząd na długiej skrzyni (most) na nogach z odważników albo worków | Odległość do 0,323 (9885). 9885: alejka 4/4, most w osi po obrocie 2/2, trasa na 3★ działa. Słoik za mostem jest niewidoczny, a jego worek po 180° zasłania alejkę | Prymityw działa |
| b7–b10 9901–9936 | Alejka z lewej z dzbanem lemoniady (albo słoikiem) na końcu, most z tyłu z prawej | Przy 180° dzban z przodu tarana alejkę: 1 z 12 (9921), 0–7 z 35 (9931–9936), chaotycznie | Kolejność przez ciężki koniec odpada |
| b11 9941–9944 | Koncepcja „teraz albo nigdy”: lekka alejka, słoik przed stosem, który zasłania go po 180° | 9941: alejka 16/16, trasa 9/9, słoik przy 180° 0/20. Rząd trzech przedmiotów na moście przewraca się łańcuchem (2/10 przy 180°) | Rząd za gęsty |
| b12, b13 9951–9974 | Inne rzędy na moście, dwa przedmioty na moście, stos z worków | Dwa przedmioty: 0/68 w poprzek, 10/10 w osi. 9972: solwer 3★ w 3, ale 5 z 200 losowych tras na 3★: niskie celowanie w krawędź skrzyni zsuwa most i zrzuca oba przedmioty | Most odpada |
| b14 9981–9993 | Dwa słupki z worków z odważnikiem na górze | 0 ze 136 w poprzek, 20/20 w osi. Stos z trzech worków: odbicie od odważnika słupka trafia słoik przy 180° (2 z 98). Cztery worki (9993): 0/98 | Stos z czterech worków |
| d2–d5 9801–9845 | Przegląd odległości (materiały słupków i stosu, przedmioty alejki) | Pięciowarstwowe słupki 9844: 0,340. Karton soku w środku alejki widać z działa | 9844 |
| 9844 | Pełny zestaw | Solwer 3★ w **dwóch** strzałach: kula w lewą krawędź słoika odbija się w lewo i zabiera alejkę | Odrzucone |
| b16 9851–9855 | Słoik i stos dalej w prawo | 9855 (słoik (0,40; 0,62), stos x 0,40): słoik z całą alejką 0/36 | **Kandydat 9855** |

W archiwum są fiksy w wersji końcowej. Odległości liczył `lab/distance.py` (kampania 1–167 z HEAD).

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 168 wygrał we wszystkich trzech trybach w trzech strzałach. Lite: (0,26; 1,13; 0,15) → (−0,39; 2,49; −0,76) → (0,70; 1,18; −0,45). Real-scene: (0,30; 1,05; 0,62) → (−0,41; 2,44; −0,10) → (0,70; 1,04; −0,45). Wiązka 6: jak Lite, ale trzecia kula (0,70; 1,04; −0,45). Każde otwarcie trafia najpierw słoik (p07) i zalicza go z kartonem i butelką alejki. Drugi strzał to słupki w osi, trzeci to kubeł popcornu. Na 9855 wynik był taki sam.
- 200 losowych tras na 9855 bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 2 na 3★, 63 na 2★, 47 na 1★, 88 bez gwiazdek. Obie trasy na 3★ zaczynały się od słoika. 200 tras z celowaniem we wszystkie przedmioty: 0 na 3★.
- Wymuszone złe otwarcia na 9855, po 80 losowych kontynuacji, osobno z celowaniem w liczące się przedmioty i we wszystkie (11 × 80 × 2 = 1760 tras): środek alejki (−0,7; 1,04; 0,45), wysoko (−0,7; 1,25; 0,45), nisko (−0,7; 0,92; 0,45), wysoko w tył alejki (−0,7; 1,4; −0,35), wata (0,1; 2,44; −0,3), butelka na słupku (0,76; 2,49; −0,3), środek prawego słupka (0,76; 1,7; −0,3), nisko w lewy słupek (0,1; 1,2; −0,3; trafia dolny worek stosu), nad słoikiem (0,4; 1,65; 0,62), stół (0,0; 0,85; 0,3) i pudło (1,9; 4,4; 0). Wynik to 0 tras na 3★.
- Po złym otwarciu 2★ zostało osiągalne po każdym z jedenastu otwarć (kontynuacje z celowaniem w liczące się przedmioty): wysoko w alejkę 50/80, tył alejki 47/80, środek alejki 38/80, nad słoikiem i stół po 19/80, nisko w lewy słupek 17/80, prawy słupek 15/80, wata 12/80, pudło 11/80, nisko w alejkę 10/80, butelka na słupku 8/80.
- Celowanie w górę stosu (0,4; 1,5; 0,15) trafia najpierw słoik i zalicza słoik z watą. To otwarcie słoikiem, nie złe otwarcie: 2 z 80 kontynuacji dało 3★.

## Trasy w trzech trybach

Celowania w zapisie binary32: słoik (0,4; 1,05; 0,62) to `0.4000000059604645, 1.0499999523162842, 0.6200000047683716`, słupki przy 90° (−0,3; 2,44; −0,09) to `-0.30000001192092896, 2.440000057220459, -0.09000000357627869`, alejka przy 180° (0,7; 1,11; 0,35) to `0.699999988079071, 1.1100000143051147, 0.3499999940395355`. Otwarcie alejką (−0,7; 1,04; 0,45) to `-0.699999988079071, 1.0399999618530273, 0.44999998807907104`, słoik przy 270° (−0,62; 1,05; 0,4) to `-0.6200000047683716, 1.0499999523162842, 0.4000000059604645`, a celowanie w ukryty słoik przy 180° (−0,4; 1,05; −0,62) to `-0.4000000059604645, 1.0499999523162842, -0.6200000047683716`.

| Trasa | Pierwsze kontakty (klatka Lite / Full) | Zaliczenia na strzał (klatki Lite / Full) | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: słoik → słupki (90°) → alejka (180°) | p07 (32/32), p19 (118/118), p06 (242/241) | p07; p19, p20 (p19 195/192); p04, p06, p05 (281, 283, 287 / 280, 282, 286) | 3★, 3 strzały |
| W: alejka → słupki (90°) → pudło → słoik (270°) | p04 (33/33), p19 (132/132), p07 (422/421) | p04, p05, p06; p19, p20 (p19 209/206); —; p07 (422/421) | 2★, 4 strzały |
| X: alejka → słupki (90°) → ukryty słoik (180°) → słoik (270°) | p04 (33/33), p19 (132/132), p01 (256/255), p07 (340/339) | p04, p05, p06; p19, p20 (p19 209/206); —; p07 (340/339) | 2★, 4 strzały |

Wszystkie trzy trasy dały w Lite, Full i Full z HUD te same pierwsze kontakty, te same zaliczenia na strzał i te same gwiazdki. Full i Full z HUD mają identyczne klatki. W Full wata z drugiego strzału jest zaliczona 3 klatki wcześniej niż w Lite (spada do morza), a wszystkie późniejsze kontakty i zaliczenia przychodzą 1 klatkę wcześniej. Takie przesunięcie od wody scenerii znamy z 161, 163, 164, 166 i 167. Trasa X pokazuje, że kula w ukryty słoik przy 180° trafia dolny worek lewego słupka i nic nie zalicza.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 9855 i na 168. Maksymalne przesunięcie wyniosło 2,88 mm, przechylenie 0,13°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (167 poziomów z HEAD) dla `level_168.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 166 (0,334), 66 (0,348), 163 (0,353), 125 (0,361) i 64 (0,362). Do poziomów świata: 161 0,480, 162 0,494, 164 0,378, 165 0,468, 167 0,394. Obrotnice 155 i 149 są daleko (0,466 i więcej).
- Kadr Mobile (`runs/r168.png` w archiwum, `tools/gameplay/render_level.sh 168`): z lewej z przodu czerwono-biały kubeł popcornu, nad nim zielona góra kartonu soku i zakrętka butelki. Z prawej z przodu żółty słoik pomarańczowy przed stosem jasnych worków z czerwonymi gwiazdkami. Z tyłu dwa słupki z worków i granatowych odważników, na nich wata cukrowa i pomarańczowa butelka. Widać wszystkie sześć liczących się przedmiotów; z butelki w alejce widać tylko zakrętkę. Licznik pokazuje 0/6 i pięć zwykłych kul.
- Receptura `level(168, "boardwalk", "Before the Turn", count(6), 5, (3, 4), …, turn_step_degrees=90)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_168.json` i dopisał 168 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `boardwalk_alleys` to teraz [161, 168].
- `tests/gameplay/solutions.json`: nowy wpis 168 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 168 zwycięstw na 3★ w 782 strzałach, 0 porażek i jeden nieaktualny hash (168). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `102344304afb6435` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Potem `level_hashes.gd` podał 168 aktualnych hashy.
- Testy: `test_data.gd` sprawdza zakres [161, 168]. `test_progression.gd`: wygrana na 167 prowadzi teraz do 168 i nie kończy strony. Nowy test `test_boardwalk_alleys_continues_after_level_167` sprawdza stary zapis ze stroną [161, 167] i ukończonym 167: gra wznawia się na 168, powtórka 167 wraca do 168, a wygrana na 168 kończy obecną stronę. `test_menus.gd` sprawdza zapis z ukończonym 167: mapa zostaje na stronie Boardwalk Alleys, wybiera grywalny 168, 161–167 są ukończone, 168 bieżący, a dalsze poziomy zablokowane.

Wyniki pełnego zestawu (`tools/sandbox.sh agent168 import && tools/ci/run_tests.sh /tmp/ssbox/agent168`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 93/93, 1139 asercji |
| Menu | 585 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Stabilność (zestaw CI) | 168 poziomów, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Kula w lewą krawędź słoika zabiera często słoik z jednym lub dwoma przedmiotami alejki (11 z 36 celowań; solwer otwiera właśnie tak). To nadal otwarcie słoikiem i trasa ma trzy strzały, ale przy 9844 (słoik 0,1 m bliżej alejki) takie odbicie zabierało całą alejkę i solwer wygrywał w dwóch strzałach. Przesunięcie o 0,1 m usunęło to w siatce 36 celowań; to granica, której nie warto zmniejszać.
- Obrotnica pojawiła się wcześniej niż w planie świata (slot 10), bo 168 miał mieć decyzję bez przyznanych kul. Kolejne poziomy z obrotnicą powinny używać innego układu niż „teraz albo nigdy”.
- Z butelki w alejce widać z działa tylko zakrętkę nad kartonem soku.
- Przedmiot ukryty po obrocie (słoik przy 180°) nie jest widoczny w tym strzale. Na starcie widać wszystkie sześć.
- W Full wata ze słupków spada do morza i klatki zaliczeń przesuwają się względem Lite o 1–3 klatki. Kontakty, zaliczenia na strzał i gwiazdki są te same.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_168.tar.gz](boardwalk_level_168/receipts_168.tar.gz) (SHA-256 `f37d930042bcbcc984dde5d6b1c698b56d5328cd97d684335656cd364b451fde`, 349 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `b1.py`–`b16.py`, `d1.py`–`d5.py`, `lib.py`; skrypty `plib.py`, `pr.py`, `bat.py`, `bat2.py`, `row.py`, `lane.py`, `c180.py`, `cgrid.py`, `rs.py`, `distance.py`, `bld.sh`, `probe.sh`, `rnd.sh`, `dist.sh`, `forced.sh`, `runforced.sh`, `runforced2.sh`, `modes.sh`, `m.sh`, `solve.sh`, `stab.sh`; pozostałe skrypty przejęto z laboratorium 167), fiksy `fixtures/` w wersji końcowej, skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent168/`) i surowe wyniki `runs/` (siatki, solwer, stabilność, losowe i wymuszone trasy, trzy trasy w trzech trybach, `dist168.json`, `replay_all.log`, `ci.log`, logi testów Pythona, kadr `r168.png` i zestawienie kadrów wariantów alejki `cmp1.png`). Polecenia z `tools/agent168/` uruchamiano w repozytorium laboratorium (`/tmp/agent168/repo`).

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent168/measure.gd -- 168 "0.4,1.05,0.62;-0.3,2.44,-0.09;0.7,1.11,0.35" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent168/rnd.gd -- 168 80 101 "-0.7,1.04,0.45" 1
SOLVE_REAL=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 168 168 /tmp/solve168
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 168 168
```
