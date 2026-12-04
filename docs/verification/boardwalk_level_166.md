# Boardwalk Alleys 166 · Corner Pocket (lab 9191)

Kandydat laboratoryjny 9191 został poziomem 166 „Corner Pocket”, szóstym na stronie „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Lista produktów i `ball_sequence` w `level_166.json` są identyczne z `level_9191.json`. Różnią się tylko pola `id`, `title` i `design`. Projekt świata jest w [boardwalk_alleys.md](../research/boardwalk_alleys.md), a poprzedni poziom w [boardwalk_level_165.md](boardwalk_level_165.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `95f67be` (165 poziomów; drzewo identyczne z `16cfb61`, czyli PR #106). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Poziom 165 uczył ciężkiej kuli. Tu przyznane kule są odbijające: kule 1 i 4 to kule odbijające (`ball_sequence` {1: bounce, 4: bounce}), kule 2, 3 i 5 są zwykłe. Nowością jest strzał z bandy: alejka nie stoi w osi działa, tylko w poprzek stołu, i zbiera ją dopiero kula odbita z boku.

- **Pośrodku z tyłu** stoi nieliczący się żelazny odważnik p01 (0,20; −0,55), obrócony o 45°. Z działa widać go jako romb. Na nim stoją dwie nieliczące się kostki lodu p06 i p08 (też obrócone o 45°), a na górze liczący się niebieski napój p10 (środek na y 2,19).
- **Z lewej** stoi rząd w poprzek stołu: liczące się puszka p02 (−0,28; −0,08), słoik dżemu p03 (−0,62; −0,18) i puszka p04 (−0,94; −0,08). Rząd jest schodkowy (środkowy słoik stoi 10 cm dalej), a ciężki słoik w środku zatrzymuje łańcuch przewracania. Z działa żadna kula nie biegnie wzdłuż rzędu.
- **Z prawej z przodu** stoją trzy nieliczące się worki z piaskiem p05, p07 i p09 (0,62; 0,45), a na nich liczący się słoik pomarańczowy p11 (środek na y 1,71).

Cel to `count(5)`. Poziom ma 5 kul, a progi to 3★ ≤ 3 i 2★ ≤ 4. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

Siatki celowań zmierzono w Lite na 9191 (te same produkty co 166):

- **Banda i kula odbijająca.** Kula odbijająca w lewą ścianę odważnika (x 0,0–0,10, y 0,95–1,09) odbija się w lewo wzdłuż z ≈ −0,1…−0,2 i zabiera cały rząd: 12/12. Zwykła kula w te same punkty zsuwa się po ścianie w tył i nie zabiera nic: 0/12.
- **Rząd i zwykła kula.** Zwykła kula w rząd nigdy nie zabrała trzech przedmiotów naraz: 0 z 68 celowań (51 nisko, 17 wysoko). Zabiera jeden albo dwa. Kula odbijająca prosto w rząd zabrała cały rząd 1 raz na 15 (w prawy bok wewnętrznej puszki, opis niżej).
- **Napój na wieży.** Zwykła kula w napój zabiera tylko napój (12/12), kula odbijająca też (12/12). Strzały w kostki zrzucają napój albo nic (zwykła 6 z 9, odbijająca 5 z 9).
- **Słoik na workach.** Zwykła kula w słoik zabiera tylko słoik w 14/15 celowań, raz zabrała też napój. Kula odbijająca: 15/15, tylko słoik. Zwykła kula w worki nie zabrała nic (10/10).

Decyzja dotyczy pierwszej, odbijającej kuli. Trasa na 3★: kula odbijająca w lewą ścianę odważnika (3 zaliczenia), potem zwykłe kule w napój (1) i w słoik (1), w dowolnej kolejności. Każdy inny cel pierwszej kuli zostawia rząd na kulę 4 i daje najwyżej 2★.

## Jak powstał układ

Fiksy mają numery 9041–9192. Receptury są w `lab/k1.py`–`lab/k15.py`, przeglądy odległości w `lab/hc1.py`–`lab/hc11.py`.

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| k1 9041–9046 | Odważnik pod 45° z tyłu pośrodku, rząd puszek z tyłu (z −0,5) | Kula odbijająca po lewej ścianie leci w bok na z ≈ −0,2 i mija rząd; zwykła kula zsuwa się w tył i zabiera cały rząd (6/15) | Odrzucone |
| k2 9051–9055 | Rząd na torze odbicia (z −0,10) | Odbijająca w lewą ścianę: rząd 9/9, zwykła 0/15. Zasada działa | Prymityw gotowy |
| k3–k5 9061–9084 | Płaskie rzędy z przerwami 1 cm, potem rząd schodkowy | Płaski rząd przewraca się łańcuchem po zwykłej kuli w wewnętrzny bok (2–7/30). Schodkowy 9081: zwykła 0/30 | Rząd musi być schodkowy |
| hc1–hc3, 9091 | Wysoka wieża z lodu z przodu z prawej | Odległość 0,324, ale wieża zasłania alejkę w kadrze Mobile (`r9091.png`) | Odrzucone (czytelność) |
| k6–k8 9095–9114 | Wieża na bandzie, alejka w osi działa z prawej (x 0,64) | 9114: banda 12/12, ale 30/200 losowych tras na 3★ — odbicia od alejki biegną w rząd | Odrzucone (ucieczka) |
| k9, k10 9121–9134 | Ekrany z odważników, kubki, krótsze alejki | Ekran przecina linię działo–banda, butelka stoi na linii rzędu; 1–26/200 tras na 3★ | Odrzucone |
| k11 9141–9144 | Rząd z ciężkim przedmiotem w środku | 9142 (puszka, dżem, puszka): zwykła 0/68 cały rząd. Kubki, napój i jabłko w środku przeciekały (1–5) | Środek rzędu: dżem |
| 9142 (pełny) | Rząd z dżemem i alejka w osi działa | 14/200 tras na 3★: odbita od alejki kula zahacza wewnętrzną puszkę | Alejka w osi działa odpada |
| k12 9151–9154 | Bez alejki: rząd, wieża na bandzie, słoik na workach | Solwer: banda + górny słup zabrały oba słoiki naraz (3★ w 2) | Odrzucone |
| k13 9161–9164 | Słoik na workach przesunięty do (0,62; 0,45) | 9163 czysty w siatkach, ale po upadku wieży słup z lodu jako taran zabiera rząd (7/360) | Odrzucone |
| k14 9181–9184 | Kule {1, 4} odbijające; wieża z trzech kostek | 9182: taran 0/360, ale gruz z trzech kostek przesunął wewnętrzną puszkę (1 ucieczka na 1920 wymuszonych tras, 3/480 w ram2) | Odrzucone |
| k15 9191 | Dwie kostki lodu i napój na bandzie, reszta jak 9182 | Wszystkie siatki czyste, taran 0/240, ram2 0/360, 0/1760 wymuszonych tras | **Kandydat 9191** |

Numery fiksów nie powtarzały się. Odległości na etapie przeglądu liczył `lab/swl.py`, a końcową `lab/distance.py`.

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 166 wygrał we wszystkich trzech trybach w trzech strzałach. Lite: (0,37; 0,98; −0,55) → (0,22; 0,87; −0,58) → (0,62; 1,86; 0,45). Pierwsza kula odbijająca zahacza dolny worek i odbija się w rząd, potem kostki zrzucają napój, a ostatnia kula zabiera słoik. Real-scene i wiązka 6: (0,03; 0,98; −0,55) → (0,29; 0,87; −0,67) → (0,62; 1,71; 0,45), czyli otwarcie w środek bandy. Na 9191 wynik był taki sam.
- 200 losowych tras na 9191 bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 12 na 3★, 32 na 2★, 85 na 1★, 71 bez gwiazdek. Każda trasa na 3★ zaczynała się od kuli odbijającej w rząd przez bandę. 200 tras z celowaniem we wszystkie przedmioty: 2 na 3★, obie z odbiciem od odważnika.
- Wymuszone złe otwarcia na 9191, po 80 losowych kontynuacji, osobno z celowaniem w liczące się przedmioty i we wszystkie (11 × 80 × 2 = 1760 tras): napój (0,2; 2,19; −0,38), środek wieży (0,2; 1,76; −0,38), dolna kostka (0,2; 1,36; −0,38), słoik (0,62; 1,71; 0,45), nisko w słoik (0,62; 1,55; 0,45), worki (0,62; 1,0; 0,62), prawa ściana bandy (0,3; 1,0; −0,45), dżem (−0,62; 1,0; −0,1), zewnętrzna puszka (−0,94; 1,0; 0,0), środek wewnętrznej puszki (−0,28; 1,0; 0,05) i pudło (1,9; 4,4; 0). Wynik to 0 tras na 3★. Kontrolnie lewa ściana bandy (0,0; 1,0; −0,45) dała 80/80 (liczące się) i 7/80 (wszystkie).
- Po złym otwarciu 2★ zostało osiągalne. W losowych kontynuacjach z celowaniem w liczące się: słoik 23/80, środek wewnętrznej puszki 22/80, nisko w słoik 16/80, napój 13/80, zewnętrzna puszka 10/80, dżem i pudło po 1/80. Po prawej ścianie bandy, worku, środku wieży i dolnej kostce losowe trasy doszły najwyżej do 1★, ale ręczne kontynuacje (`p9191_2star.jsonl`) potwierdziły 2★ po pudle, worku, środku wieży, dżemie, zewnętrznej puszce, napoju i słoiku: kula 4 jest znowu odbijająca i zbiera rząd przez bandę.
- Taran (`ram.sh`): kula odbijająca w kawałki wieży (lewo, środek, prawo), zwykła w słoik, potem 40 losowych strzałów: 0/240 tras na 3★. `ram2.sh` (słoik albo pudło, potem zwykła kula w kawałki wieży): 0/360.

## Trasy w trzech trybach

Celowania w zapisie binary32: banda (0,05; 1,02; −0,45) to `0.05000000074505806, 1.0199999809265137, -0.44999998807907104`, napój (0,2; 2,19; −0,38) to `0.20000000298023224, 2.190000057220459, -0.3799999952316284`, a słoik (0,62; 1,71; 0,45) to `0.6200000047683716, 1.7100000381469727, 0.44999998807907104`.

| Trasa | Pierwsze kontakty (klatka Lite / Full) | Zaliczenia na strzał (klatki Lite / Full) | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: odbijająca w bandę → napój → słoik | p01 (37/37), p10 (115/116), p11 (192/193) | p03, p04, p02 (73, 75, 91) / p04, p03, p02 (75, 79, 91); p10 (175/175); p11 (192/193) | 3★, 3 strzały |
| B: odbijająca w bandę → słoik → napój | p01 (37/37), p11 (111/112), p10 (211/212) | rząd jak w A; p11 (111/112); p10 (271/271) | 3★, 3 strzały |
| W: odbijająca w napój → słoik → pudło → odbijająca w bandę | p10 (38/38), p11 (216/216), p01 (445/446) | p10 (102/101); p11 (216/216); nic; p04, p03, p02 (481, 481, 499 / 482, 482, 500) | 2★, 4 strzały |

Na 166 i na 9191 wszystkie trzy trasy dały w Lite, Full i Full z HUD te same pierwsze kontakty, te same zaliczenia na strzał i te same gwiazdki. Full i Full z HUD mają identyczne klatki. Między Lite a Full jest przesunięcie od wody scenerii, znane z 161, 163 i 164: rząd spada z lewej krawędzi do morza, w pierwszym strzale dżem zalicza się w klatce 73 (Lite) i 79 (Full), więc kolejność usunięć to p03, p04, p02 w Lite i p04, p03, p02 w Full. Późniejsze kontakty i zaliczenia w Full przychodzą o 1 klatkę później. Na trasie W napój zalicza się w klatce 102 (Lite) i 101 (Full).

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 9191 i na 166. Maksymalne przesunięcie wyniosło 0,31 mm, przechylenie 0,02°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (165 poziomów z HEAD) dla `level_166.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 163 (0,3195), 82 (0,3199), 110 (0,326), 76 (0,329) i 125 (0,346). Do bliskich poziomów świata: 157 0,359, 161 0,537, 162 0,520, 164 0,377, 165 0,415. Odległość jest powyżej progu 0,3, ale tuż pod celem 0,32 (opis w „Otwartych kwestiach”).
- Kadr Mobile (`runs/r166.png` w archiwum, `tools/gameplay/render_level.sh 166`): z lewej rząd dwóch puszek i niebieskiego słoika dżemu, pośrodku granatowy odważnik z gwiazdką widziany jako romb, na nim dwie kostki lodu i niebieska puszka napoju z błyskawicą, z prawej trzy worki ze słoikiem pomarańczowym. Wszystkie pięć liczących się przedmiotów jest widocznych. Licznik pokazuje 0/5, a licznik kul pokazuje ikonę kuli odbijającej. Na stole nie ma znacznika ochrony.
- Receptura `level(166, "boardwalk", "Corner Pocket", count(5), 5, (3, 4), …, balls={1: "bounce", 4: "bounce"})` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_166.json` i dopisał 166 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `boardwalk_alleys` to teraz [161, 166].
- `tests/gameplay/solutions.json`: nowy wpis 166 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 166 zwycięstw na 3★ w 776 strzałach, 0 porażek i jeden nieaktualny hash (166). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `f7d4214aa5f858bd` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Potem `level_hashes.gd` podał 166 aktualnych hashy.
- Testy: `test_data.gd` sprawdza zakres [161, 166]. `test_progression.gd`: wygrana na 165 prowadzi teraz do 166 i nie kończy strony. Nowy test `test_boardwalk_alleys_continues_after_level_165` sprawdza stary zapis ze stroną [161, 165] i ukończonym 165: gra wznawia się na 166, powtórka 165 wraca do 166, a wygrana na 166 kończy obecną stronę. `test_menus.gd` sprawdza zapis z ukończonym 165: mapa zostaje na stronie Boardwalk Alleys, wybiera grywalny 166, 161–165 są ukończone, 166 bieżący, a dalsze poziomy zablokowane.

Wyniki pełnego zestawu (`tools/sandbox.sh agent166 import && tools/ci/run_tests.sh /tmp/ssbox/agent166`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 91/91, 1097 asercji |
| Menu | 549 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Stabilność (zestaw CI) | 166 poziomów, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Odległość do najbliższych poziomów (163: 0,3195, 82: 0,3199) jest powyżej progu 0,3, ale tuż pod celem 0,32. Warianty powyżej 0,33 miały wyższe wieże (9182: 0,340, ale z ucieczką przez gruz; 9163: taran ze słupa lodu) i nie przeszły pomiarów decyzji.
- Kula odbijająca w prawy bok wewnętrznej puszki (x −0,20 i −0,15) trafia puszkę, potem bandę i też zabiera cały rząd (3 z 3 celowań; x −0,25 tylko puszkę). To druga poprawna linia otwarcia, nie ucieczka: nadal wymaga kuli odbijającej i bandy. Z niej korzysta część losowych tras na 3★.
- Po niektórych złych otwarciach (prawa ściana bandy, worki, kawałki wieży) losowe kontynuacje doszły najwyżej do 1★. Ręczne kontynuacje z kulą 4 w bandę dają 2★.
- W Full rząd spada do morza i klatki zaliczeń przesuwają się względem Lite (dżem 73 i 79), jak na 161, 163 i 164. Kontakty, zaliczenia na strzał i gwiazdki są te same.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_166.tar.gz](boardwalk_level_166/receipts_166.tar.gz) (SHA-256 `5939e786f8cd648332fdc3b2b4e0f46ceb7e844984177255a8ec6df15c81c1ed`, 715 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `k1.py`–`k15.py`, przeglądy odległości `hc1.py`–`hc11.py`, `swl.py`, `rs.py`, `gr.py`, `gs.py`, `distance.py`, skrypty budowania, siatek i pomiarów `bld.sh`, `probe.sh`, `rnd.sh`, `dist.sh`, `bank.sh`, `rowg.sh`, `rowq.sh`, `towg.sh`, `full.sh`, `full2.sh`, `ram.sh`, `ram2.sh`, `eval1.sh`, `forced.sh`, `forced9163.sh`, `runforced.sh`–`runforced3.sh`, `hj.sh`, `hl.sh`, `tr.sh`, `modes.sh`, `m.sh`, `solve.sh` i `stab.sh`), fiksy `fixtures/level_9041.json`–`level_9192.json`, skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent166/`; `rnd.gd` zapisuje też punkty celowania) i surowe wyniki `runs/` (siatki, solwer, stabilność, losowe i wymuszone trasy, taran, trzy trasy w trzech trybach, `dist166.json`, `replay_all.log`, `replay_out.json`, `ci.log`, kadry `r9091.png`, `r9191.png` i `r166.png`). Kadry pośrednich kandydatów (9095, 9096, 9163, 9182) pominięto, żeby zmniejszyć archiwum. Polecenia z `tools/agent166/` uruchamiano w repozytorium laboratorium (`/tmp/agent166/repo`), gdzie te skrypty leżą pod `res://tools/agent166/`.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent166/measure.gd -- 166 "0.05,1.02,-0.45;0.2,2.19,-0.38;0.62,1.71,0.45" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent166/rnd.gd -- 166 80 101 "0.62,1.71,0.45" 1
SOLVE_REAL=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 166 166 /tmp/solve166
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 166 166
```
