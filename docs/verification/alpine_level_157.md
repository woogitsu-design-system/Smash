# Alpine Trials 157 · Bank Before the Cans (lab 9875)

Kandydat laboratoryjny 9875 został poziomem 157 „Bank Before the Cans”, siedemnastym na stronie Alpine Trials. Lista produktów w `level_157.json` jest identyczna z `level_9875.json`. Różnią się pola `id`, `title` i `design` oraz zapis celu: w laboratorium było to `remove_percent` 100, a na poziomie jest `count(3)`. Oba zapisy wymagają trzech z trzech przedmiotów, więc zaliczenia i gwiazdki się nie zmieniają.

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `4ae2fbb`/`7718261`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu. [Poziom 156](alpine_level_156.md) · [Poziom 154 (wcześniejsza próba kuli bounce)](alpine_level_154.md)

## Układ i decyzja

Pośrodku z tyłu stoi niezaliczany żelazny odważnik p01 (0; −0,5) obrócony o −27°. Jego przednia ściana patrzy w lewo do przodu i działa jak banda. Liczący się słoik `jam_blue` p02 stoi z lewej (−0,62; 0,1) za niezaliczanym żelaznym ekranem p03 (−0,6; 0,55) wysokim na jeden odważnik. Z działa widać tylko pokrywkę słoika nad ekranem. Z prawej stoją dwie liczące się puszki, `tin_can_red` p12 (0,48; 0,15) i `tin_can_teal` p13 (0,54; −0,3). Każda stoi na kolumnie z dwóch żelaznych odważników, a obie są w jednej linii z działem. Dwie niezaliczane kolumny z czterech lodowych słupków stoją z prawej (0,92; −0,1) i z tyłu za bandą (0; −0,92). Cel to wszystkie trzy liczące się przedmioty. Poziom ma 5 kul. Pierwsza i trzecia to przyznane kule bounce (`ball_sequence` {1: bounce, 3: bounce}). Progi to 3★ ≤ 2 i 2★ ≤ 3.

Decyzja dotyczy pierwszej kuli bounce. Na słoik jest tylko jedna droga: kula bounce odbita od żelaznej bandy. Zwykła kula od bandy odjeżdża w lewo do tyłu i mija słoik. Zwykła kula w ekran albo w pokrywkę nic nie zalicza. Kusząca para puszek w jednej linii spada od jednej zwykłej kuli. Kula bounce w bandę i zwykła kula w czerwoną puszkę dają 3★ w dwóch strzałach. Jeśli gracz wyda pierwszą kulę bounce na puszki, drugi strzał jest zwykły i słoika nie dosięgnie. Słoik czeka wtedy na trzecią kulę (bounce), więc najlepszy wynik to 2★ w trzech strzałach.

Na poziomach 151–156 decyzje dotyczyły wyboru pary skrzyń, ciężkiej kuli na odważnik lub w alejkę, kuli burst na bramę, zewnętrznego słupka i obrotnicy. Tu nowy jest tor po odbiciu: kula bounce trafia słoik, którego z działa nie widać.

## Jak powstał układ

Zgodnie z [notatką z 154](alpine_level_154.md) wcześniejsza próba kuli bounce za skrzynią jako ekranem zaliczyła 0/19 celowań. Tym razem banda jest pojedynczym, obróconym żelaznym odważnikiem, a słoik stoi na torze odbicia.

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| 9801 | Banda z dwóch odważników (−27°) | Kula bounce zrzuca górny odważnik bandy (żelazo na żelazie) | Odrzucone |
| 9802 / 9852 | Banda z jednego odważnika, słoik (−0,62; 0), ekran (−0,6; 0,42), słoiki-para na stole | Kula bounce w ścianę bandy: 10/15 zalicza słoik. Zwykła: 0/15 | Prymityw działa, układ za rzadki (0,15 do 149) |
| 9810–9836 | Piedestały pary, wieże dekoracyjne w różnych miejscach | Odległość 0,20–0,33. Część z ostrzeżeniami układu (nachodzenie na obróconą bandę, wyjście poza stół) | Za blisko lub nieczyste |
| 9840 | Wieża ze skrzyń z lewej z tyłu | Zwykła kula od bandy odbiła się od tej wieży w słoik: 3/15 | Odrzucone; lewy tył musi zostać pusty |
| 9860–9865 | Warianty bandy (−27°/−30°/−32°) i słoika | Kula bounce: 12–15/24 (cała ściana bandy y 1,0–1,16 zalicza, y 0,92 trafia najpierw stół). Zwykła: 0/24 w każdym wariancie | Rdzeń 9861: słoik (−0,62; 0,1), ekran z = 0,5–0,55 |
| 9861, 9867, 9869 | Para słoików w linii (na lodzie, na stole, na odważnikach) | Słoiki nie dają pary: 9867 8 × 1, 9869 13 × 1 i 1 × 2. Na kostkach lodu para tylko przez piedestał (7/15) | Odrzucone |
| 9866 | Puszki `tin_can` 0,2 kg na żelaznych kolumnach w linii | Zwykła kula w puszkę: 10/10 trafień daje dwa zaliczenia | Para działa |
| 9870–9874 | Kolumny z 3–4 lodowych słupków z prawej i za bandą | Odległość 0,33–0,37, oba ścisłe okna PASS. 9870: 1920 losowych tras po 16 straconych otwarciach dało 0 × 3★ | Kadr Mobile: słoik całkowicie zasłonięty przez ekran wysoki na dwa odważniki |
| 9872 | Ekran 1, kolumny puszek 1 i 2 | Pokrywka widoczna, ale para nie działa (1 × 2 na 15) | Odrzucone |
| 9875 | Ekran 1, obie kolumny puszek po 2 | Pokrywka widoczna, para działa, odległość 0,377 | 9875 → poziom 157 |

## Siatki pojedynczych strzałów (Lite, 9875)

Każde celowanie kończy celowe pudło (1,9; 4,4; 0). Zaliczenia z późnych upadków też są więc widoczne. „B” to kula bounce (9875), „N” to zwykła kula (kopia 9895 bez `ball_sequence`).

| Próba | Siatka | B | N |
| --- | --- | --- | --- |
| Ściana bandy | x −0,25…0,03 (5), y 1,0/1,08/1,16, z = −0,35 (15) | 15 × słoik | 15 × 0 |
| Puszki | x 0,40…0,56 (5), y 1,6/1,68/1,76, z = 0,15 (15) | 7 × 2, 1 × 1, 1 × późne 1, 6 × 0; nigdy słoik | 10 × 2, 5 × 0 |
| Ekran i pokrywka słoika | x −0,85…−0,35 (6), y 1,0–1,45 (4), z = 0,5 (24) | 1 × słoik (prawa krawędź ekranu jako banda, (−0,45; 1,0; 0,5)), 23 × 0 | 24 × 0 |
| Tylna kolumna lodu | x −0,1…0,1 (3), y 1,2–2,8 (5), z = −0,9 (15) | 1 × p12, 14 × 0 | 15 × 0 |
| Prawa kolumna lodu | x 0,85…0,99 (3), y 1,2–2,8 (5), z = −0,1 (15) | 15 × 0 | 15 × 0 |

Zwykła kula nie zaliczyła słoika w żadnym z 84 celowań na 9875. Na rdzeniu bez dekoracji (9860–9865) było 0 ze 144. Pełna scena (Full): sześć celowań kulą bounce w narożniki i środek ściany bandy, a potem zwykła kula w puszki (0,48; 1,76; 0,15), dało za każdym razem 3★ w dwóch strzałach (słoik, potem obie puszki).

## Ucieczki: solwer i losowe trasy

- Standardowy solwer (`slow_solvability.gd`) na 157: Lite i real-scene (`SOLVE_REAL=1`) nie znalazły 3★ (najlepiej 2/3 w dwóch strzałach), bo zaczynają od pary puszek. `SOLVE_BEAM=6` wygrał 3★ w dwóch strzałach: (0,00; 1,11; −0,92) → (0,48; 1,68; 0,15). Punkt celowania leży za bandą, ale pierwszy kontakt to banda p01 (`b6check.jsonl`), więc to ta sama trasa przez odbicie. Na 9870 Lite, real-scene i beam 6 nie znalazły 3★. Dowodem 3★ jest zapisana trasa A, tak jak na 153.
- Losowe trasy (`rnd.gd`: losowa bryła na stole, 5 punktów celowania, bieżąca poza) bez narzuconego otwarcia: 240 tras. Jedna dała 3★ (ziarno 1002). Otworzyła kulą bounce w słoik p02, który zaliczyła, a potem zbiła puszki. Na 9870 było 0 z 240.
- Losowe trasy po narzuconym otwarciu bez słoika: 16 otwarć po 120 tras, razem 1920. Były to puszki (0,48; 1,68/1,4; 0,15), (0,62; 1,75; −0,3), tylna kolumna (0; 2,0/1,3; −0,9), prawa kolumna (0,92; 2,0/1,3; −0,1), ekran (−0,6; 1,0; 0,5), pokrywka (−0,62; 1,25; 0,1), stół przed bandą (0; 0,92; −0,35), prawa krawędź bandy (0,1; 1,08; −0,35), nad bandą (0; 1,3; −0,5), kolumna puszki (0,54; 1,2; −0,3), lewy tył (−0,9; 1,0; −0,6), przód (0,3; 1,0; 0,6) i pudło (1,9; 4,4; 0). Żadne z nich nie zaliczyło słoika i żadna trasa nie dała 3★. Najlepszy wynik to 2★.

## Trasy w trzech trybach

Celowania w zapisie binary32: banda (−0,11; 1,08; −0,35) to `-0.10999999940395355, 1.0800000429153442, -0.3499999940395355`, czerwona puszka (0,48; 1,76; 0,15) to `0.47999998927116394, 1.7599999904632568, 0.15000000596046448`. Każdą trasę uruchomiono na ID 157 w trybach Lite, Full bez HUD i Full z HUD. Dla danej trasy wszystkie przebiegi dały te same pierwsze kontakty, zaliczenia i wynik. Full bez HUD i Full z HUD były identyczne co do klatki. Na trasie A drugi strzał w Lite pada 4 klatki wcześniej niż w Full.

| Trasa | Pierwsze kontakty (Lite, klatka) | Zaliczenia | Wynik (Lite = Full = Full z HUD) |
| --- | --- | --- | --- |
| A: bounce w bandę → puszki | p01 (37), p12 (188; Full 192) | p02; p12 i p13 | 3★, 2 strzały |
| W: bounce w puszki → pudło → bounce w bandę | p12 (35), –, p01 (272) | p12 i p13; –; p02 | 2★, 3 strzały |
| V: bounce w tylną kolumnę → puszki → bounce w bandę | p11 (39), p12 (190), p01 (278) | –; p12 i p13; p02 | 2★, 3 strzały |
| X: bounce w pokrywkę → puszki → pudło | p03 (33), p12 (79), – | –; p12 i p13; – | gra trwa po 3 strzałach (2 z 3) |

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 210 i 1200 ticków) przeszły na 157 (i na 9875). Maksymalne przesunięcie wyniosło 0,9 mm w poziomie i 0,2 mm w pionie, a przechylenie 0,03°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (156 poziomów z `7718261`) dla 157: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 156 Down the Alley (0,377), 110 (0,382), 73 (0,392) i 152 (0,393). Dla 141–156 odległości wynoszą od 0,377 (156) do 0,563 (142).
- Kadr Mobile (`r157.png` w archiwum) pokazuje pokrywkę słoika nad ekranem, obróconą bandę, czerwoną puszkę na kolumnie i obie kolumny lodu. Turkusowa puszka stoi za czerwoną, w linii z działem. Wersja 9870 z ekranem wysokim na dwa odważniki zasłaniała słoik całkowicie (`r9870.png`), dlatego poziomem został 9875.
- Receptura `level(157, "alpine", "Bank Before the Cans", count(3), 5, (2, 3), …, balls={1: "bounce", 3: "bounce"})` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_157.json` i dopisał 157 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił. `data/worlds.json`: Alpine Trials obejmuje 141–157.
- `tests/gameplay/solutions.json`: nowy wpis 157 to trasa A z dokładnymi wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 157 zwycięstw na 3★ w 752 strzałach, 0 porażek i jeden nieaktualny hash (157). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `05059cbe777b6cf0` wpisano ręcznie. Wpis 157 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 17 węzłów na stronie. Zapisy z ukończonym 150–155 zostawiają 157 zablokowany. Zapis z ukończonym 156 wybiera grywalny 157. `test_data.gd` sprawdza zakres [141, 157]. Test `test_alpine_trials_continues_after_level_155` sprawdza teraz, że 156 nie kończy strony. Nowy test `test_progression.test_alpine_trials_continues_after_level_156` sprawdza stary zapis ograniczony do 156: wznowienie na 157, zachowane wyniki, monety i ulepszenie oraz to, że 157 kończy stronę.

Wyniki pełnego zestawu (`tools/sandbox.sh agent157 import && tools/ci/run_tests.sh /tmp/ssbox/agent157`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 82/82, 892 asercje |
| Menu | 358 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Gracz musi zauważyć pokrywkę za ekranem i skojarzyć obróconą płytę z odbiciem. Licznik 0/3 i opis poziomu pomagają. Czy to wystarczy bez opisu, pokaże dopiero test na urządzeniu.
- Losowa gra prawie zawsze przegrywa (227/240 porażek bez narzuconego otwarcia), bo bez odbicia słoik jest nieosiągalny. Gracz, który dwa razy nie trafi bandą kulą bounce, przegrywa poziom.
- Kula bounce w prawą krawędź ekranu też może odbić się w słoik (1/24 celowań). To nadal użycie kuli bounce na słoik, więc nie jest to ucieczka.
- Kula bounce w puszki zahacza celowaniem y ≤ 1,68 o górny odważnik kolumny i nic nie zalicza. Zwykła kula w tym samym miejscu zalicza obie puszki.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_157.tar.gz](alpine_level_157/receipts_157.tar.gz) (SHA-256 `f906d9421f3d93129c162df15be0df18842ab646c6cfab4582617702949e0894`, 401 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `p*.py`, `srch*.py`, `h.py`, `common.py`, `distance.py`, `gs.py`, `gr.py`, `bn.sh`, `bat.sh`, `chain.sh`, `chainB.sh`, `rnd2.sh`, `rs.py`, `m.sh`, `fullgrid*.sh`, `solve.sh`, `stab.sh`, `tr.sh`, `trs.py`), skrypty `measure.gd`, `probe.gd`, `rnd.gd` i `trace.gd` (katalog `gd/`), fiksy 9801–9895 oraz surowe wyniki z `runs/` (siatki, losowe trasy, pomiary JSON, logi solwera, stabilności, powtórki i testów, kadry Mobile). Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_157`. Skrypty `.gd` umieść w prywatnej kopii repozytorium pod `tools/agent157/`, a fiksy w `tests/gameplay/levels/`.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent157/measure.gd -- 157 "-0.11,1.08,-0.35;0.48,1.76,0.15" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent157/rnd.gd -- 157 60 100 "0.48,1.76,0.15"
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 157 157
```
