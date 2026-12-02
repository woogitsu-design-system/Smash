# Alpine Trials 151 · Crates Above and Below

Kandydat laboratoryjny 9270 stał się poziomem 151, jedenastym na stronie Alpine Trials. Układ jest bajt w bajt taki sam jak w 9270, poza polem `id`. Gracz ma zaliczyć dwie z trzech małych skrzyń. Dwie stoją na tylnej krawędzi, a trzecia leży na pękniętej kostce lodu pośrodku. Lód nie liczy się do celu. Poziom ma 5 zwykłych kul, a progi gwiazdek wynoszą 3★ ≤ 3 strzały i 2★ ≤ 4. Nie ma przyznanych kul, obrotu stołu ani chronionych przedmiotów.

Wszystkie pomiary wykonano w Godot 4.6 stable `89cea1439` na Linuksie (headless, `--fixed-fps 60`), na bazie `ff32b6e`. Żaden pomiar nie pochodzi z telefonu. [Szkic 9270 i plan próby](alpine_151_153_drafts.md)

## Porównanie otwarć z planu 9270

Plan `9270-opening-plan` ustalił trzy celowania w zapisie binary32 BE (punkty świata). Wykonano je bez wyszukiwania i bez poprawek.

| Słowo | Punkt (m) | Cel |
| --- | --- | --- |
| `bf4000003f83d70abdb851ec` | (−0,75; 1,03; −0,09) | niskie otwarcie, lewa skrzynia p01 |
| `000000003fb70a3d3eb851ec` | (0; 1,43; 0,36) | wysokie otwarcie, górna skrzynia p04 |
| `3f4000003f83d70abdb851ec` | (0,75; 1,03; −0,09) | wspólny drugi strzał, prawa skrzynia p03 |

Każdą próbę uruchomiono w świeżym świecie w trzech trybach: Lite (tryb solwera), Full bez HUD (jak w powtórkach solwera) i Full z HUD (`scripts/ui/hud.gd`). We wszystkich trzech trybach wyniki zgodziły się co do pierwszego kontaktu, punktu, klatki, zaliczeń i pozycji ocalałych brył (z dokładnością 0,1 mm).

### Pierwszy strzał (kontrola A)

| Otwarcie | Pierwszy kontakt kuli | Zaliczenie | Stan po strzale | Zapasowa skrzynia |
| --- | --- | --- | --- | --- |
| Niskie p01 | p01 w (−0,7256; 1,0131; −0,09), klatka 36 | tylko p01 (skrzynia spadła za stół i została zniszczona) | READY w klatce 83, 1/2, 4 kule | p04 nieuszkodzona i niezaliczona, przesunięcie ≤ 0,1 mm; p03 bez zmian |
| Wysokie p04 | p04 w (0; 1,3981; 0,36), klatka 34 | tylko p04 (spadła za stół, zniszczona) | READY w klatce 209, 1/2, 4 kule | p01 nieuszkodzona i niezaliczona, bez ruchu; p03 bez zmian; lodowa podpora p02 przesunięta o 1,2 mm w osi Z |

Obie kontrole spełniły warunki planu. Pierwszy kontakt nastąpił z zamierzoną skrzynią, a nowe zaliczenie dotyczyło tylko jej. Powtórny przebieg A w tym samym trybie (jako prefiks próby A+B) odtworzył te same kontakty, zaliczenia i pozy.

### Wspólny drugi strzał (A+B)

| Trasa | Kontakt drugiej kuli | Zaliczenia | Wynik | Pozostała skrzynia |
| --- | --- | --- | --- | --- |
| p01 → p03 | p03 w (0,7256; 1,0131; −0,09) | p01, p03 | Zwycięstwo, 3★, 2 strzały, 3 kule w zapasie | p04 na lodzie, nieuszkodzona |
| p04 → p03 | p03 w (0,7256; 1,0131; −0,09) | p03, p04 | Zwycięstwo, 3★, 2 strzały, 3 kule w zapasie | p01 na krawędzi, nieuszkodzona |

Niskie i wysokie otwarcie zaliczają więc różne skrzynie, a ten sam drugi strzał kończy obie trasy. Każda trasa zostawia na stole przeciwną skrzynię. W obu trybach Full gra kończyła się z `Engine.time_scale` = 0,35, czyli ze standardowym spowolnieniem po osiągnięciu celu. Gameplay przywraca tę wartość przy wyjściu ze sceny.

### Dodatkowe próby

- Trasa p01 → p04 (bez p03) dała 3★ w dwóch strzałach w Lite i Full. Dowolna para skrzyń wystarcza do zwycięstwa.
- Drugi strzał w p03 przesunięty o ±30 mm w osi X lub Y po każdym z dwóch otwarć dał 3★ we wszystkich 16 próbach (8 Lite i 8 Full bez HUD). Zaliczone zestawy były takie same jak w trasach bazowych.

### Ten sam pomiar dla ID 151

Po dodaniu poziomu do kampanii powtórzono cztery próby (A i A+B dla obu otwarć) w trzech trybach na ID 151. Wszystkie 12 przebiegów dało te same kontakty, klatki, zaliczenia, pozy i wyniki co na 9270.

Oba ścisłe okna stabilności przeszły na ID 151 (`LAB_STRICT_SETTLE=1`). Przy 210 tickach i przy 1200 tickach maksymalne przesunięcie wyniosło 0,03 mm. Nic nie zostało uszkodzone ani usunięte, a stan końcowy to READY.

## Różnorodność względem 141–150

Archiwalny `distance.py` z pakietu 9270 uruchomiono na drzewie `HEAD`. Dał wynik identyczny z zapisanym `distance.json` (poza polem `scope`). Żaden ze 150 poziomów nie ma tego samego ani lustrzanego układu. Najbliższe w kampanii są 135 Parcel Press (0,295) i 150 Bottle Terraces (0,332). Dla 141–150 odległości wynoszą od 0,332 do 0,586.

Decyzja pada już przy otwarciu. Gracz wybiera, którą skrzynię zostawić: górną na lodzie albo lewą na krawędzi. Na 147 wybór końcowego celu następował dopiero po wspólnym dwustrzałowym prefiksie, a na 149 trzeba było ponownie wycelować po obrocie.

## Integracja i powtórki

- Receptura `level(151, …)` w `tools/gameplay/level_recipes.py`. `layout_tool.py build` zapisał `data/levels/level_151.json` i dopisał 151 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił. Narzędzie zgłosiło `ok` dla 151.
- `data/worlds.json`: Alpine Trials obejmuje 141–151.
- `tests/gameplay/solutions.json`: zapisana trasa Lite to niskie otwarcie p01 → p03 z dokładnymi słowami planu (`sims` 0). Hash `e0375270c1416c98` pochodzi z powtórki Godota.
- Przed zapisem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 151 zwycięstw na 3★ w 738 strzałach, 0 porażek, jeden brakujący hash (151). Fizyka `a143328fb2b1068f` się nie zmieniła i żaden chroniony skrypt nie był edytowany. Hash wpisano bez `merge_solutions.py --stamp`, bo to narzędzie przestawia kolejność kluczy we wpisach 141–143. Wpis 151 jest jedyną zmianą w pliku.
- Testy: `test_menus.gd` sprawdza 11 węzłów na stronie oraz zapis z ukończonym 150, który wybiera grywalny 151. `test_data.gd` sprawdza zakres [141, 151]. Nowy test `test_progression.test_alpine_trials_continues_after_level_150` sprawdza stary zapis ograniczony do 150 (wznowienie na 151, zachowane wyniki, monety i ulepszenie) oraz to, że 151 kończy stronę.

Wyniki pełnego zestawu (`tools/sandbox.sh agent151 import && tools/ci/run_tests.sh /tmp/ssbox/agent151`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 76/76, 772 asercje |
| Menu | 214 sprawdzeń, 0 błędów |
| Hashe poziomów | 151 poziomów aktualnych |
| Stabilność | 151 poziomów, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Symulacja a urządzenie

Wszystkie powyższe wyniki pochodzą z symulacji Godot na Linuksie, w trybach Lite i Full (z HUD i bez). Nie było testu na Androidzie ani iOS, nie wykonano też kadrów renderera Mobile ani Compatibility dla 151. Dotyk, czytelność na ekranie i wydajność na urządzeniu nie zostały zmierzone.

## Odtworzenie

Archiwum [receipts.tar.gz](alpine_level_151/receipts.tar.gz) (SHA-256 `fdca6b1f2467a29be9e824897eb7ef2a269ad8be0140a4e29ae7670ad7b70e33`) zawiera skrypt pomiarowy `measure.gd`, skrypty uruchomieniowe, wszystkie 43 surowe wyniki JSON z podsumowaniem, wyniki stabilności, powtórki i testów oraz ponowny odczyt odległości. Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS`.

Skrypt `measure.gd` umieść w prywatnej kopii repozytorium pod `tools/agent151/`. Dla 9270 skopiuj też `level_9270.json` do `tests/gameplay/levels/`. Potem uruchom:

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent151/measure.gd -- 151 "-0.75,1.03,-0.09;0.75,1.03,-0.09" fullhud low_AB
```

Trzeci argument przyjmuje wartości `lite`, `full` (bez HUD) lub `fullhud`.
