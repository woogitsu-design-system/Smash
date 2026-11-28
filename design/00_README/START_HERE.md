# Instrukcja dla modelu wykonującego grę

Jesteś głównym programistą i technical artistą projektu Snack Smash. Masz stworzyć oryginalną, piękną grę mobilną w pełnym 3D. Priorytet: jakość oprawy i fizyki, a nie liczba funkcji. Nie kopiuj logo, opakowań 1:1, armaty, platformy i środowiska z gry referencyjnej. Nie używaj obrazów wygenerowanych przez AI jako płaskiej gry udającej 3D.

## Hierarchia źródeł
1. `02_DESIGN/GDD_PL.md`, `ART_DIRECTION.md`, `UI_SPEC.md` — wymagania i cele.
2. `03_DATA/*.json` — parametry startowe i formaty danych. Są nadrzędne względem przypadkowych liczb w concept arcie.
3. `01_CONCEPT_ART/01_boardwalk_gameplay.png` — docelowa jakość i tożsamość graficzna. Pozostałe ilustracje pokazują inne scenerie, nie alternatywne HUD-y do skopiowania.
4. `04_GODOT_STARTER` — nieprzetestowany kod i modele blockout. Możesz przepisać, jeśli wymaga tego jakość.

## Wykonaj etapami
- A: sprawdź środowisko i projekt. Zainstaluj stabilny Godot 4.6+, uruchom import, sprawdź błędy skryptów i scen. Zaimplementuj i przetestuj strzelanie, trajektorię, stabilną wieżę, cele i reakcje fizyczne. Nie twórz jeszcze sklepów ani reklam.
- B: doprowadź jeden poziom na molo do jakości artystycznej referencji. Ręcznie dopracuj modele (bevel/UV/materialy), zbuduj spójną scenę 3D i prawdziwy HUD, dodaj dźwięki i efekty. Pokaż prawdziwe screenshoty przed/po strzale z builda. Jeżeli brakuje assetów, zgłoś brak, a nie udawaj finalnego wyglądu.
- C: przygotuj 10 ręcznie przetestowanych poziomów, mapę, warsztat, ekonomię monet, zapis i testy. Dane w `level_plan.json` to plany, nie gotowe layouty.
- D: zbuduj Android APK/AAB, przeprowadź testy na konkretnym urządzeniu, profiluj FPS, CPU, GPU, pamięć i temperaturę. Dopiero potem kolejne światy.

## Zakazy jakościowe
Brak generycznych gradientów i rozbudowanych dashboardów na gameplayu. Brak stockowych płaskich ikon zmieszanych z 3D. Brak przypadkowego pseudo-tekstu. Brak kopiowania charakterystycznych znaków i konturów opakowań. Brak pay-to-win, przymusowych reklam, energii i premium waluty w MVP. Nie generuj 100 nieprzetestowanych poziomów. Nie ogłaszaj sukcesu testów, których nie uruchomiłeś.

## Dostarcz
Repo projektu Godot, licencje assetów, poprawne dane, dokumentację uruchomienia, realne screenshoty, logi testów i raport problemów. Zatrzymaj się po każdym milestone, jeśli warunki akceptacji nie są spełnione.
