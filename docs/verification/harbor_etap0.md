# Harbor Load Line · Etap 0: cel `lower_height`

Kod nowego typu celu z [projektu rozdziału 10](../research/harbor_load_line.md#etap-0-kod-celu-wysokości-przed-poziomem-181). Nie dodaje żadnego poziomu kampanii. Pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt) przez `tools/sandbox.sh`, bez urządzenia.

## Co się zmieniło

- `scripts/gameplay/height_goal.gd` (nowy, 57 wierszy, poza `CODE_FILES`): zbiór `lowered`, `evaluate()` i `progress()`.
- `level_definition.gd`: `lower_height` w `GOAL_TYPES`, pole `goal_line_y`.
- `level_loader.gd`: `goal.line_y` jest wymagane dla `lower_height` i odrzucane przy innych celach. Musi spełniać `top_y + 0,05 < line_y < tower_top_y`. Liczący się przedmiot nie może zaczynać ze szczytem na wysokości liny ani niżej. Domyślne `required` to liczba liczących się przedmiotów.
- `gameplay.gd`: `goal_progress()` i `goal_reached()`, `_evaluate_height()` w `_verdict()` i na końcu `_tick_turn()`. HUD, ostrzeżenie o ostatnim strzale i karta porażki używają `goal_progress()`. Migawka zapisuje `lowered`. Poza Lite rysowana jest lina `LoadLine` (`TorusMesh`, promień `platform_radius + 0,04`, przekrój 1,5 cm, kolor `path_dark`) bez kolizji, jako dziecko `Gameplay`, a nie `Platform`.
- `level_hash.gd`: poziomy `lower_height` mają w hashu `gameplay.gd` i `height_goal.gd`.
- `solver.gd`: `"removed"` = `goal_progress()`, premia za opuszczenie w `_score`. `probe_first_shot.gd`, `gen/random_play.gd` i `slow_solutions_replay.gd` liczą przez `goal_progress()`.
- Narzędzia: `lower(n, y)` w `level_recipes.py`, kontrole liny i lina na podglądzie w `layout_tool.py`, opis celu w `merge_solutions.py`.
- UI: `GOAL_ICONS["lower_height"] = "crate"`, baner `GoalHint` do pierwszego strzału, klucze `GOAL_LOWER_HEIGHT` i `WORLD_HARBOR_LOAD_LINE`.
- Fiksy 9301–9304 (`tests/gameplay/levels/fixture_recipes.py`), testy w `test_flow.gd` i `tests/gameplay/test_lower_height_layout.py`.

## Hashe

- Hash fizyki: `a143328fb2b1068f` przed zmianą i po niej (`tools/gameplay/level_hashes.gd`). Żaden plik z `CODE_FILES` ani `data/projectile.json` się nie zmienił.
- Hashe 165 poziomów bez obrotnicy są bez zmian.
- Zmieniło się 15 hashy poziomów z obrotnicą, bo `level_hash.gd` dołącza do nich `gameplay.gd`: 110, 113, 120, 123, 134, 145, 149, 155, 168, 169, 170, 176, 177, 178 i 180. Przestemplowano je po pełnej powtórce przez podmianę samych 15 wartości `hash` w `tests/gameplay/solutions.json`. Diff ma 15 wierszy. Nie użyto `merge_solutions.py --stamp`, bo ten skrypt przestawia klucze wpisów 141–144.
- Po stemplowaniu `level_hashes.gd` zwraca 180 poziomów aktualnych, 0 nieaktualnych i 0 bez rozwiązania.

## Wyniki

- Pełna powtórka `slow_solutions_replay.gd -- all`: 180 z 180 poziomów wygranych na 3★ w 820 strzałach, 0 porażek.
- `test_flow.gd` sprawdza cel wysokości na fiksach 9301–9304.
  - **Loader.** Poprawny cel się ładuje, a domyślne `required` działa. Błąd dają: brak `line_y`, `line_y`, które nie jest liczbą, lina na stole (0,84), lina nad układem (1,3), liczący się przedmiot pod liną na starcie i `line_y` przy `remove_count`.
  - **Przypadek 1.** 9301 z `goal_required` 1. Strzał (−0,4; 1,22; 0,3) zrzuca skrzynię p04 z worka na stół. Skrzynia ma szczyt 1,201, zostaje na stole i nie trafia do licznika trackera. Wynik: VICTORY, 3★.
  - **Przypadek 2.** Ten sam strzał na 9302 (`remove_count`) daje READY i 0 zaliczeń.
  - **Przypadek 3.** Paczka pod liną, która przesuwa się z prędkością 0,5 m/s albo obraca z prędkością 0,6 rad/s, nie jest zaliczona. Ta sama paczka w spoczynku jest zaliczona.
  - **Przypadek 4.** Paczka podniesiona z powrotem nad linę (szczyt 2,06) zostaje zaliczona, a licznik nie maleje. Paczka opuszczona, a potem zrzucona ze stołu liczy się raz.
  - **Przypadek 5.** Po strzale w skrzynię migawka ma `lowered` = [p04]. Gałąź z migawki i pełna powtórka [skrzynia, kolumna] wygrywają 3/3.
  - **Przypadek 6.** Szklanka chroniona jest stracona, a cel jest osiągnięty (1/1). Wynik: DEFEAT.
  - **Przypadek 7.** Na 9303 (obrotnica 90°) po obrocie skrzynia jest nadal zaliczona (1/3), a jej szczyt to 1,200. Migawka zachowuje obrót i zaliczenie.
  - **Lina.** W Lite liny nie ma. W prawdziwej scenie lina leży na y 1,35, ma promień 1,120 i grubość 1,5 cm. Nie ma kolizji i nie jest pod `Platform`.
  - **Solwer.** Na 9304 solwer wygrywa w jednym strzale (22 symulacje). Strzał w dolną skrzynię (0; 1,0; −0,3) też wygrywa: obie paczki leżą na stole pod liną i żadnej nie usunięto.
- Kadr Mobile 540 × 960 fiksu 9301 w scenerii Harbor (`tools/sandbox.sh … shot`, nie wpisany do repozytorium) pokazuje:
  - pigułkę celu ze skrzynką i stanem 0/3;
  - baner „Bring the cargo below the rope” pod banerem szklanki;
  - linę jako cienki ciemnobrązowy pierścień nad krawędzią stołu.

  Lina jest widoczna, ale słabo czytelna na tle drewnianego pomostu i straganu.
- `tools/sandbox.sh lead import && tools/ci/run_tests.sh /tmp/ssbox/lead` daje 16 z 16 zestawów PASS:
  - `test_flow.gd`: 195 sprawdzeń, 0 porażek;
  - `test_stability.gd`: 180 poziomów;
  - `test_level_hashes.gd`: 0 porażek;
  - menu: 969 sprawdzeń.
- Testy Pythona: `python3 -m unittest discover -s tests/gameplay -p "test_*.py"` przechodzi 104 testy, a `-s tests/ci` przechodzi 5.

## Pomiary laboratoryjne dla poziomów

Fiksy 9391–9397 były tymczasowe i nie trafiły do repozytorium.

- `wood_crate_long` stojąca na sztorc (szczyt 1,84) nie przewraca się w miejscu. Sprawdzono strzały w (−0,45; 1,7 / 1,55 / 1,2) przy z 0,2–0,6 i przesunięcia x od −0,5 do −0,3. Skrzynia przesuwa się o około 0,4 m do tyłu, a po upadku rozbija się (crumble, `break_impulse` 6). Zalicza się więc jako usunięta, a nie jako opuszczona. Wariant 2 projektu („Połóż go”) z tą skrzynią w tej postaci nie działa.
- Lekkie kartony na sztorc (`cardboard_box_large` na sx i obrócony o 90°, `milk_carton`, `cereal_box`) każdy strzał zrzuca ze stołu.
- `wood_crate` na jednym worku (szczyt 1,44) trafiona nisko (y 1,22) spada na stół w całości (szczyt 1,20). Trafiona wyżej (1,35) rozbija się. Na dwóch workach rozbija się zawsze.
- Słupek z dwóch nieliczących się skrzyń z dwiema paczkami na górze (9304, lina 1,7) wygrywa każdym strzałem: w podstawę przez opuszczenie, w szczyt przez zrzucenie. Na samym słupku decyzja „podstawa zamiast szczytu” nie powstaje. Wariant 1 wymaga cięższego ładunku albo drugiej grupy.
