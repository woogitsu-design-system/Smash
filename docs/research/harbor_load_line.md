# Harbor Load Line (181–200) — projekt świata

Data: 06.12.2026. Dokument projektowy dziesiątej strony mapy. Nie dodaje jeszcze poziomów ani kodu. Wcześniejszy rozdział jest opisany w [boardwalk_alleys.md](boardwalk_alleys.md), a jego pomiary w `docs/verification/boardwalk_level_161.md`–`boardwalk_level_180.md`. Wszystkie liczby z tamtych pomiarów pochodzą z Godota 4.6 na Linuksie (headless, `--fixed-fps 60`, Jolt), bez urządzenia. Na potrzeby tego dokumentu nie wykonano nowych pomiarów. Wszystkie szkice poniżej są hipotezami do sprawdzenia w laboratorium.

## Decyzja

| Pytanie | Wybór | Uzasadnienie |
| --- | --- | --- |
| Zakres | Poziomy 181–200, rozdział 10 | Szablon rozdziału z [levels_1000.md §3.2](levels_1000.md#32-chapter-template-20-levels) ma 20 poziomów. Rozdział 10 zamyka etap M2 (100 → 200) z [§5](levels_1000.md#m2--100--200-chapters-610). |
| Sceneria | Istniejąca sceneria Harbor (`Harbor.tscn`, muzyka `harbor`, skórka stołu i paleta z `harbor`). Id strony `harbor_load_line`, nazwa „Harbor Load Line” / „Linia ładunkowa”, `fallback_world: harbor`. Odblokowanie po ukończeniu `boardwalk_alleys`. | Plan dla 101–200 wymienia jako wariant „Harbor fog morning”. Według reguły z [§3.3](levels_1000.md#33-world-structure-for-1000-levels) wygląd nie może się powtórzyć w dwóch kolejnych rozdziałach ani pojawić się w więcej niż trzech. Boardwalk był w rozdziale 9 (161–180), więc teraz odpada. Alpine ma już trzy rozdziały (41–60, 101–120, 141–160) i osiągnęło limit. Harbor miał tylko rozdział 2 (21–40). Rooftop Fair (81–100) ma własną scenę, a `harbor` jest dla niej tylko zapasowym światem. Harbor jest więc jedyną dozwoloną scenerią z trzech wskazanych. Wariant mglisty wymagałby pracy w `tools/environment` (niebo, mgła, światło). Dopóki właściciel nie rozstrzygnie pytania o nowe zasoby wyglądu, strona używa scenerii bez zmian, tak jak Alpine Return, Druga zmiana i Boardwalk Alleys. |
| Mechanika przewodnia | **Cel wysokości** (C4 z [katalogu](levels_1000.md#23-small-gameplay-code-no-new-physics-objects-group-c)), nowy typ celu `lower_height`. Wokół stołu wisi lina na wysokości `line_y`. Liczący się przedmiot jest zaliczony, gdy spadnie ze stołu albo gdy po uspokojeniu stołu jego górna krawędź jest poniżej liny. | Mechanika jest nowa dla kampanii. Obecne typy celów to `remove_count` (105 poziomów), `remove_tagged` (35), `remove_percent` (25) i `break_ice` (15). Daje decyzję, której kampania jeszcze nie miała: przedmiotu nie trzeba zrzucać, wystarczy go położyć albo opuścić. Strzał w podstawę słupka, który dotąd zostawiał przedmioty na stole, staje się dobrym ruchem. Ciężki przedmiot, którego zwykła kula nie zrzuci, wystarczy przewrócić. Koszt to mały etap kodu (niżej). Nie zmienia on żadnego pliku objętego hashem fizyki `a143328fb2b1068f`. |
| Typy celów w rozdziale | `lower_height` na 10 poziomach, a na pozostałych `remove_count`, `remove_tagged`, `remove_percent` i `break_ice` | Reguły §3.2 to: mechanika przewodnia na 8–10 z 20 poziomów, co najmniej cztery typy celów i żaden typ trzy razy z rzędu. Boardwalk Alleys miał na wszystkich 20 poziomach `remove_count`, więc tej reguły nie spełniał. Ten rozdział ma pięć typów celów. |
| Odrzucone | Wybuchowa przekąska (B4), powierzchnia stołu (C2), wiatr (C3), cele dwuczęściowe (C5), cel combo (C6), pozycja działa (C7), cała reszta grupy A | Szczegóły w sekcji [Odrzucone kandydatury](#odrzucone-kandydatury). |

## Co już jest w kodzie

Sprawdzono stan `main` po 180 poziomach (commit `4176274`).

| Element | Stan | Gdzie |
| --- | --- | --- |
| Typy celów | `remove_count`, `remove_tagged` (tagi albo `product_ids`), `remove_percent`, `break_ice` | `LevelDefinition.GOAL_TYPES`, `LevelLoader._matches_goal` |
| Chronione przedmioty | Przedmiot oznaczony `protected`. Jego utrata kończy poziom porażką. Jest znacznik w HUD. | `goal_tracker.gd` (`protected_lost`), 13 poziomów |
| Przyznane kule | `ball_sequence` {numer strzału: `heavy` / `bounce` / `burst`} | `gameplay.gd` (`granted_ball_for_next_shot`), 40 poziomów |
| Obrotnica | `platform.turn_step_degrees` 45 albo 90. Stół obraca się po każdym strzale. | `gameplay.gd` (`_begin_turn`, `_tick_turn`), 15 poziomów |
| Kruche i wzmocnione elementy (A6) | `cracked`, `break_impulse_scale` dla pojedynczego przedmiotu | `level_loader.gd`. `cracked` jest na 131, 150 i 151, a `break_impulse_scale` ≠ 1 nie ma na żadnym poziomie. |
| Klocki odbijające i chwytne, odważnik | `jelly_block`, `marshmallow_block`, `iron_weight`, `sandbag` | `data/products.json` |
| Powierzchnia stołu, wiatr, wybuchowa przekąska, cel wysokości | Brak | — |

**Zakres hasha fizyki.** Hash liczy `tests/gameplay/support/level_hash.gd` (`physics_parts`). Obejmuje on `data/projectile.json`, ustawienia `physics/*` projektu, wersję silnika, geometrię działa i kształty kolizji stołu (mierzone na poziomie 1) oraz kod z listy `CODE_FILES`: `product_body.gd`, `projectile.gd`, `projectile_factory.gd`, `tower_builder.gd`, `ballistics.gd`, `aim_controller.gd`, `goal_tracker.gd`, `game_flow.gd` i `destruction_service.gd`. Do hasha **nie** należą `gameplay.gd`, `level_loader.gd`, `level_definition.gd`, HUD ani solwer. `gameplay.gd` wchodzi tylko do hasha poszczególnych poziomów z obrotnicą.

**Werdykt rozstrzyga `gameplay.gd`, nie licznik.** `_verdict()` i koniec `_tick_turn()` pytają `tracker.is_goal_reached()`, a `GameFlow.tick_resolving` dostaje tylko wartość logiczną. Cel wysokości da się więc dodać bez zmian w `goal_tracker.gd` i `game_flow.gd`. Dokument Boardwalk Alleys zakładał, że cel wysokości wymaga zmiany `goal_tracker.gd`. To założenie było zbyt ostrożne.

## Mechanika i jej warianty

Liczący się przedmiot w poziomie `lower_height` jest zaliczony, gdy spełnia jeden z dwóch warunków:

1. Spadł ze stołu, został rozbity albo wpadł do wody. Zalicza się tak samo jak dziś, przez `GoalTracker`.
2. W chwili werdyktu po strzale jego górna krawędź jest poniżej `line_y`, a on sam stoi spokojnie (prędkość poniżej progów `MOTION_LINEAR` 0,12 m/s i `MOTION_ANGULAR` 0,35 rad/s). Górną krawędź liczy się ze wzoru solwera: AABB wymiarów produktu obróconych przez bazę ciała.

Zaliczenie jest **trwałe**. Przedmiot opuszczony poniżej liny nie wraca na licznik, nawet jeśli później coś go podniesie. Dzięki temu licznik w HUD nigdy nie maleje, a solwer ma monotoniczny postęp (pytanie 3 do właściciela). Wszystkie liczące się przedmioty muszą na starcie sięgać ponad linę. Loader odrzuca poziom, który tego nie spełnia. Przedmioty nieliczące się (słupki, murki, odważniki-podpory) mogą stać ponad liną.

Warianty, w kolejności wprowadzania:

1. **Podstawa zamiast szczytu.** Dwa liczące się przedmioty na słupku ponad liną. Kula w podstawę przewraca słupek i oba przedmioty lądują poniżej liny, na stole albo w wodzie. Kula w górny przedmiot zabiera tylko ten przedmiot, a dolny zostaje na słupku ponad liną. To odwrócenie nawyku z rozdziału 9, gdzie przedmioty na stole nie liczyły się.
2. **Połóż go.** Przedmiot postawiony na sztorc, np. `wood_crate_long` (1,04 m, czyli szczyt na 1,84) albo `cardboard_box_large` na boku, z liną nad wysokością przedmiotu leżącego. Kula w górną część przewraca przedmiot w miejscu. Kula nisko przesuwa go i nic nie daje. Do zmierzenia: czy przedmiot stojący na sztorc jest stabilny w obu oknach i czy kula 0,45 kg przy 15 m/s przewraca skrzynię 3,6 kg.
3. **Za ciężki, żeby zrzucić.** Liczący się `iron_weight` na niskim podeście ponad liną. Zwykła kula go nie zrzuci ze stołu (0 zaliczeń w pomiarach 165, 171 i 176), ale wystarczy, że spadnie z podestu na stół. Do zmierzenia: czy zwykła kula w podest przewraca go razem z odważnikiem. Jeśli nie, wariant przechodzi na przyznaną ciężką kulę, jak na 176 i 180.
4. **Złam nogę.** Półka na kruchym lodowym słupku (`cracked`, A6). Kula w słupek opuszcza całą półkę poniżej liny. Kula w przedmiot na półce zabiera jeden.
5. **Lina i wcześniejsze mechaniki.** Obrotnica ustawia dwie stojące skrzynie w osi działa po obrocie, kula wybuchowa opuszcza całą półkę, a chroniona szklanka stoi tam, gdzie upadłby przewrócony słupek.

**Kontrast z celem usuwania.** Na poziomach z `remove_count` w tym samym rozdziale (183, 194) położony przedmiot nadal się nie liczy. Pierwszy poziom po 181–182 celowo wraca do usuwania, żeby gracz porównał oba cele.

**Ryzyko przewodnie.** Na 170 i 180 grupy sprzęgały się, bo lekkie przedmioty jednej grupy zrzucały drugą. Przy celu wysokości sprzężenie jest jeszcze łatwiejsze. Potrącony przedmiot innej grupy zalicza się, nawet jeśli zostanie na stole. Grupy muszą więc stać dalej od siebie albo na różnych wysokościach niż w rozdziale 9, a lina musi być na tyle wysoko, żeby przedmiot, który tylko się zachwiał, nadal sięgał ponad nią. Pierwsze pomiary w Etapie 0 mają ustalić odstęp, przy którym strzał w podstawę jednej grupy nie opuszcza drugiej.

## Etap 0: kod celu wysokości (przed poziomem 181)

**Status: zrobione (06.12.2026).** Kod, testy i dokumentacja są gotowe. Pomiary i odstępstwa są opisane w [harbor_etap0.md](../verification/harbor_etap0.md).

- Hash fizyki `a143328fb2b1068f` się nie zmienił.
- Zmieniło się 15 hashy poziomów z obrotnicą. Przestemplowano je po pełnej powtórce: 180 z 180 tras wygrało na 3★ w 820 strzałach.
- Odstępstwo w testach: fiks dla przypadków 1–7 to skrzynia na worku, a nie `wood_crate_long` na sztorc. Długa skrzynia stojąca na sztorc po strzale przesuwa się do tyłu i rozbija przy upadku.
- Odstępstwo w teście solwera: solwer wygrywa fiks 9304 jednym strzałem w szczyt. Strzał w podstawę też wygrywa, przez opuszczenie, co sprawdza osobny test.
- Testy loadera są w `test_flow.gd`, obok testów `ball_sequence`.

Osobny PR przed pierwszym poziomem. Właściciele plików: gameplay (kod, testy, solwer) i ui (HUD, napisy). Szacunek to około jednej sesji agenta gameplay i pół sesji ui. Żaden plik z `CODE_FILES` ani `data/projectile.json` się nie zmienia.

**Zmiany:**

1. `scripts/gameplay/level_definition.gd`: dopisać `"lower_height"` do `GOAL_TYPES` i dodać pole `goal_line_y: float`.
2. `scripts/gameplay/level_loader.gd`: odczytać `goal.line_y` (wymagane dla `lower_height`, musi być w przedziale `platform_top_y + 0,05` < `line_y` < `tower_top_y`). W `_matches_goal` `lower_height` zwraca `true` dla każdego nieobjętego ochroną przedmiotu. Loader zgłasza błąd, gdy liczący się przedmiot na starcie ma szczyt na wysokości `line_y` lub niżej. Domyślnie `required` = liczba liczących się przedmiotów.
3. Nowy `scripts/gameplay/height_goal.gd` (około 60 wierszy, poza `CODE_FILES`):
   - słownik `lowered` (id → true);
   - `evaluate(bodies, tracker, level)`: dla każdego liczącego się ciała, które nie zostało zaliczone ani zniszczone i stoi spokojnie, liczy szczyt AABB. Gdy szczyt < `line_y − 0,02`, zapisuje ciało w `lowered`;
   - `progress(tracker)` = liczba elementów sumy `tracker.removed_ids()` i `lowered`.
4. `scripts/gameplay/gameplay.gd`:
   - pomocnicze `goal_progress()` i `goal_reached()`; dla pozostałych typów celów zwracają to samo co dziś;
   - w `_verdict()` i na końcu `_tick_turn()` przed sprawdzeniem wygranej wywołać `height_goal.evaluate(...)` (tylko dla `lower_height`), a potem użyć `goal_reached()`;
   - `tick_resolving` dostaje nadal `tracker.is_goal_reached()`. Krótsze oczekiwanie daje wtedy tylko pełne usunięcie, a opuszczenie poniżej liny ocenia się po pełnym uspokojeniu stołu, takim samym w Lite i Full;
   - HUD (`set_goal_progress`), ostrzeżenie o ostatnim strzale (`_last_shot_warned`) i `_on_progress_changed` używają `goal_progress()`;
   - migawka: `get_snapshot()` zapisuje `lowered`, a `apply_snapshot()` je odtwarza;
   - lina: poza Lite `TorusMesh` (promień `platform_radius + 0,04`, przekrój około 1,5 cm, kolor `path_dark` z palety świata) na wysokości `line_y`. Nie ma kolizji i nie jest dzieckiem `Platform`, więc nie obraca się ze stołem i nie wchodzi do kształtów mierzonych w hashu. To prymityw w kodzie, a nie nowy zasób 3D.
5. `tests/gameplay/support/level_hash.gd`: dla poziomów `lower_height` dołączyć do hasha poziomu `gameplay.gd` i `height_goal.gd`, tak jak dziś dla obrotnicy.
6. `tests/gameplay/support/solver.gd`: w `_state_of` pole `"removed"` = `g.goal_progress()`. W `_score` dla `lower_height` dodać premię za liczący się przedmiot, którego szczyt jest blisko liny: (szczyt na starcie − szczyt teraz) / (szczyt na starcie − `line_y`), obcięte do [0, 1].
7. Narzędzia: token `lower(n, y)` w `tools/gameplay/layout_tool.py` i `level_recipes.py`, opis celu w `merge_solutions.py`. Sondy laboratorium (`tools/agentNNN/probe.gd` i losowe trasy) liczą postęp przez `goal_progress()`.
8. UI: `GOAL_ICONS["lower_height"]` z istniejącą ikoną (`crate`) i podpowiedź na starcie poziomu. W `i18n/strings.csv` nowe klucze `GOAL_LOWER_HEIGHT` („Opuść ładunek poniżej liny” / „Bring the cargo below the rope”) i `WORLD_HARBOR_LOAD_LINE`.

**Skutek uboczny dla hashy poziomów.** `gameplay.gd` jest w hashu każdego z 15 poziomów z obrotnicą (110, 113, 120, 123, 134, 145, 149, 155, 168, 169, 170, 176, 177, 178, 180). Po Etapie 0 ich hashe poziomów się zmienią, choć hash fizyki zostanie bez zmian. Trzeba je przestemplować (`slow_solutions_replay.gd -- all` z `out=`, potem `merge_solutions.py --stamp`). Dowodem jest pełna powtórka 180/180.

**Testy Etapu 0:**

- Loader (`tests/unit` albo `test_data.gd`): poprawny `lower_height` z `line_y`; błędy dla braku `line_y`, liny poniżej stołu, liny ponad wieżą i liczącego się przedmiotu, który już na starcie jest pod liną.
- `tests/gameplay/test_flow.gd`, poziomy laboratoryjne:
  1. Skrzynia na sztorc przewrócona na stół wygrywa `lower_height`, choć nie opuściła stołu.
  2. Ten sam układ z `remove_count` nie wygrywa.
  3. Przedmiot, który w chwili werdyktu jeszcze się toczy, nie jest zaliczony.
  4. Zaliczenie jest trwałe: przedmiot podniesiony później nie znika z licznika.
  5. Migawka zachowuje `lowered` (gałąź solwera kończy się tak samo jak pełna powtórka).
  6. Utrata chronionego przedmiotu przy `lower_height` nadal daje porażkę.
  7. Obrotnica i `lower_height`: zaliczenia przetrwają obrót.
- Solwer: laboratoryjny poziom „podstawa zamiast szczytu” rozwiązany w jednym strzale w podstawę.
- Pełna powtórka: 180/180 tras na 3★ w 820 strzałach. Hash fizyki `a143328fb2b1068f` bez zmian. Hashe 165 poziomów bez obrotnicy bez zmian. 15 poziomów z obrotnicą przestemplowanych.
- Render HUD (pigułka celu) i kadr Mobile z liną w scenerii Harbor. Sprawdzić też obrotnicę i produkty z rozdziału 9 w Harbor: tej scenerii nie używano od poziomu 40.
- Kampania: zapis z ukończonym 180 otwiera 181 (wraca przycisk „Dalej”, a 200 przejmuje rolę ostatniego poziomu).

## Odrzucone kandydatury

| Kandydat | Powód |
| --- | --- |
| Wybuchowa przekąska (B4) | Kod da się umieścić w `gameplay.gd` (`_apply_burst` już tam jest), ale potrzebny jest nowy produkt z widocznym wyróżnikiem, czyli nowy zasób. Do tego wybuch o promieniu 1,15 m na stole o promieniu 1,08 m sięga wszystkich grup. Na 167, 178 i 179 para na wysokości stołu spadała od wybuchu przy prawie każdym kącie. Przekąska, która wybucha przy każdym rozbiciu, nasiliłaby sprzęganie grup, główną przyczynę porażek kamieni milowych 170 i 180. |
| Powierzchnia stołu (C2) | Materiał stołu jest częścią kształtów stołu w hashu (mierzonych na poziomie 1). Zmiana materiału na innych poziomach ukryłaby zmianę fizyki przed hashem. Lodowy stół według katalogu ułatwia poziomy i zsuwa grupy na siebie. |
| Wiatr (C3) | Wymaga zmiany `ballistics.gd`, który jest w `CODE_FILES`, więc zmienia hash fizyki. |
| Cele dwuczęściowe (C5) | Wymagają listy celów w `goal_tracker.gd` (hash) i dwóch liczników w HUD. |
| Cel combo (C6) | Wygrana zależy od chaotycznego trafienia wielu przedmiotów jedną kulą. Na 177–179 opóźnienie strzału o 5 klatek zmieniało takie wyniki. Zachłanny solwer gubi strzały przygotowujące. |
| Pozycja działa (C7) | Kadrowanie kamery i granice celowania (`aim_controller.gd` w hashu). |
| Krótki budżet strzałów (A5), wzmocnione elementy (A6) | To tylko dane, ale według §3.2 to drobne zwroty na sloty specjalne, a nie mechanika przewodnia. A5 wchodzi na slot 185. `cracked` z A6 jest wariantem 4 celu wysokości (192). |
| Pozostałe z grupy A, klocki z grupy B, przyznane kule, obrotnica | Są już w kampanii (patrz tabela wyżej). Wracają tylko jako wcześniejsze mechaniki, najwyżej dwie na poziom. |

## Koncepcje poziomów

L oznacza `lower_height`. Wysokości liny i współrzędne są szkicami. Wszystkie decyzje i trasy trzeba zmierzyć.

| Poziom | Roboczy tytuł | Szkic | Decyzja gracza | Status |
| --- | --- | --- | --- | --- |
| 181 | Below the Line | L, lina y 1,7 (szkic: 1,45). Otwarcie uczące, dwie grupy i przegroda. Z prawej (0,6; 0,1) i z lewej (−0,6; 0,1) słupki z odważnika i bloku pianki, na każdym liczący się `ring_toss_crate` (szczyt 1,90) i liczący się przedmiot na górze: `plush_box` przesunięty do przodu, `cotton_candy_tub` przesunięty na zewnątrz. Pośrodku przegroda z trzech odważników. Cel: wszystkie 4 pod linę. 3★ ≤ 2, 2★ ≤ 3, 5 kul. | Kula nisko w słupek (skrzynka albo pianka) zabiera całą grupę: część ląduje na stole pod liną, część spada. Kula w przedmiot na górze zabiera tylko jego, skrzynka zostaje nad liną. Złe otwarcie kosztuje gwiazdkę. | **Gotowy** (lab 45163). [Pomiary](../verification/harbor_level_181.md) |
| 182 | Lay Them Down | L, lina y 1,2 (szkic: ≈ 1,5). Dwa worki z piaskiem postawione na sztorc (`sandbag:sx`). A pośrodku (0; 0,3) na stole, za nim (z −0,265) liczący się `orange_bottle`. B z lewej (−0,65; 0,25) na nieliczącym się bloku pianki. Z tyłu (−0,33; −0,1) nieliczący się lodowy słupek. Cel: wszystkie 3. 3★ ≤ 2, 2★ ≤ 3, 5 kul. | Kula w górną połowę worka A kładzie go w miejscu, a worek przewraca butelkę. Kula w środek worka tylko go przesuwa i worek stoi dalej nad liną. Worek B spada z pianki na stół od kuli w worek; kula nisko w piankę zwykle go zostawia. Złe otwarcie kosztuje gwiazdkę. | **Gotowy** (lab 47293). [Pomiary](../verification/harbor_level_182.md) |
| 183 | Off the Dock | `remove_count`, kontrast z 181–182. Podobny słupek z dwiema paczkami i stojąca skrzynia, ale cel to zrzucić wszystkie 3 ze stołu. Skrzynia stoi przy krawędzi. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Przewrócona skrzynia i paczki leżące na stole się nie liczą. Skrzynię trzeba wypchnąć za krawędź kulą w środek, a paczki zdjąć kulą w szczyt słupka. Strzał w podstawę z 181 zostawia paczki na stole i kosztuje gwiazdkę. | Planowany |
| 184 | Too Heavy to Throw | L, lina y ≈ 1,4. Liczący się `iron_weight` na podeście z dwóch worków z piaskiem (szczyt około 1,6). Obok wysoki słupek z lekką parą (`peanut_tin`, `soda_blue`). Cel: 3. 3★ ≤ 2, 2★ ≤ 3, 5 kul. Jeśli zwykła kula nie przewraca podestu: kula 1 ciężka. | Zwykła kula w odważnik nic nie daje, a kula w górny worek podestu zsuwa odważnik na stół. Jeśli pomiar to obali, ciężka kula 1 musi trafić w odważnik, a nie w lekką parę. | Planowany |
| 185 | Three Ropes Only | Slot specjalny, `remove_tagged` (tylko `orange_jar`) i budżet trzech kul (A5): base_shots 3, 3★ ≤ 2, 2★ ≤ 3. Dwa słoiki pomarańczowe za nieliczącymi się kartonami na dwóch słupkach z odważników. | Kula w karton zabiera karton, ale słoik zostaje. Trzeba trafić słoik ponad kartonem. Pudło kosztuje gwiazdkę, a dwa pudła porażkę. | Planowany |
| 186 | Mind the Mooring | L, lina y ≈ 1,5, chroniona szklanka coli (A1). Słupek z dwiema liczącymi się paczkami. Za nim, w kierunku, w który pada przy 0°, szklanka na niskim podeście. Z boku stojąca skrzynia. Cel: 3 bez strącenia szkła. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Strzał w podstawę, nowy nawyk z 181, przewraca słupek na szklankę i kończy poziom porażką. Paczki trzeba zdjąć po jednej, górą. Skrzynię wystarczy położyć. | Planowany |
| 187 | Turning Tide | `remove_percent` 75 % i obrotnica 90° (jak 155). Trzy grupy po dwa przedmioty, z tego jedna widoczna dopiero po obrocie. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Która grupa teraz, która po obrocie. Procent pozwala zostawić najtrudniejszy przedmiot, ale tylko jeśli otwarcie zabiera całą parę. | Planowany |
| 188 | Burst the Shelf | L, lina y ≈ 1,6, kula 1 wybuchowa. Półka ze 179–180: dwa przedmioty na dwóch słupkach o różnej wysokości. Obok wysoki słupek z parą i stojąca skrzynia. Cel: 5. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Kula wybuchowa w wyższy przedmiot półki opuszcza oba. Kula wybuchowa w słupek albo w skrzynię to strata, bo te grupy spadają od zwykłej kuli. Półka stoi wysoko, poza zasięgiem wybuchu na stole (lekcja 167 i 173). | Planowany |
| 189 | Cold Storage | `break_ice`, Harbor (`ice_slab`, `ice_cube`). Ładunek leży na lodowych płytach na dwóch poziomach. Cel: rozbić lód (4). 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Kula w ładunek zrzuca ładunek, ale lód zostaje. Trzeba trafić w płyty od czoła, kolejność decyduje, czy górna płyta spadnie na dolną. | Planowany |
| 190 | Four Holds | Kamień milowy, L, lina y ≈ 1,55, kula 1 wybuchowa. Cztery grupy rozdzielone wysokością: A wysoki słupek z parą z tyłu (podstawa), B dwie stojące skrzynie w osi z lewej (połóż), C półka z przodu z prawej (kula wybuchowa), D słoik na podeście z kruchym lodem (złam nogę). Cel: 8. Minimum 4 strzały solwera, 3★ ≤ 4, 2★ ≤ 5, 6 kul. | Każda grupa ma jeden właściwy strzał i jeden zły. Kula wybuchowa poza półką i strzał w szczyt zamiast podstawy kosztują po strzale. Kolejność jest dowolna, pod warunkiem że gruz A pada za tylną krawędź (lekcja 180). | Planowany |
| 191 | Slack Water | Oddech, `remove_count`, same zwykłe kule, dwie grupy: alejka trzech lekkich przedmiotów (161) i słoik na słupku. 3★ ≤ 2, 2★ ≤ 3, 5 kul. | Kula w przód alejki zabiera całą linię, kula w bok tylko jeden przedmiot. | Planowany |
| 192 | Break the Leg | L, lina y ≈ 1,5. Półka z deski (`fair_plank`) na dwóch nogach: lewa z odważnika, prawa z kruchego lodowego słupka (`ice_pillar`, `cracked`). Na desce trzy liczące się przedmioty. Z tyłu słupek z jednym przedmiotem. Cel: 4. 3★ ≤ 2, 2★ ≤ 3, 5 kul. | Kula w kruchą nogę opuszcza deskę z trzema przedmiotami pod linę. Kula w przedmiot na desce zabiera jeden. Kula w odważnikową nogę nie robi nic (lekcja 158). | Planowany |
| 193 | Tins to the Water | `remove_tagged` (`peanut_tin`), kule 1 i 2 odbijające. Dwie puszki w rzędzie w poprzek stołu za nieliczącymi się murkami. Banda z odważnika obróconego o 45° (172). 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Tylko kula odbijająca z bandy biegnie wzdłuż rzędu. Kula odbijająca wydana gdzie indziej zostawia rząd dla zwykłych kul. | Planowany |
| 194 | Push, Don't Topple | `remove_count`, kule 2 i 4 ciężkie, obrotnica 90° (176). Stojąca skrzynia przy krawędzi. Po obrocie stoi w osi tak, że ciężka kula wypycha ją za krawędź. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Przewrócenie nie wystarczy, bo to nie cel wysokości. Ciężka kula 2 musi trafić po obrocie, a nie w słupek. | Planowany |
| 195 | Hold the Glass | Slot specjalny, `remove_percent` 80 % i chroniona szklanka (175). Trzy słupki w poprzek, szklanka przed środkowym. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Procent pozwala zostawić przedmiot nad szklanką. Gracz, który go zostawi, nie ryzykuje porażki. | Planowany |
| 196 | Lay Them on the Turn | L i obrotnica 90°. Dwie stojące skrzynie obok siebie w poprzek stołu (w osi dopiero po obrocie). Słupek z parą z tyłu. Słoik na podeście, który po dwóch obrotach chowa się za słupkiem (168). Cel: 5. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Skrzynie kładzie jedna kula tylko przy 90°. Słoik jest dostępny tylko teraz. Trasa: słoik, skrzynie, słupek. | Planowany |
| 197 | Heavy, Then Burst at Sea | `remove_count`, kula 1 ciężka, kula 2 wybuchowa (179). Odważnik ze stykającym się słoikiem, półka i wysoki słupek. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Każda kula specjalna opłaca się w jednej grupie. To przypomnienie przed finałem, że przy usuwaniu odważnik trzeba zrzucić, a nie położyć. | Planowany |
| 198 | Heavy Below | L i ciężka kula 2. Liczący się odważnik na wysokim podeście z worków i odważników (≤ 6 warstw, ≤ 4,1 m), którego zwykła kula nie przewraca. Słupek z parą i stojąca skrzynia. Cel: 4. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Ciężka kula 2 w odważnik zsuwa go z podestu na stół (to wystarczy). Ciężka kula w słupek albo skrzynię to strata. Droga ciężkiej kuli musi zostać wolna od gruzu (lekcja 176 i 180). | Planowany |
| 199 | Tagged Cargo | `remove_tagged` (`shipping_box`), obrotnica 90°, kula 3 wybuchowa. Dwie paczki na półce, która staje w osi przy 180°, i nieliczące się kartony obok. 3★ ≤ 3, 2★ ≤ 4, 5 kul. | Kula wybuchowa 3 przy 180° w półkę zabiera obie paczki. Wcześniej zwykłe kule zdejmują osłony. Kula wybuchowa przy złym kącie zrzuca kartony, a paczki zostają. | Planowany |
| 200 | Under the Load Line | Finał, L, lina y ≈ 1,55, obrotnica 90°, kula 2 ciężka, kula 3 wybuchowa, kula 6 ciężka (wzór 180). Cztery grupy: A liczący się odważnik na podeście (ciężka kula przy 90°), B półka (kula wybuchowa przy 180°), C dwie stojące skrzynie (połóż), D wysoki słupek z parą (podstawa). Cel: 8. Minimum 4 strzały solwera, 3★ ≤ 4, 2★ ≤ 5, 6 kul. | Obrotnica decyduje, kiedy ciężka i wybuchowa kula się opłacają. Zwykłe kule idą w podstawę D i w C. Strzał w szczyt D zamiast podstawy kosztuje gwiazdkę. Ciężka kula wydana gdzie indziej zostawia A na kulę 6. | Planowany |

### Pomiary 181

- Szkic się nie sprawdził: stojąca `wood_crate_long` rozbija się zamiast położyć (Etap 0), a jeden słupek z dwiema paczkami wygrywa każdym strzałem. Dwie grupy obok siebie sprzęgały się (kula ślizga się po narożniku skrzynki albo odbija od galaretki w drugą grupę), dopóki między nimi nie stanęła przegroda z odważników na tej samej głębokości.
- Grupy z tyłu stołu traciły wszystko za stołem i lina była tylko ozdobą. Grupy przesunięte do przodu (z 0,1) zostawiają na stole pod liną skrzynkę albo przedmiot z góry w około połowie strzałów w piankę.
- Solwer Lite (wiązki 1, 2, 3, 6) i real-scene: 3★ w 2, najmniejsza wiązka 1. Z limitem 1 strzału brak wygranej do wiązki 16. 1760 kontynuacji po 11 złych otwarciach: 0 × 3★. Skany i siatka 0,05 m z opóźnieniem 5 klatek: 0 strzałów na dwie grupy. Odległość 0,338 (67).
- W Lite i Full postęp po strzałach jest taki sam, ale ten sam przedmiot bywa raz opuszczony na stół, raz usunięty. Wymóg „ten sam zbiór `lowered`” spełnia tylko część tras (zapisana trasa R3 tak).

### Pomiary 182

- Szkic się nie sprawdził. Skrzynie i kartony postawione na sztorc (`wood_crate_long`, `cardboard_box_large`, `ring_toss_crate`, `crate_long`, deska, taca, puszka) kula wyrzuca ze stołu albo rozbija. Kładzie się w miejscu tylko worek z piaskiem na sztorc (`sandbag:sx`): kula wysoko (y ≥ 1,11 przy worku na stole) kładzie go (szczyt 1,14), kula w środek albo nisko przesuwa go i worek stoi dalej (szczyt 1,28).
- Domino z dwóch worków nie działa: tylny worek łapie przedni, który zostaje oparty nad liną (szczyt 1,29–1,39). Łańcuch worek → butelka → butelka też nie: butelki podpierają się nawzajem. Działa tylko worek → lekka stojąca butelka (`orange_bottle`, odstęp 0,25 m), więc „połóż je” to jedna para, a nie alejka.
- Przedmioty postawione na worku zjeżdżają razem z nim i zostają nad liną; grupa „worek z ładunkiem na górze” odpadła. Worek podniesiony na słupku spada na stół od każdego trafienia, ale wieża albo słupek za nim łapie go opartego nad liną. Na słupku z odważnika i pianki kula w piankę zostawia worek leżący na odważniku (szczyt 1,53), dlatego B stoi na samej piance.
- Kula w środek worka przesuwa go w bok proporcjonalnie do |x| (x 0,45: 0,14 m). Para A stoi więc na x 0; po jednym pchnięciu w środek wysoka kula nadal kładzie obie (32/45 w siatce).
- Przegroda nie zatrzymuje rzadkiego odbicia z lewej krawędzi worka A w worek B (1/1476 w siatce 0,05 m z opóźnieniem 5 klatek, 1/81 w siatce wokół punktu (−0,2; 1,4)). Solwer go nie znajduje (wiązki do 16). Lodowy słupek z tyłu podnosi odległość do 0,336 (131); słupek przed workami dawał 0,304–0,322.
- Solwer Lite (wiązki 1, 2, 3, 6) i real-scene: 3★ w 2, najmniejsza wiązka 1. Z limitem 1 strzału brak wygranej do wiązki 16. 1440 kontynuacji po 9 wymuszonych otwarciach: 0 × 3★. Losowe trasy bez wymuszenia: 49/200 na 3★ (liczące się), 43 porażki, głównie od powtarzanych pchnięć worka A w środek.

## Kamień milowy i finał

Pomiary 161–180 ustalają realistyczną skalę.

- **Pięć grup na jednym stole nie działa** (próba 170, fiksy 14001–14652; finał 180, rundy e1–e25). Lekkie przedmioty jednej grupy przelatywały przez stół i zrzucały inną. Solwer wygrywał w 2–4 strzałach.
- **Cztery grupy działają**, gdy każda stoi osobno na słupku albo przy krawędzi i rozdziela je wysokość (174, 180).
- **Promień wybuchu 1,15 m jest większy niż promień stołu 1,08 m.** Kula wybuchowa na wysokości stołu zabiera wszystko, więc jej celem jest tylko półka nad stołem.
- **Gruz blokuje drogę ciężkiej kuli.** Na 180 gruz z przednich lewych grup trafiał na pas z ∈ [−0,17; 0,12]. Grupy z tyłu zrzucają gruz za tylną krawędź.
- **Słupek: najwyżej około 6 odważników i 4,1 m.** Słupek z 8 warstwami kołysał się o 14 mm (174), a wieża 4,18 m przekroczyła limit (177).

Dlatego kamień milowy 190 i finał 200 mają **cztery grupy i minimum 4 strzały solwera** (3★ ≤ 4, 2★ ≤ 5, 6 kul, szablon finału: 3★ ≤ min, 2★ ≤ min + 1, kule min + 2). Piąta grupa lub 5–6 strzałów to cel tylko wtedy, gdy pomiar pokaże, że cel wysokości tego nie psuje. Cel wysokości łatwiej sprzęga grupy (patrz [ryzyko przewodnie](#mechanika-i-jej-warianty)), więc plan zakłada raczej 4 niż 5.

Jeśli kamień milowy 190 nie wyjdzie, jak próba 170, slot 190 dostaje zwykły poziom, a kamień milowy przechodzi na slot 191–194, tak jak w rozdziale 9 przeszedł ze 170 na 174.

## Krzywa trudności

Wzór planu (§4.2) daje dla rozdziału 10 bazę `S_base = 6,5 + 0,15·6 = 7,4`, o jeden mniej w rozdziale z nową mechaniką, czyli 6,4 strzału solwera. Rozdziały 141–160 i 161–180 odeszły od tej skali. Poziomy z jedną decyzją miały 2–4 strzały solwera, a kamień milowy i finał po 4, bo piąta grupa sprzęgała się z innymi. Linia ładunkowa trzyma się tej praktyki. Otwarcie (181) i pierwsza praktyka (182) mają 2 strzały i dwie grupy. Kontrast 183 i poziomy 184–189 mają 2–3 strzały. Slot specjalny 185 ma budżet trzech kul. Kamień milowy 190 ma cztery grupy i 4 strzały. Oddech 191 ma 2 strzały i dwie grupy. Poziomy 192–199 mają 2–3 strzały i łączą cel wysokości z najwyżej dwiema wcześniejszymi mechanikami (krucha noga, obrotnica, ciężka i wybuchowa kula, chroniona szklanka). Ostatni odcinek 196–199 przypomina połączenia z 176–180 przed finałem. Finał 200 ma cztery grupy i 4 strzały i łączy obrotnicę, dwie różne przyznane kule i cel wysokości. Na każdym poziomie złe otwarcie ma kosztować gwiazdkę. Porażkę od jednego strzału ma dawać tylko chroniona szklanka (186, 195), tak jak na 164 i 175. Na 185 porażkę dają dopiero dwa pudła, bo budżet to trzy kule.

## Poprzeczka jakości

Każdy poziom ma spełnić te same wymagania co 161–180, plus dwa punkty dla celu wysokości.

- **Odległość** od wszystkich poziomów kampanii ≥ około 0,3, cel 0,32. Narzędzie odległości porównuje układy, a nie typ celu, więc sam cel wysokości nie dodaje odległości (pytanie 4).
- **Prawdziwa decyzja**:
  - standardowy solwer Lite (wiązki 1, 2, 3, 6) i real-scene (wiązka 6) znajduje 3★ w minimum strzałów, a z limitem o jeden mniejszym nie wygrywa;
  - zamierzone dobre otwarcie jest zarazem najlepszym zachłannym otwarciem. Inaczej solwer gubi trasę, jak na 165, 176 i 179;
  - wymuszone złe otwarcia z 80 losowymi kontynuacjami każde (cele tylko liczące się i wszystkie przedmioty) nie dają 3★;
  - 200 losowych tras bez wymuszenia;
  - skany 0,1 m i przesunięte o pół kroku (OX 0,05, OY 0,075) oraz siatka 0,05 m z `PROBE_DELAY=5` nie znajdują strzału, który zabiera dwie całe grupy. Opóźnienie zmieniało chaotyczne trafienia na 177–179.
- **Stabilność**: oba okna, `LAB_STRICT_SETTLE=1` (3,5 s) i `LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1` (20 s). Dla celu wysokości dodatkowo: żaden liczący się przedmiot nie opada w oknie poniżej liny (żadnego zaliczenia bez strzału), a stojące skrzynie mają przechył ≤ 0,3°.
- **Tryby**: Lite, Full i Full z HUD dają te same pierwsze kontakty, zaliczenia na strzał (w tym zbiór `lowered` w każdym werdykcie) i gwiazdki. W Harbor przedmioty wpadają do wody, więc klatki zaliczeń w Full mogą się różnić od Lite o kilka klatek, jak w Boardwalk (pytanie 4 z rozdziału 9).
- **Werdykt w spoczynku**: dla każdego strzału na trasie zapisać największą prędkość liczącego się przedmiotu w chwili werdyktu. Werdykt po limicie czasu (4 + 2 s) przy toczącym się przedmiocie odrzuca układ.
- **Pełna powtórka**: `slow_solutions_replay.gd -- all` daje komplet tras na 3★. Hash fizyki `a143328fb2b1068f` bez zmian. Hash poziomu wpisany do `solutions.json`.
- **Kadr Mobile** (540 × 960): widać wszystkie liczące się przedmioty albo wiadomo, który pojawia się po obrocie. Lina jest czytelna na tle wody i nieba Harbor. Liczący się odważnik musi się różnić od odważników w słupkach. Na 179 i 180 nie dało się ich odróżnić.
- **Udział drewna** (`tools/gameplay/brown_share.py`) < 20 % przedmiotów. W Harbor to ważne, bo skrzynie i paczki są brązowe („brown harbor” w §3.2).

## Otwarte pytania do właściciela

1. Czy rozdział ma dostać wariant „Harbor fog morning” (niebo, mgła, światło w `tools/environment`)? Bez tego strona używa scenerii Harbor bez zmian. To ta sama otwarta sprawa nowych zasobów wyglądu co przy Boardwalk Alleys.
2. Czy mechanika przewodnia może wymagać małego etapu kodu (`height_goal.gd` i zmian w `gameplay.gd`, loaderze, HUD i solwerze), który nie zmienia hasha fizyki, ale zmienia hashe 15 poziomów z obrotnicą (trzeba je przestemplować po pełnej powtórce)?
3. Czy zaliczenie „poniżej liny” ma być trwałe (propozycja: licznik nigdy nie maleje), czy liczone od nowa po każdym strzale (przedmiot podniesiony z powrotem znika z licznika)?
4. Czy narzędzie odległości ma uwzględniać typ celu i wysokość liny? Dziś poziom `lower_height` z układem podobnym do poziomu z `remove_count` byłby za blisko, choć gra się w niego inaczej.
5. Jak ma wyglądać lina? Propozycja: cienki pierścień liny wokół stołu (prymityw w kodzie, kolor ze ścieżki palety), bez słupków i nowego modelu.
6. Nazwa: „Harbor Load Line” / „Linia ładunkowa” jest robocza.
7. Czy kampania po 200 ma się kończyć tak jak po 180 (bez „Dalej”), dopóki nie powstanie rozdział 11?
