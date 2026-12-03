# Alpine Trials 158 · Strike the Beam (lab 9997)

Kandydat laboratoryjny 9997 został poziomem 158 „Strike the Beam”, osiemnastym na stronie Alpine Trials. Lista produktów w `level_158.json` jest identyczna z `level_9997.json`. Różnią się tylko pola `id`, `title` i `design`. Cel `count(4)` i progi gwiazdek są takie same jak w laboratorium.

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `188ce5b`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu. [Poziom 157](alpine_level_157.md) · [Poziom 154 (lekcja zewnętrznego słupka)](alpine_level_154.md#154--free-the-outer-leg-lab-9347) · [Poziom 155](alpine_level_155.md)

## Układ i decyzja

Z lewej stoi brama ustawiona wzdłuż osi strzału. Przednią nogą jest lodowy słupek p01 (−0,35; 0,0). Tylną nogą jest żelazny odważnik p02 (−0,35; −0,6) z puszką toffi p05 na wierzchu. Obie nogi mają tę samą wysokość 0,62. Na nogach leży długa skrzynia p08 (−0,35; −0,3) obrócona o 90°, a na niej w jednej linii z działem stoją dwa liczące się słoiki: `jam_red` p11 (−0,332; −0,1) i `jam_orange` p12 (−0,368; −0,5). Z prawej z przodu stoją dwie liczące się galaretki `gummy_tub`, p09 (0,55; 0,6) i p10 (0,633; 0,15). Każda stoi na kolumnie z małej skrzynki i kostki lodu, a obie są w jednej linii z działem. Cel to wszystkie cztery liczące się przedmioty. Poziom ma 5 zwykłych kul. Progi to 3★ ≤ 2 i 2★ ≤ 3.

Z działa brama wygląda jak kolumna: lodowy słupek, czoło skrzyni i słoik na górze. Drugi słoik i żelazna noga są schowane z tyłu. Decyzja dotyczy tego, gdzie trafić bramę:

- **Noga.** Poziomy 154 i 155 uczyły strzału w nogę. Tu kula w lodowy słupek tylko wsuwa go pod skrzynię, a brama stoi dalej. Pierwszy strzał w środek słupka nie zaliczył słoika w 42 celowaniach siatki i w 600 losowych trasach.
- **Słoik.** Kula w przedni słoik zalicza najwyżej ten jeden. Tylny słoik zostaje na skrzyni.
- **Belka.** Kula w czoło skrzyni spycha ją do tyłu, a oba słoiki spadają za tylną krawędź stołu. Tak samo jest w Lite i w Full.

Belka i przednia galaretka dają 3★ w dwóch strzałach. Każde inne otwarcie kosztuje jeden strzał, więc najlepszy wynik to 2★ w trzech strzałach. Poziom jest łagodniejszy niż 156 i 157, bo po złym otwarciu 2★ zostaje w zasięgu.

Na 154 i 155 zwolniony słupek był rozwiązaniem. Tu lekcja jest odwrócona: tę bramę trzeba trafić w belkę.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| 9901–9906 | Chroniona szklanka za parą puszek | Puszki przelatują nad szklanką (12/12 bezpiecznie), turkusowa puszka na trzech poziomach rozbija parę | Odrzucone |
| 9911–9928 | Brama z dwóch lodowych słupków, długa skrzynia, dwa przedmioty na górze (wcześniejszy agent) | Belka 15/15 albo 9/9 par, słoik 10/15. Noga: na 9×9 siatce zwykle 0, ale 1/9 par i późne zaliczenia | Obiecujące, za mała próbka |
| 9930–9938, 9950–9959 | Ta sama brama w różnych miejscach stołu (siatka nogi 5 × 5) | Noga: 0–5/25 par w jednym strzale, z późnymi zaliczeniami do 8/25 | Za rzadko 0 |
| 9960–9965 | Najlepsze miejsca, gęsta siatka nogi 6 × 7 | Noga: 5–12/42 par po dwóch strzałach. Skrzynia spada razem z nogą, a słoiki lecą 5–9 m | Brama z dwóch lodowych nóg odrzucona |
| 9940–9941 | Nogi z małych skrzynek | Nic nie spada ze stołu w żadnym celowaniu | Odrzucone |
| 9945–9949 | Sztywna brama: przednia noga z lodu, tylna z odważnika i puszki toffi | 9948: belka 18/18 par, słoik 0/15 par, noga 1/42 (tylko celowanie w górną krawędź słupka, y + 0,22) | Prymityw działa |
| 9970–9999 | Sztywna brama i druga para na kolumnach (puszki, galaretki, kubki; kolumny z odważników, lodu, skrzynek) | Odległość 0,24–0,31. Para obok bramy dostawała kulę odbitą od nogi (9995 w pierwszej wersji: noga zaliczyła obie puszki, raz wszystkie cztery w drugim strzale) | Para musi stać z przodu, poza stożkiem odbicia |
| 9997 | Brama z lewej (−0,35; −0,3), galaretki z prawej z przodu na kolumnach ze skrzynki i kostki lodu | Odległość 0,310, pomiary niżej | 9997 → poziom 158 |

## Siatki pojedynczych strzałów (Lite, 9997)

Każde celowanie kończy celowe pudło (1,9; 4,4; 0). Zaliczenia z późnych upadków też są więc widoczne.

| Próba | Siatka | Wynik |
| --- | --- | --- |
| Czoło belki | x −0,41…−0,29 (6), y 1,51/1,63/1,75, z = 0,22 (18) | 16 × oba słoiki w pierwszym strzale, 1 × oba po pudle, 1 × 0. Wszystkie chybienia mają y 1,75, czyli kontakt z górną krawędzią skrzyni |
| Przedni słoik | x −0,43…−0,27 (5), y 2,04/2,10/2,16, z = −0,1 (15) | 15 × jeden słoik (przedni), 0 × para |
| Środek nogi | x −0,43…−0,27 (6), y 0,89–1,33 (7), z = 0,0 (42) | 42 × 0 zaliczeń, także po pudle |
| Krawędzie nogi | x −0,57/−0,54/−0,51 i −0,19/−0,16/−0,13, y 0,95–1,25 (4), z = 0,0 (24) | Lewa strona 12 × 0. Prawa strona (x ≥ −0,16, kula ociera się o krawędź) 3 × para, 3 × jeden słoik, 6 × 0 |
| Galaretki | x 0,47…0,63 (5), y 1,67/1,73/1,79, z = 0,6 (15) | 15 × obie |
| Kolumna galaretki | x 0,49/0,55/0,61, y 0,95–1,4 (4), z = 0,6 (12) | 1 × obie, 9 × jedna, 2 × 0 |

Pełna scena (Full): sześć celowań w czoło belki (narożniki i środek, x −0,41…−0,29, y 1,51–1,69), a potem kula w przednią galaretkę (0,55; 1,73; 0,6), dało za każdym razem 3★ w dwóch strzałach (oba słoiki, potem obie galaretki).

## Ucieczki: solwer i losowe trasy

- Standardowy solwer (`slow_solvability.gd`) na 158: Lite i real-scene wygrały 3★ w dwóch strzałach przez (−0,35; 1,76; −0,30) → (0,63; 1,24; 0,15). Wiązka 6 wygrała przez (−0,23; 1,63; −0,30) → (0,55; 1,73; 0,60). Pierwszym kontaktem obu pierwszych strzałów jest belka p08 (`solverfirst158.jsonl`), więc solwer zaczyna od belki.
- Losowe trasy (`rnd.gd`: losowa bryła na stole, 5 punktów celowania, bieżąca poza) bez narzuconego otwarcia: 400 tras na 9997. 26 dało 3★. 21 otworzyło belką albo galaretkami i dokończyło drugim z nich. Cztery otworzyły celowaniem w dolną część tylnego słoika (p12/3). Ten punkt jest z działa zasłonięty i pierwszym kontaktem jest czoło belki, więc to też strzał w belkę. Jedna trasa (galaretki, potem prawa strona żelaznej nogi p02/2) to otarcie o prawą krawędź słupka, opisane w tabeli wyżej.
- Losowe trasy po narzuconym złym otwarciu: 12 otwarć po 120 tras, razem 1440. Były to noga w środku (−0,35; 1,11; 0), nisko (0,98), wysoko (1,25), z lewej (−0,42) i z prawej (−0,28), żelazna noga (−0,35; 0,98; −0,6), przedni słoik w środku (−0,332; 2,01; −0,1) i u góry (2,1), tylny słoik u góry (−0,368; 2,15; −0,5), pudło (1,9; 4,4; 0), kolumna galaretki (0,55; 1,1; 0,6) i stół z przodu (0; 0,92; 0,6). Żadna trasa nie dała 3★. Najlepszy wynik to 2★. Żadne z tych otwarć nie zaliczyło obu słoików w pierwszym strzale.

## Trasy w trzech trybach

Celowania w zapisie binary32: belka (−0,35; 1,63; 0,22) to `-0.3499999940395355, 1.6299999952316284, 0.2199999988079071`, przednia galaretka (0,55; 1,73; 0,6) to `0.550000011920929, 1.7300000190734863, 0.6000000238418579`. Każdą trasę uruchomiono na ID 158 w trybach Lite, Full bez HUD i Full z HUD. Dla danej trasy wszystkie przebiegi dały te same pierwsze kontakty, zestawy zaliczeń i wynik. Full bez HUD i Full z HUD były identyczne co do klatki.

| Trasa | Pierwsze kontakty (Lite, klatka) | Zaliczenia | Wynik (Lite = Full = Full z HUD) |
| --- | --- | --- | --- |
| A: belka → galaretki | p08 (35), p09 (195; Full 196) | p11 i p12; p09 i p10 | 3★, 2 strzały |
| W: noga → belka → galaretki | p01 (35), p08 (139; Full 137), p09 (255; Full 269) | –; p11 i p12; p09 i p10 | 2★, 3 strzały |
| V: przedni słoik u góry → galaretki → belka | p11 (36), p09 (105), p08 (195) | p11; p09 i p10; p12 | 2★, 3 strzały |
| X: kolumna galaretki → belka → galaretka | p03 (32), p08 (172; Full 174), p09 (333; Full 336) | p10; p11 i p12; p09 | 2★, 3 strzały |

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły na 158 (i na 9997). Maksymalne przesunięcie wyniosło 0,3 mm w poziomie i 0,1 mm w pionie, a przechylenie 0,01°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (157 poziomów z `188ce5b`) dla 158: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 117 Echo Pass (0,310), 109 Switchback Depot (0,312), 152 Iron Before the Jars (0,313), 115 (0,329) i 73 (0,341). Dla 141–157 odległości wynoszą od 0,313 (152) do 0,549 (142).
- Kadr Mobile (`r158.png` w archiwum) pokazuje bramę od czoła: lodowy słupek, czoło skrzyni i czerwony słoik. Z prawej widać kolumnę ze skrzynki i kostki lodu z galaretką. Pomarańczowy słoik i druga galaretka stoją w linii z działem za pierwszymi. Licznik pokazuje 0/4.
- Receptura `level(158, "alpine", "Strike the Beam", count(4), 5, (2, 3), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_158.json` i dopisał 158 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił. `data/worlds.json`: Alpine Trials obejmuje 141–158.
- `tests/gameplay/solutions.json`: nowy wpis 158 to trasa A z dokładnymi wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 158 zwycięstw na 3★ w 754 strzałach, 0 porażek i jeden nieaktualny hash (158). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `0d523e999b423bd6` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Wpis 158 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 18 węzłów na stronie. Zapisy z ukończonym 150–156 zostawiają 158 zablokowany. Zapis z ukończonym 157 wybiera grywalny 158. `test_data.gd` sprawdza zakres [141, 158]. Test `test_alpine_trials_continues_after_level_156` sprawdza teraz, że 157 nie kończy strony. Nowy test `test_progression.test_alpine_trials_continues_after_level_157` sprawdza stary zapis ograniczony do 157: wznowienie na 158, zachowane wyniki, monety i ulepszenie oraz to, że 158 kończy stronę.

Wyniki pełnego zestawu (`tools/sandbox.sh agent158 import && tools/ci/run_tests.sh /tmp/ssbox/agent158`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 83/83, 912 asercji |
| Menu | 389 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Kula, która tylko ociera się o prawą krawędź lodowego słupka (celowanie tuż obok nogi, od strony środka stołu), przewraca bramę i zalicza słoiki: 3 pary i 3 pojedyncze słoiki na 12 takich celowań. Środek nogi (42 celowania, 600 losowych tras) nigdy nie zaliczył słoika. Gracz, który celuje w nogę, trafia w jej środek, ale ta krawędź to jedyna znana droga do pary słoików poza belką.
- Górna krawędź czoła skrzyni (kontakt około y 1,70–1,75) jest niestabilna: raz zrzuca oba słoiki, raz nic. Celowanie w środek czoła (y 1,51–1,63) dało parę 12/12 razy w siatce Lite, a sześć celowań y 1,51–1,69 w Full 6/6 razy.
- Z działa nie widać drugiego słoika ani żelaznej nogi. O dwóch słoikach mówią licznik 0/4 i opis poziomu. Czy gracz zrozumie, że brama się nie przewróci, pokaże dopiero test na urządzeniu.
- Strzał w kolumnę galaretki zwykle zalicza jedną galaretkę, ale czasem obie (1/12 w siatce, solwer real-scene trafił kostkę lodu i zaliczył obie). To nie jest ucieczka, bo para galaretek nie jest częścią decyzji.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_158.tar.gz](alpine_level_158/receipts_158.tar.gz) (SHA-256 `ea3afe42a0360105b39e75732f275275a80f0edbcc61f65026d18540f103c899`, 514 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `q*.py`, `q2base.py`, `h.py`, `common.py`, `distance.py`, `gs.py`, `gr.py`, `gb*.sh`, `lsum.py`, `rsum.py`, `runq*.sh`, `fullgrid.sh`, `forced.sh`, `rnd.sh`, `probe.sh`, `m.sh`, `solve.sh`, `stab.sh`, `dist.sh`, `bld.sh` oraz starsze skrypty odziedziczone po 157), skrypty `measure.gd`, `probe.gd`, `rnd.gd` i `trace.gd` (katalog `gd/`), fiksy 9901–9999 oraz surowe wyniki z `runs/` (siatki, losowe trasy, pomiary JSON, logi solwera, stabilności, powtórki i testów, kadry Mobile). Identyfikatory 9990–9999 przebudowywano kilka razy (q16 → q19). Fiksy w archiwum to wersja q19, a przebiegi z `9995` w nazwie dotyczą wersji q16 (opis w `NOTES.md`). Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_158`. Skrypty `.gd` umieść w prywatnej kopii repozytorium pod `tools/agent158/`, a fiksy w `tests/gameplay/levels/`.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent158/measure.gd -- 158 "-0.35,1.63,0.22;0.55,1.73,0.6" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent158/rnd.gd -- 158 120 10000 "-0.35,1.11,0.0"
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 158 158
```
