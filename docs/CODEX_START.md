# Prompt startowy dla nowej sesji Codex

> /goal Kontynuuj rozwój mobilnej gry **Snack Smash** w Godot 4.6 stable, najpierw na Androida, potem na iOS. Sklonuj `https://github.com/woogitsu-design-system/Smash.git`. Domyślna gałąź to `main`. Pobierz aktualne `origin/main` i pracuj na nowej gałęzi od `main`.
>
> Zacznij od `docs/HANDOVER.md` §0, następnie przeczytaj `CONTRACTS.md`, `docs/DECISIONS.md` i dokumenty odpowiednich obszarów w `docs/agents/`. Sprawdź na GitHubie stan ostatnich PR-ów i CI. Kampania ma 150 poziomów. Poziomy 101–120 tworzą „Powrót w Alpy”, 121–140 „Drugą zmianę”, a 141–150 Alpine Trials. Poziom 9200 oraz plansze 9100–9119 służą do testów laboratoryjnych.
>
> Przygotuj środowisko według §4 przekazania projektu. Sprawdź wersję Godota, zaimportuj czyste `main` do prywatnej kopii przez `tools/sandbox.sh lead import` i uruchom `tools/ci/run_tests.sh /tmp/ssbox/lead`. Na maszynie poprzedniej sesji można najpierw wczytać `/workspace/work/toolchain/activate.sh`, jeśli plik istnieje.
>
> Pracuj w sposób ciągły i używaj maksymalnej dostępnej liczby agentów **GPT‑6.2 Sol** do niezależnych prac. Przydziel każdemu osobny obszar plików i sandbox. Koordynator łączy wyniki. Po każdej gotowej części wykonaj testy, otwórz PR z bazą `main` i scal po zielonym CI. Sprawdź CI scalonego commita na `main` i rozpocznij następny niezależny etap.
>
> Najpierw sprawdź wyniki w `docs/verification/rooftop.md` oraz w `docs/verification/generator_v0.md`. Wyniki generatora są w `docs/verification/generator_spread.md` i `docs/verification/spread_141_149_access.md`. Kontynuuj od szkiców w `docs/verification/alpine_151_153_drafts.md`. Właściciel pominął test na fizycznym Androidzie. Decyzja o zamrożeniu fizyki pozostaje otwarta. Dalej rozwijaj generator na podstawie zmierzonych odrzuceń i sprawdzaj mechaniki na poziomach laboratoryjnych. Przy dodawaniu kolejnego świata korzystaj z planu `docs/research/levels_1000.md` i decyzji właściciela. Przy zmianie chronionych skryptów fizyki odtwórz rozwiązania przed zapisaniem nowych hashy. Oddziel wyniki symulacji od wyników pomiaru na fizycznym urządzeniu. APK buduj lub wysyłaj na osobną prośbę.
