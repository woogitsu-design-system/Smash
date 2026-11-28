# UI / UX — specyfikacja do implementacji

Pionowe 9:16 / 19.5:9, UI skalowane responsywnie, safe area, duże obszary dotyku. Jedna rodzina fontów z licencją oraz polskimi znakami. Teksty PL/EN z kluczy lokalizacji. Kolory: granat, krem, turkus, koral, jasnożółty. Nie kopiować napisów ani liczników z concept artu.

## Gameplay
Górny pas: numer poziomu, prosty cel (np. 3/12), pauza. Dół po lewej: ikona pocisku i liczba pozostałych strzałów. Dół środek: przestrzenna armata. Pasek celownika wyłącznie podczas celowania. Zero paneli sklepu, walut premium, monet, reklam, zakupów i ofert. Brak gwiazdek wyświetlających z góry nieuzyskany wynik. Gracz dotyka planszy, celuje przeciągnięciem, puszcza i strzela. HUD nie przyjmuje gestu celowania.

## Wynik
Victory: trzy miejsca na gwiazdki, zużyte strzały, nagroda monetowa. Dwa CTA: Dalej (dominujące), Powtórz (drugorzędne), opcjonalnie Powrót do mapy. Defeat: Powtórz, Mapa. Nie sprzedawać strzałów w ekranie porażki. Poziom wynikowy pokazuje dokładnie wartości transakcji.

## Mapa
U góry saldo monet oraz ustawienia. Ilustrowana przestrzenna ścieżka na molo, węzły poziomów ukończonych, bieżącego i zablokowanych. Zamiast generować setki widocznych węzłów, paginuj po świecie. Główne CTA: Graj (aktualny poziom). Warsztat i mapa w prostej nawigacji, nie 10 zakładek. Dla MVP dopuszczalna estetyczna lista poziomów; mapa przestrzenna po vertical slice.

## Warsztat
Podgląd 3D tej samej armaty (orbit z ograniczeniem). Dwa wiersze upgrade: Moc i Amunicja; cena, aktualny poziom, wartość po zakupie, przycisk. Wyraźny stan max i brak środków. Zakupy sekwencyjne; nie sumować mnożników. Skórki po core MVP. Żadnych klejnotów i lootboxów.

## Ustawienia
Muzyka, efekty, haptyka, język, jakość grafiki 30/60 FPS. Pauza ma Wznów, Restart, Mapa. Wyjście z próby nie zapisuje nagrody; transakcje tylko przy wygranej. Restart nie kosztuje monet. Dla użytkowników leworęcznych opcja zamiany pozycji HUD-u bez zmiany układu kamery.

## Zdarzenia
`level_start`, `shot_fired`, `goal_progress_changed`, `level_resolved`, `reward_committed`, `purchase_committed`, `pause_changed`. UI słucha stanu, nie modyfikuje bezpośrednio salda, amunicji i wyniku. Na żadnym ekranie nie ma martwych przycisków. Nawigacja i kluczowe akcje mają wyraźne reakcje.
