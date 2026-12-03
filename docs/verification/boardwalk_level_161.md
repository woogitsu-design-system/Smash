# Boardwalk Alleys 161 · One Ball Down the Lane (lab 9671)

Kandydat laboratoryjny 9671 został poziomem 161 „One Ball Down the Lane”, pierwszym na nowej, dziewiątej stronie mapy „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Lista produktów w `level_161.json` jest identyczna z `level_9671.json`. Różnią się tylko pola `id`, `title` i `design`. Strona używa istniejącej scenerii Boardwalk, jej muzyki, skórki stołu i palety. Projekt świata i uzasadnienie wyboru są w [boardwalk_alleys.md](../research/boardwalk_alleys.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `3d5abf1`/`b6e4630`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Po prawej stoi alejka. Jej ściany to dwie leżące długie skrzynie `wood_crate_long` obrócone o 90°, p04 (0,05; 0,1) i p05 (0,79; 0,1), nieliczące się. Między nimi, w osi działa, stoją trzy liczące się przedmioty: tuba chipsów p01 (0,42; 0,55), karton mleka p02 (0,42; 0,15) i pomarańczowa butelka p03 (0,42; −0,25). Po lewej stoją dwie nieliczące się kostki lodu p06 (−0,37; 0,3) i p07 (−0,79; 0,3). Na nich stoją dwie liczące się tuby chipsów p08 i p09. Cel to `count(5)`, poziom ma 5 zwykłych kul, a progi to 3★ ≤ 2 i 2★ ≤ 3.

- **Kula w przód alejki** zabiera całą linię: 13 z 20 celowań w przednią tubę (x 0,34–0,50, y 0,93–1,29) zaliczyło trzy przedmioty. Linia znika też po celowaniach nad przednią tubą w karton (4/6) i w butelkę (4/6). Wszystkie 10 celowań na wysokości y 1,17 i 1,29 zabrało całą linię. Część linii dały cztery celowania na y 0,93 (pierwszy kontakt to stół) i trzy na y 1,05 (x 0,34, 0,38 i 0,50).
- **Kula między tubami** (x −0,64 do −0,52) zabiera obie tuby: 9/9 celowań. **Kula w jedną tubę** zabiera tylko ją: 14/15 i 15/15 celowań (jedno celowanie przy wewnętrznej krawędzi zabrało obie).
- **Ściany** niczego nie zaliczają: 18/18 celowań w wewnętrzną i zewnętrzną skrzynię.

Trasa na 3★ to alejka i przerwa między tubami, w dowolnej kolejności. Każde inne otwarcie zostawia dwie grupy na dwa strzały, więc daje najwyżej 2★. To poziom otwierający świat. Ma jedną lekcję: linia w osi działa spada od jednej kuli.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| e1 9601–9606 | Linia 4 kartonów (ciastka, cereal, mleko, precle, soki, lodowe słupki) w osi działa, słoik na końcu | Kula wypycha za stół prawie całą linię. Na 9601 15/15 celowań zrzuciło słoik z końca linii | Mechanika alejki |
| e2 9611–9615 | Domino po przekątnej, pudełka obrócone o 45° | `layout_tool.py` liczy obrysy jako prostokąty AABB, więc pudła pod 45° muszą stać co najmniej 0,66 m od siebie. Przy wysokości 0,5 m nie tworzą łańcucha | Odrzucone |
| e3 9621–9624 | Schodkowy łańcuch pudełek (krok x −0,2, z −0,3) | Kula zabiera pierwsze pudło, a kolejne przesuwają się o 0,1–0,2 m i stoją dalej: 1 zaliczenie słoika w 24 celowaniach | Domino odrzucone |
| f1 9631–9645 | Alejka bez ścian + para tub | Lekka linia tuba–karton–butelka: 17/20 celowań zabiera całość (9633). Słoik dżemu z przodu zatrzymuje kulę: 8/20 tylko słoik. Odległość od kampanii 0,16–0,24 (139, 146) | Za blisko 139 |
| sw/sw2/sw3 | Statyczne przeglądy odległości (ok. 1 900 wariantów) | Ściany z długich skrzyń i para na postumentach podnoszą odległość do ok. 0,30–0,36 | Rodzina ze ścianami |
| f3/f4 9661–9672 | Alejka ze ścianami + para tub/szklanek na kostkach lodu | 9671: linia 13/20, przerwa 9/9, pojedyncze tuby 14/15 i 15/15, ściany 0/18, odległość 0,311 (126) | **Kandydat** |
| f5 9681–9689 | Niski przód alejki (puszka, popcorn, galaretka, orzeszki), żeby było widać tył | Linia rzadziej znika w całości: 1–6/20, orzeszki 11/20, ale odległość 0,265 | Odrzucone |
| f6 9691–9695 | Schodki: tył alejki na postumentach | Widać całą linię, ale kula zatrzymuje się na postumencie: całość 0–9/20 | Odrzucone |

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 9671 w trybie Lite, real-scene i z wiązką 6: 3★ w dwóch strzałach. Lite i real-scene: karton (0,42; 1,24; 0,15) → para (−0,47; 1,47; 0,30). Wiązka 6: przód alejki (0,42; 1,07; 0,55) → para (−0,46; 1,47; 0,30). Na poziomie 161 Lite dał ten sam wynik.
- 200 losowych tras bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 11 tras na 3★. Dziewięć zaczynało od alejki, dwie od pary, wszystkie przez całą alejkę i obie tuby. 200 tras z celowaniem we wszystkie przedmioty: 2 trasy na 3★, obie tą samą drogą.
- Wymuszone złe otwarcia, po 80 losowych kontynuacji każde: jedna tuba p08, jedna tuba p09, lewa krawędź alejki (0,32; 1,05; 0,55), niskie celowanie w alejkę (0,36; 0,93; 0,55), wewnętrzna ściana, zewnętrzna ściana, pudło. Wynik to 0 tras na 3★ z 560. Po każdym otwarciu w 1–42 trasach osiągnięto 2★, tylko po strzale w zewnętrzną ścianę 2★ nie wypadło.

## Trasy w trzech trybach

Celowania w zapisie binary32: alejka (0,42; 1,17; 0,55) to `0.41999998688697815, 1.1699999570846558, 0.550000011920929`, przerwa między tubami (−0,58; 1,47; 0,3) to `-0.5799999833106995, 1.4700000286102295, 0.30000001192092896`.

| Trasa | Pierwsze kontakty (klatka) | Zaliczenia, kolejność | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: alejka → przerwa | p01 (33), p08 (Lite 120, Full 115) | p03, p02, p01; p09, p08 | 3★, 2 strzały |
| B: przerwa → alejka | p08 (34), p01 (105) | p09, p08; p03, p02, p01 | 3★, 2 strzały |
| W: tuba p08 → alejka → tuba p09 | p08 (34), p01 (101), p09 (192) | p08; p03, p02, p01; p09 | 2★, 3 strzały |

Full i Full z HUD dały identyczne klatki na wszystkich trasach. Trasa W jest identyczna we wszystkich trzech trybach. Na trasach A i B zgadzają się kontakty, zaliczenia, ich kolejność i gwiazdki. Klatki zaliczeń przedmiotów z alejki różnią się w Full od Lite o 1–6 klatek (A: p01 103 w Lite, 98 w Full; B: p01 185 i 179). Te przedmioty lecą za tył stołu nad morze. Pozycje w chwili zaliczenia różnią się dopiero po wejściu w obszar wody, więc najbardziej prawdopodobną przyczyną jest woda scenerii Boardwalk, której nie ma w Lite. W Alpine Trials nie było wody. Przyczyny nie sprawdzono osobnym pomiarem.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 9671 i na 161. Maksymalne przesunięcie wyniosło 0,03 mm, przechylenie 0,00°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (160 poziomów z `3d5abf1`) dla 9671: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 126 (0,311), 135 (0,312), 139 (0,317), 134 (0,319) i 129 (0,335). Do 141–160 odległość wynosi od 0,366 (151) do 0,577 (145). Ten sam wynik daje plik `level_161.json`.
- Kadr Mobile (`runs/r161.png` w archiwum): przednia tuba stoi między dwiema skrzyniami. Nad nią widać górną krawędź kartonu i szyjkę butelki. Z lewej stoją dwie tuby na niebieskich kostkach lodu. Licznik pokazuje 0/5. Karton jest w większości zasłonięty, ale gracz widzi trzy przedmioty w jednej linii.
- Receptura `level(161, "boardwalk", "One Ball Down the Lane", count(5), 5, (2, 3), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_161.json` i dopisał 161 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: nowa strona `boardwalk_alleys` z zakresem [161, 161], odblokowana po ukończeniu `alpine_trials`. Pola `environment_scene`, `music`, `platform_skin` i `palette` są takie jak w `boardwalk`, a `fallback_world` to `boardwalk`. `i18n/strings.csv`: `WORLD_BOARDWALK_ALLEYS` = „Boardwalk Alleys” / „Alejki na molo”.
- `tests/gameplay/solutions.json`: nowy wpis 161 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 161 zwycięstw na 3★ w 762 strzałach, 0 porażek i jeden nieaktualny hash (161). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `468142375c5fecdf` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Potem `level_hashes.gd` podał 161 aktualnych hashy.
- Testy: `test_data.gd` sprawdza dziewięć stron, zakres [161, 161] i to, że Boardwalk Alleys używa scenerii Boardwalk i odblokowuje się po Alpine Trials. `test_progression.gd`: Boardwalk Alleys jest ostatnią grywalną stroną, a 161 należy do niej i używa świata `boardwalk`. Stare testy wznawiania 145–159 przycinają listę światów do ośmiu stron. Test po 159 sprawdza, że wygrana na 160 prowadzi do 161 i odblokowuje `boardwalk_alleys`. Nowy test `test_alpine_trials_unlocks_boardwalk_alleys_on_old_and_new_saves` sprawdza stary zapis z ukończonym 160: gra wznawia się na 161, wyniki, monety i ulepszenie zostają, a wygrana na 161 kończy jednopoziomową stronę. `test_menus.gd` sprawdza dziewięć stron, Alpine Trials z L141–L160, stronę 9 z mapą Boardwalk i zapis z ukończonym 160: mapa otwiera Boardwalk Alleys, wybiera grywalny 161 i ładuje `Boardwalk.tscn`.

Wyniki pełnego zestawu (`tools/sandbox.sh agent161 import && tools/ci/run_tests.sh /tmp/ssbox/agent161`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 86/86, 992 asercje |
| Menu | 494 sprawdzenia, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Karton mleka jest w większości zasłonięty przez przednią tubę. Niższy przód alejki poprawiał widoczność, ale linia rzadziej spadała w całości (f5), a schodki z postumentami zatrzymywały kulę (f6).
- 7 z 20 celowań w przód alejki zabiera tylko część linii. Wszystkie mają y ≤ 1,05. Celowanie w górną połowę tuby zabiera całość.
- Klatki zaliczeń w Full różnią się od Lite o kilka klatek (woda, patrz wyżej). Wyniki są takie same.
- Poziom jest łatwy. Ma jedną lekcję i 2 strzały solwera.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_161.tar.gz](boardwalk_level_161/receipts_161.tar.gz) (SHA-256 `167aced6e86690b4ec8c7d29ac6db22dcc3b2c1ec8752053151220341ec57a71`, 278 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `e1.py`–`e3.py`, `f1.py`–`f6.py`, przeglądy `sw*.py`, skrypty siatek `gg.sh`, `bat1.sh`, `unf.sh`, `forced.sh`, `modes161.sh` i `distance.py`), fiksy `fixtures/level_96*.json`, skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent161/`) i surowe wyniki `runs/`. Sumy kontrolne wszystkich plików są w `SHA256SUMS`.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent161/measure.gd -- 161 "0.42,1.17,0.55;-0.58,1.47,0.3" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent161/rnd.gd -- 161 80 20000 "-0.37,1.47,0.3" 1
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 161 161
```
