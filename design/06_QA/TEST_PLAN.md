# Test plan

## Status paczki
- Koncepty: wygenerowane ilustracje; 3 wybrane z większej liczby. Nie są screenshotami gotowej gry. Różne wyglądy armat i HUD-u w obrazach są świadomie odrzucone jako źródło specyfikacji; obowiązuje art bible i GDD.
- Modele: 14 produktów i 2 rekwizyty GLB wygenerowane proceduralnie. To blockout, bez finalnych UV/tekstur produkcyjnych, rigów, animacji i modeli zniszczeń. Nie ma gotowej scenerii 3D ani efektów dźwiękowych.
- Dane: jedna pełna geometryczna plansza, dziewięć opisów do ręcznego wykonania, ekonomia startowa, symulacja przy 2,5 gwiazdki/poziom bez zakupów. Fizyka i ekonomia nie były playtestowane.
- Godot: w środowisku tworzenia paczki nie ma binarnego Godot ani urządzenia Android. Kod nie został uruchomiony, nie ma APK ani potwierdzenia FPS. Poniższa lista jest planem testów, nie raportem zaliczenia.

## QA przed pierwszym buildem
- [ ] Import wszystkich GLB i tekstur, poprawne osie, normalne, rozmiary, pivot, collider.
- [ ] Headless editor import i uruchomienie sceny bez błędów.
- [ ] Tower 1 stabilny przez 3 s po inicjalizacji; wszystkie poziomy stabilne.
- [ ] Strzał zgodny z guide; brak zużycia amunicji po anulowaniu; brak podwójnego strzału przy dotyku; UI nie strzela.
- [ ] Zwycięstwo ostatnim pociskiem ma pierwszeństwo przed porażką; obiekt zlicza się najwyżej raz; fizyczne odłamki nie dają monet.
- [ ] Pauza zatrzymuje rozgrywkę; retry resetuje całą scenę, brak wycieków i pozostawionych callbacków.
- [ ] Economy: pierwszy clear L1 3★ = 175; drugi clear L1 3★ = 0; zmiana 2★ -> 3★ = 25; pierwszy L10 2★ = 300; powtórzenie milestone = 0; zakup przy braku salda odrzucony; max tier; idempotentny zapis i backup.
- [ ] Każda plansza do przejścia bez zakupów i z bazową armatą, także 3★. Przetestować replay, restart i postęp.
- [ ] PL/EN, 9:16, 19.5:9, safe area, dłuższe napisy, UI reaguje poprawnie.
- [ ] CPU/GPU profil: realne 60 FPS cel, opcjonalnie stabilne 30 FPS. Zmierzyć na urządzeniu, uwzględnić długą sesję i przegrzewanie.
- [ ] Porównać screenshoty finalnej gry z konceptem; poprawić wszystkie niezamierzone placeholdery.
- [ ] Brak oznaczeń marek, autorski wygląd opakowań, licencje zewnętrznych assetów, testy Android export.
