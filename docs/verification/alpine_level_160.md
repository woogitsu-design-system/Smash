# Alpine Trials 160 · Save the Heavy Ball (lab 9935)

Kandydat laboratoryjny 9935 (seria q27 z dodaną drugą ciężką kulą) został poziomem 160 „Save the Heavy Ball”, dwudziestym i ostatnim na stronie Alpine Trials. Lista produktów i `ball_sequence` w `level_160.json` są identyczne z `level_9935.json`. Różnią się tylko pola `id`, `title` i `design`. Cel `count(3)` i progi gwiazdek są takie same jak w laboratorium. Strona Alpine Trials obejmuje teraz poziomy 141–160 i jest pełna.

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `89193db`/`8505911`. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu. [Poziom 159 (deska i szklanka)](alpine_level_159.md) · [Poziom 156 (ciężka kula na odważnik)](alpine_level_156.md) · [Poziom 152](alpine_level_152.md)

## Układ i decyzja

Finał łączy dwa pomysły z 151–159: bramę z deską i chronioną szklanką z poziomu 159 oraz luźny żelazny odważnik, który zdejmuje tylko ciężka kula (152 i 156).

Z przodu po lewej stoi brama w poprzek strzału. Nogami są dwie kolumny z żelaznego odważnika i worka z piaskiem, p01/p05 (−0,84; 0,26) i p02/p06 (−0,2; 0,26). Na nich leży deska `fair_plank` p08 (−0,52; 0,26). Na końcach deski stoją dwa liczące się słoiki `gumball_jar`: p09 (−0,94; 0,26) i p10 (0,06; 0,26). Tuż za deską, na małej skrzynce p03, stoi chroniona szklanka coli p07 (−0,52; −0,16). Z prawej z tyłu stoi na stole liczący się żelazny odważnik p04 (0,6; −0,3). Cel to wszystkie trzy liczące się przedmioty i szklanka na stole. Poziom ma 5 kul, a kule 1 i 4 są ciężkie. Progi to 3★ ≤ 3 i 2★ ≤ 4.

Decyzja dotyczy pierwszej, ciężkiej kuli:

- **Ciężka kula w odważnik.** Zsuwa odważnik ze stołu (16/20 celowań w Lite; 4 pudła to najniższe celowania, y 0,90, które najpierw trafiają w stół). Potem dwa słoiki osobno zwykłymi kulami dają 3★ w trzech strzałach.
- **Ciężka kula gdzie indziej.** Zwykła kula nie zsunie odważnika ani jednym strzałem (0 na 71 celowań: środek, szeroko, góra, po słoikach), ani dwoma (0/6). Odważnik czeka na drugą ciężką kulę w strzale 4, więc najlepszy wynik to 2★.
- **Deska.** Jak na 159: deska wjeżdża w szklankę i poziom kończy się porażką (10/10 celowań zwykłą kulą, 120/120 i 80/80 losowych tras po ciężkiej kuli w deskę). To jedyna pułapka z natychmiastową porażką.

Trasa na 3★ jest jedna: ciężka kula w odważnik, potem słoiki po jednym, w dowolnej kolejności.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| q1–q16 (fiksy 9801–9899 i 9701–9799) | Dwie bramy: belka ze 158 (A, z tyłu z prawej) i deska ze 159 (B, z przodu z lewej) | Belka działa tylko z lodem na przedniej nodze. Prawy słoik B stoi 0,5–0,6 m od bramy A i strzały się sprzęgają: przesunięcie skrzyni po trafieniu w krawędź, odbicia ze słoika B w A | Ucieczki |
| q17 9752 | Asymetryczne słoiki B, A (0,55; 0,04) | Siatki czyste, ale wymuszone otwarcie w górną krawędź skrzyni A: 12/120 tras na 3★ | Odrzucone |
| q19 9773 | Jak 9752, przednia noga A to lodowy słupek | Krawędź skrzyni 0/120, ale noga A wypycha puszkę: potrójne zaliczenia 3/8 i 2/8; wymuszone `backA` 9/120 i `table` 5/120 na 3★ | Odrzucone |
| q20–q24 (9781–9904) | Przesunięcia A i B, wąska brama B na długiej skrzyni, słoiki A dalej w tył | Sprzężenie A–B zostaje (1–4 wycieki na siatkę) albo brama B daje dublety bez utraty szklanki (5–10/21) | Rodzina dwóch bram porzucona |
| q25 9911–9916 | Brama B + liczący się odważnik z tyłu z prawej, ciężka kula 1 | 9913 (odważnik r ≈ 0,8): celowania w górę odważnika zwykłą kulą 2/9 zaliczeń; solwer 3★ przez ciężką kulę w deskę i zwykłą w odważnik | Odrzucone |
| q26 9921–9926 | Odważnik bliżej środka (r ≈ 0,68), postument ze skrzynki | 9921: dwa zwykłe trafienia zsuwają odważnik (6/6); po zmarnowanej ciężkiej kuli zwykła kula w słoik i strzał w odważnik dały 3★ w 1/20 | Ucieczka |
| q27 9931–9934 | Odważnik dalej w prawo | 9931: wszystkie siatki czyste, ale po każdym zmarnowanym otwarciu odważnika nie da się zdjąć: 10 otwarć × 120 tras = 1200 porażek | Odrzucone (zbyt wiele pułapek bez wyjścia) |
| 9935 | 9931 + ciężka kula 4 | Pomiary niżej | 9935 → poziom 160 |

## Siatki pojedynczych strzałów (Lite, 9931 = 9935 dla strzałów 1–3)

Układ 9935 różni się od 9931 tylko kulą 4, więc siatki 9931 (najwyżej trzy strzały) obowiązują też dla 160. Każde celowanie kończy celowe pudło (1,9; 4,4; 0), a w siatkach zwykłej kuli pierwszą (ciężką) kulę marnuje pudło.

| Próba | Siatka | Wynik |
| --- | --- | --- |
| Ciężka kula w odważnik | 5 × 4 wokół (0,6; 0,98; −0,12) | 16 × odważnik, 4 × nic (najniższe celowania trafiają w stół) |
| Zwykła kula w odważnik | środek (20), szeroko (16), góra (9) | 0 × odważnik |
| Dwie zwykłe kule w odważnik | 3 × 2 | 0/6 |
| Ciężka w słoik, zwykła w słoik, zwykła w odważnik | 20 + 6 | 0/26 odważnik |
| Zwykła kula w deskę | x −0,88…−0,16 (5), 2 wysokości | 10 × szklanka stracona (5 × oba słoiki, 4 × jeden, 1 × żaden) |
| Ciężka kula w deskę | 10 | 6 × szklanka stracona, 4 × lewy słoik bez szkody |
| Ciężka kula w słoiki | lewy 9, prawy 9 | 18 × tylko ten słoik, szklanka stoi |
| Zwykła kula w słoiki | lewy 15, prawy 15 | 30 × tylko ten słoik |
| Wewnętrzne połowy słoików | 2 × 6 | 12 × jeden słoik |
| Ciężka kula w nogi | 18 | 12 × nic, 6 × szklanka stracona |
| Zwykła kula w nogi | 18 | 18 × nic |

## Ucieczki: solwer i losowe trasy

- Standardowy solwer (`slow_solvability.gd`) na 160: wiązka 6 wygrała 3★ w trzech strzałach: (0,60; 1,09; −0,30) w odważnik, potem słoiki. Lite i real-scene nie znalazły zwycięstwa w trzech strzałach (najlepiej 2/3), bo zachłannie otwierają na słoiku. To ograniczenie solwera, nie poziomu: trasa A wygrywa we wszystkich trybach.
- Losowe trasy po liczących się przedmiotach (bez wymuszonego otwarcia), 9935: 200 tras, 33 × 3★, 55 × 2★, 11 × 1★, 101 porażek. Wszystkie 33 trasy na 3★ otworzyły ciężką kulą w odważnik (p04).
- Losowe trasy po wszystkich bryłach, 9931: 400 tras, 2 × 3★, obie z otwarciem w odważnik.
- Wymuszone zmarnowane otwarcie ciężką kulą, potem losowe trasy po liczących się przedmiotach, 9935: lewy słoik, prawy słoik, lewa noga, prawa noga, pudło, nisko w odważnik (stół), stół przed działem, po 80 tras (560). Żadna nie dała 3★, każde otwarcie miało zwycięstwa na 2★ (10–40 na 80). Otwarcie w deskę: 80/80 porażek.
- Na 9931 (bez kuli 4) te same otwarcia oraz postument i szklanka dały 1200/1200 porażek. Druga ciężka kula zmienia więc złe otwarcie z porażki w utratę gwiazdki.

## Trasy w trzech trybach

Celowania w zapisie binary32: odważnik (0,6; 1,09; −0,3) to `0.6000000238418579, 1.090000033378601, -0.30000001192092896`, prawy słoik (0,06; 1,85; 0,26) to `0.05999999865889549, 1.850000023841858, 0.25999999046325684`, lewy słoik (−0,94; 1,85; 0,26) to `-0.9399999976158142, 1.850000023841858, 0.25999999046325684`. Każdą trasę uruchomiono na 9935 w trybach Lite, Full bez HUD i Full z HUD. Dla danej trasy wszystkie przebiegi dały te same pierwsze kontakty, klatki, zaliczenia i wynik. Trasa A to wpis 160 w `solutions.json` i przeszła powtórkę na poziomie 160.

| Trasa | Pierwsze kontakty (klatka) | Zaliczenia (klatka) | Wynik (Lite = Full = Full z HUD) |
| --- | --- | --- | --- |
| A: ciężka w odważnik → prawy słoik → lewy słoik | p04 (36), p10 (106), p09 (195) | p04 (86), p10 (106), p09 (195) | 3★, 3 strzały |
| W: ciężka w lewy słoik → prawy słoik → pudło → ciężka w odważnik | p09 (35), p10 (78), –, p04 (303) | p09 (35), p10 (78), p04 (353) | 2★, 4 strzały |
| T: ciężka w deskę (−0,52; 1,48; 0,46) | p08 (34) | szklanka stracona | porażka po 1 strzale |

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 160 (i na 9931). Maksymalne przesunięcie wyniosło 0,04 mm, przechylenie 0,00°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (159 poziomów z HEAD) dla 160: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 113 (0,325), 107 (0,328), 119 (0,328), 159 One Jar at a Time (0,337) i 76 (0,339). Dla 141–159 odległości wynoszą od 0,337 (159) do 0,542.
- Kadr Mobile (`r160.png` w archiwum) pokazuje bramę z lewej: dwa odważniki z workami, deskę w paski i dwa słoiki z kulkami gumy. Za deską widać szyjkę szklanki ze znacznikiem ochrony. Pasek pokazuje „Keep it on the table!” i licznik 0/3. Z prawej z tyłu stoi sam odważnik.
- Receptura `level(160, "alpine", "Save the Heavy Ball", count(3), 5, (3, 4), …, balls={1: "heavy", 4: "heavy"})` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_160.json` i dopisał 160 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił. `data/worlds.json`: Alpine Trials obejmuje 141–160.
- Strona mapy: `scripts/ui/map_page.gd` buduje węzły z zakresu świata i układa je wężykiem. Nie ma twardego limitu, a komentarz w kodzie mówi o 20 medalionach na stronę, więc 20 węzłów to zakładany maksymalny rozmiar. Testy menu przechodzą z 20 węzłami.
- `tests/gameplay/solutions.json`: nowy wpis 160 to trasa A z dokładnymi wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 160 zwycięstw na 3★ w 760 strzałach, 0 porażek i jeden nieaktualny hash (160). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `7dbd7b5055306291` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Wpis 160 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 20 węzłów na stronie. Zapisy z ukończonym 150–158 zostawiają 160 zablokowany. Zapis z ukończonym 159 wybiera grywalny 160. `test_data.gd` sprawdza zakres [141, 160]. Test `test_alpine_trials_continues_after_level_158` sprawdza teraz, że 159 nie kończy strony. Nowy test `test_progression.test_alpine_trials_continues_after_level_159` sprawdza stary zapis ograniczony do 159: wznowienie na 160, zachowane wyniki, monety i ulepszenie oraz to, że 160 kończy stronę. Ogólny `test_last_level_has_no_next` sprawdza, że po 160 nie ma następnego poziomu.

Wyniki pełnego zestawu (`tools/sandbox.sh agent160 import && tools/ci/run_tests.sh /tmp/ssbox/agent160`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 85/85, 952 asercje |
| Menu | 457 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Liczący się odważnik wygląda tak samo jak odważniki w nogach bramy. Gracz rozpoznaje go po liczniku 0/3, po tym, że stoi sam, i po opisie poziomu. Czy to wystarczy, pokaże dopiero test na urządzeniu.
- Ciężka kula w odważnik nie zawsze trafia: najniższe celowania (y ≈ 0,90) uderzają najpierw w stół (4/20). Celowanie w środek lub wyżej działa.
- Solwer Lite i real-scene nie znajduje 3★, bo otwiera na słoiku. Wiązka 6 znajduje trasę.
- Ciężka kula w deskę nie zawsze kończy się porażką: w 4 z 10 celowań zdjęła tylko lewy słoik. To nadal złe otwarcie (najwyżej 2★).
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_160.tar.gz](alpine_level_160/receipts_160.tar.gz) (SHA-256 `be7032ad7e29a6d37b80ef0d7fbeb041d31d4fafb898355bdfdd373366019cf9`, 1398 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `q1.py`–`q27.py`, `f160.py`, `g160.py`, `g25.py`, `g25lib.py`, `modes160.sh`, `fc.sh`, `rnd.sh`, `probe.sh`, `m.sh`, `solve.sh`, `stab.sh`, `dist.sh`, `bld.sh`, `distance.py` i starsze skrypty odziedziczone po 159), skrypty `measure.gd`, `probe.gd`, `rnd.gd` i `trace.gd` (katalog `gd/`), fiksy laboratoryjne z serii q1–q27 i 9935 oraz surowe wyniki z `runs/` (siatki, losowe trasy, pomiary JSON, logi solwera, stabilności i powtórki, kadr Mobile). Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS` w katalogu `receipts_160`. Skrypty `.gd` umieść w prywatnej kopii repozytorium pod `tools/agent160/`, a fiksy w `tests/gameplay/levels/`.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent160/measure.gd -- 160 "0.6,1.09,-0.3;0.06,1.85,0.26;-0.94,1.85,0.26" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent160/rnd.gd -- 160 80 70000 "-0.94,1.85,0.26" 1
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 160 160
```
