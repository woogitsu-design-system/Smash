# SNACK SMASH – BOARDWALK
## Game Design Document + brief wdrozeniowy dla modelu programistycznego

Wersja 0.2 | Koncepcja oryginalnej mobilnej gry 3D | Android / iOS

> Dokument jest źródłem prawdy dla implementacji. Załączone wizualizacje to concept art, nie gotowe zrzuty działającej gry, nie tekstury i nie specyfikacja UI. Napisy, ceny, liczniki, układy i nazwy widoczne na obrazach są przykładowe. W razie sprzeczności stosuj ten dokument. Nie kopiuj istniejących marek, assetów ani interfejsu referencyjnego 1:1. Snack Smash – Boardwalk to nazwa robocza, bez weryfikacji dostępności znaku towarowego.

## 1. Cel produktu

Stworzyć atrakcyjną grę casual/physics puzzle, w której gracz strzela z zabawkowej armaty do przestrzennych konstrukcji z produktów sklepowych i doprowadza do ich zawalenia. Priorytety: czytelna fizyka, satysfakcja z rozgrywki, własna spójna oprawa artystyczna, krótka sesja i uczciwa ekonomia. Nie budować generycznej gry hypercasual z menu dominującym nad rozgrywką.

- Platformy: Android jako pierwsza wersja, iOS po walidacji.
- Orientacja: portrait, projekt referencyjny 1080 × 1920, skalowanie na ekrany 19.5:9 i tablety z zachowaniem safe area.
- Silnik: Godot 4.6 (lub nowsze sprawdzone stabilne wydanie 4.x), GDScript, renderer Mobile, Jolt Physics. Compatibility jako testowany profil alternatywny. Przypiąć dokładną wersję przed wdrożeniem i przetestować rzeczywisty Android build na urządzeniu.
- Rozgrywka: pełne 3D, kamera perspektywiczna, rzuty balistyczne, RigidBody3D i kolizje. Nie symulować fizyki CSS-em ani nie nakładać interaktywnego HUD na statyczny obraz wygenerowany przez AI.
- Grupa docelowa: szeroka grupa graczy casual. Bez przemocy wobec postaci, bez krwi i realistycznej broni.
- Czas poziomu: docelowo 30–90 sekund; trudniejsze poziomy 90–150 sekund.
- Jednoręczna obsługa, tryb offline w podstawowej wersji.

## 2. Pętla rozgrywki i sterowanie

1. Wczytaj poziom; pokaż platformę, konstrukcję, cel, liczbę strzałów.
2. Gracz dotyka strefy gry, przeciąga palec, aby ustawić kierunek; armata obraca się i pokazuje dyskretny celownik oraz krótki fragment trajektorii.
3. Zwolnienie palca wykonuje jeden strzał. Dotyk przycisków HUD nie może wywołać strzału. Anulowany dotyk nie zużywa amunicji. Zasięg celowania ograniczony do przestrzeni możliwej do trafienia. Nie stosuj losowego rozrzutu.
4. Pocisk zadaje impuls fizyczny, przedmioty zderzają się, łamią lub spadają. Gracz widzi reakcję łańcuchową, a następnie może celować ponownie.
5. Po osiągnięciu celu następuje zakończenie, naliczenie gwiazdek i jednorazowa transakcja nagrody. Gracz wybiera kolejny poziom, powtórkę albo mapę.
6. Gdy zabraknie strzałów, gra czeka na rozstrzygnięcie ostatniego uderzenia; zwycięstwo ma pierwszeństwo przed porażką. Retry odtwarza poziom od początku.

Celowanie: raycast z kamery w kierunku dotyku na obszar gry. Wyznacz punkt docelowy na colliderze lub płaszczyźnie w scenie i oblicz wektor początkowej prędkości pocisku z uwzględnieniem grawitacji, z tej samej matematyki rysując guide. Pocisk ma stałą zadaną prędkość dla danego poziomu mocy. Jeżeli punkt jest poza osiągalnym zasięgiem, ogranicz celowanie; nie teleportuj pocisku do celu. Prędkość i masa pocisku są konfigurowalne. Brak ukrytego autoaim korygującego cel gracza w sposób nieprzewidywalny.

### Stany poziomu

`Loading -> Ready -> Aiming -> ShotInFlight -> Resolving -> Ready | Victory | Defeat`

Pauza zatrzymuje fizykę i input; po wznowieniu gra wraca do poprzedniego stanu. Victory i Defeat są terminalne; żaden callback nie może drugi raz nadać nagrody. Amunicję odejmuj wyłącznie w chwili skutecznego utworzenia pocisku. Nie pozwalaj na wielokrotne strzały w jednej klatce. W fazie Resolving czekaj na krótką stabilizację istotnych brył (np. 0,35 s poniżej progów prędkości i obrotu); limit czasu oczekiwania ok. 4 s od zakończenia lotu pocisku. Przed werdyktem zrób końcową aktualizację celów. Jeśli po limicie wciąż zachodzi istotny ruch, przedłuż ocenę stanu maksymalnie o kolejne 2 s; nie zamrażaj obiektów w powietrzu ani nie ogłaszaj porażki podczas widocznego końcowego zawalenia. Obiekty poza granicami areny bezpiecznie usuń po zaliczeniu odpowiednich celów.

### Cele i gwiazdki

Podstawowy cel: usuń określoną liczbę wymaganych przedmiotów z platformy. Każdy obiekt ma identyfikator i flagę `counts_for_goal`. Przedmiot jest usunięty, jeżeli jego stan zniszczenia został potwierdzony albo jego środek masy znajduje się poza obrysem platformy i poniżej jej powierzchni (np. o 0,15 jednostki) przez co najmniej 0,25 s. Nie licz tego samego przedmiotu dwa razy. Fragmenty nie liczą się do wyniku. Przedmiot, który tylko przechylił się lub stoi na innej części wieży, nie jest automatycznie zaliczany.

Późniejsze cele: strącenie wskazanych kolorowych produktów, rozbicie lodu, zachowanie obiektu chronionego, usunięcie wskazanego procentu konstrukcji. Procent liczony z początkowej liczby obiektów kwalifikowanych, z zaokrągleniem wymaganego celu w górę. Poziomy z chronionym obiektem muszą być projektowane i testowane osobno.

Poziom ma limit strzałów i dwa progi efektywności. Po osiągnięciu celu przyznaj 1 gwiazdkę; 2, gdy `shots_used <= two_star_max_shots`; 3, gdy `shots_used <= three_star_max_shots`. Progi wynikają z testów konkretnego układu, a nie pozostałej amunicji. Nie odejmuj zdobytych wcześniej gwiazdek. Wspomagacze strzelające specjalną kulą zużywają jeden strzał; nie są wymagane do ukończenia poziomu. Nie przyznawaj gwiazdek za samą liczbę fragmentów, losowe bonusy czy oglądanie reklam.

## 3. Fizyka i materiały

Jednostki Godot: orientacyjnie metr i kilogram; poniższe wartości są punktami startowymi do playtestów, a nie danymi prawdziwych produktów. Masa referencyjna dla produktów podobnych rozmiarów, platforma ok. 2,2 × 1,6 m, wieża ok. 2,2–3,2 m. Kalibruj masy, prędkość i siłę uderzenia jako całość; przy zmianie skali nie zachowuj ślepo liczb.

| Materiał | Masa startowa | Tarcie | Odbicie | Zachowanie |
|---|---:|---:|---:|---|
| Karton | 0,25 kg | 0,55 | 0,05 | Lekki, przewraca się, wariant wgnieciony |
| Plastikowa butelka | 0,35 kg | 0,35 | 0,25 | Toczy się, może się odkształcić |
| Szklany słoik | 0,7 kg | 0,45 | 0,10 | Pęka przy silnym uderzeniu |
| Metalowa puszka | 0,6 kg | 0,28 | 0,35 | Toczy się i odbija, wariant wgnieciony |
| Lód | 1,2 kg | 0,12 | 0,05 | Śliski, kruszy się po przekroczeniu progu |
| Drewno | 2,2 kg | 0,65 | 0,05 | Ciężkie, stabilizuje konstrukcję |
| Guma | 0,5 kg | 0,40 | 0,70 | Silne odbicie i reakcje łańcuchowe |
| Element specjalny | 0,9 kg | 0,45 | 0,15 | Uruchamia kontrolowany impuls obszarowy |

- Każdy produkt to scena PackedScene ze spójnym pivotem, colliderem, RigidBody3D, profilem materiału, stanem uszkodzenia i efektami.
- Używaj prostych colliderów Box/Capsule/Sphere lub compound; unikaj złożonych mesh colliderów na dużej liczbie dynamicznych obiektów. Obracające się puszki potrzebują odpowiedniego kształtu kolizji, nie wielkiego niewidocznego pudełka.
- Pocisk: startowa masa 0,45 kg, prędkość 12–18 m/s; dostroić po testach. Continuous Dynamic/odpowiedni tryb CCD dla pocisku i szybko poruszających się ciał.
- Fixed timestep 1/60 s jako punkt wyjścia; 6–12 pozycji iteracji solvera zależnie od testów stabilności. Włącz interpolację ważnych brył.
- Pękanie na podstawie impulsu kolizji (impulsu kontaktowego odczytanego w `_integrate_forces(state: PhysicsDirectBodyState3D)` przez `state.get_contact_impulse(i)` po sprawdzeniu zachowania silnika), nie przypadkowego timera. Progi per materiał i wariant scen produktów. Opcjonalnie dwa stany uszkodzeń; unikaj jednoczesnego liczenia wielu kontaktów jako wielokrotnego zniszczenia.
- Destrukcja: przygotowane warianty zniszczone i 3–8 dużych odłamków; drobne odłamki jako lekkie pooled VFX, bez fizyki każdego piksela. Fragmenty wizualne nie wpływają na ekonomię.
- Nie stosuj fałszywej, identycznej animacji zawalenia całej wieży. Reakcja ma wynikać z miejsca trafienia i konstrukcji.
- Losowość kosmetyczna jest dopuszczalna; nie zmieniaj układu, siły i amunicji pod presją porażki. Godot/Jolt nie gwarantuje identycznej symulacji na wszystkich urządzeniach, dlatego nie obiecuj bitowej deterministyczności.
- Przed rozpoczęciem gry każdy layout ma przejść test stabilności bez strzału. Nie zamrażaj docelowych produktów w miejscu niewidocznymi więzami, chyba że dany poziom czytelnie pokazuje np. taśmę lub klamrę.

## 4. Progresja i poziomy

Docelowe światy po 20 poziomów; MVP = 10 ręcznie dopracowanych poziomów na jednym nadmorskim molo, następny milestone = 20. Nie generuj 100 losowych układów w pierwszej wersji.

| Świat | Poziomy | Charakter |
|---|---|---|
| Sunny Boardwalk | 1–20 | Słoneczne molo, park rozrywki, podstawowe materiały |
| Harbor Festival | 21–40 | Port, ciężkie skrzynie, konstrukcje dwusegmentowe |
| Alpine Station | 41–60 | Górska stacja kolejowa, lód i drewno |
| Candy Works | 61–80 | Fabryka słodyczy, lekkie opakowania, przenośniki |
| Rooftop Fair | 81–100 | Kolorowe tarasy, ruchome podstawy |

Plan pierwszych 10 poziomów (robocze limity; wymagana walidacja fizyczna):

| L | Układ / nowa mechanika | Cel | Strzały | 3★ / 2★ |
|---:|---|---|---:|---:|
| 1 | 12 obiektów, łatwe podparcie | Usuń 8 | 6 | 2 / 4 |
| 2 | 14 obiektów, dwie nogi | Usuń 11 | 7 | 3 / 5 |
| 3 | 16 obiektów, puszki na pochyłej podstawie | Usuń 12 | 7 | 3 / 5 |
| 4 | 18 obiektów, ciężki środek | Usuń 14 | 8 | 4 / 6 |
| 5 | 20 obiektów, most z kartonów | Usuń 16 | 8 | 4 / 6 |
| 6 | 20 obiektów, krucha podpora lodowa | Usuń 16 | 9 | 4 / 6 |
| 7 | 22 obiekty, stos z przesunięciem ciężaru | Usuń 18 | 9 | 5 / 7 |
| 8 | 24 obiekty, dwa połączone segmenty | Usuń 20 | 10 | 5 / 8 |
| 9 | 25 obiektów, celowane czerwone słoiki | Usuń 5 oznaczonych | 10 | 5 / 8 |
| 10 | 28 obiektów, wysoka wieża z ciężką podstawą | Usuń 23 | 12 | 6 / 9 |

Każdy poziom ma być możliwy do przejścia bez zakupów, ulepszeń, reklam i boosterów. Sprawdź zwykłym działem bazowym wszystkie poziomy oraz możliwość zdobycia 3 gwiazdek. Zadbaj o co najmniej dwie sensowne strategie w większości układów. Gwiazdki odblokowują wybrane skórki, ale nigdy obowiązkowo kolejną planszę. Następny poziom odblokowuje się po zaliczeniu bieżącego. Światy odblokowują się po ukończeniu poprzedniego.

## 5. Ekonomia: jedna waluta w MVP

### Źródła monet

- Saldo startowe: 250 monet.
- Pierwsze ukończenie poziomu L: `100 + 10 * min(floor((L - 1) / 10), 10)` monet. Przedział 100–200.
- Nowa gwiazdka: 25 monet (różnica między starym najlepszym wynikiem i nowym). Pierwsze ukończenie z 3 gwiazdkami poziomu 1 daje 175 monet.
- Kamień milowy: 150 monet za pierwsze ukończenie każdego poziomu wielokrotności 10.
- Powtórka zaliczonego poziomu: tylko nagroda za nowe gwiazdki, bez powtórnego naliczania nagrody bazowej i kamienia milowego. Nie stosuj nagrody za liczbę fizycznych odłamków ani za nieudaną próbę.
- Brak kosztu wejścia na poziom, energii i ograniczonej liczby żyć. Brak salda ujemnego i wymuszonego wydatku przed możliwością dalszej gry.

Przykład: pierwsze 10 poziomów ze średnio 2,5 gwiazdki = 1000 + 625 + 150 = 1775 zarobionych monet. Z saldem startowym gracz dysponuje 2025 monetami przed wydatkami. Ulepszenie mocy I i II oraz amunicji I kosztują 1350, pozostaje 675 monet. Jest to hipoteza ekonomii startowej, do korekty po playtestach.

### Ulepszenia trwałe

| Ulepszenie | Poziom | Cena | Efekt |
|---|---:|---:|---|
| Moc | I | 300 | mnożnik energii pocisku 1,06 |
| Moc | II | 600 | 1,12 |
| Moc | III | 1000 | 1,18 |
| Moc | IV | 1600 | 1,24 |
| Amunicja | I | 450 | +1 zwykły strzał na poziom |
| Amunicja | II | 1000 | +2 strzały łącznie |

Poziomy zakupów są sekwencyjne. Mnożniki nie sumują się z poprzednimi; stosuje się wartość ostatniego zakupionego poziomu. Przy stałej masie pocisku mnożnik prędkości = pierwiastek z mnożnika energii. Guide musi uwzględniać nową prędkość. Ulepszenia opcjonalne; celność nie powinna być sztucznie zaniżona, by sprzedawać jej poprawę. Szybkość przeładowania nie jest sensownym ulepszeniem w grze, w której czeka się na fizykę, więc nie dodawać jej do MVP.

### Wspomagacze (po podstawowej walidacji)

| Przedmiot | Cena | Działanie |
|---|---:|---|
| Kula ciężka | 100 | Większa masa następnego pocisku, używa 1 strzału |
| Kula rozpryskowa | 150 | Kontrolowany impuls obszarowy po kontakcie, używa 1 strzału |
| Kula sprężysta | 120 | Większe odbicie, używa 1 strzału |
| Skórka armaty | 400–1800 | Wyłącznie wygląd |

Max 1 booster na próbę; wybierany przed strzałem. Odejmij zakupiony booster dopiero przy poprawnym wystrzeleniu, nie przy zaznaczeniu. Retry nie zwraca faktycznie użytego boostera. Zakupione przedmioty są w ekwipunku, nie znikają przy restarcie aplikacji. Wspomagacze nie są potrzebne do zaliczenia poziomów. Nie dodawaj możliwości kupowania bez końca dodatkowych strzałów podczas jednej próby.

### Waluta premium i monetyzacja: dopiero później

Nie implementować w MVP klejnotów, sezonów, lootboxów, subskrypcji ani systemu VIP. Po potwierdzeniu zabawy rozważyć opcjonalne rewarded ads, jednorazowy zakup usunięcia ewentualnych reklam między poziomami i pakiety kosmetyczne. Przykładowa propozycja testowa rewarded ad: +50 monet po poziomie, limit 3 dziennie; nie przeliczać gwiazdek i nie udawać, że reklama jest wymagana. Brak reklam w środku strzelania, brak ukrytych kosztów i sztucznych utrudnień. Ewentualne IAP muszą używać właściwego systemu sklepu, z obsługą zwrotów, idempotencji i przywracania zakupów niekonsumowalnych. Ceny pieniężne, politykę reklam, prywatność i zgodność platformową ustalić w osobnym etapie, nie na podstawie przypadkowych napisów concept artu.

## 6. Art direction — najważniejsza część

Cel: dopracowana stylizowana gra 3D o wyglądzie zabawkowej makiety nadmorskiego molo, inspirowana jakością i kompozycją referencji, z własnymi modelami i identyfikacją. Nie imitować obrazu przez losowe gradienty, nie łączyć realistycznego tła z płaskimi klipartami. Gra ma dobrze wyglądać w realnym buildzie z wielu kątów.

### Środowisko i kompozycja

- Słoneczne, otwarte nadmorskie molo z drewnianą podłogą, kolorowymi budkami, oceanem i odległym diabelskim młynem. Żadnych regałów sklepowych, szklanych kopuł ani układu skopiowanego z pierwotnego zrzutu. Alternatywne światy to port i górska stacja kolejowa (osobne ilustracje). Główna referencja: `01_boardwalk_gameplay.png`.
- Główna wieża zajmuje ok. 55–70% wysokości obszaru gry, zależnie od poziomu. Kamera ustalona z perspektywy armaty, obiekty mają widoczną objętość, czytelne cienie i wyraźne przestrzenie między elementami. W widoku startowym cała wieża i platforma muszą mieścić się na ekranie. Armata w dolnej części ekranu, nie zasłania celów.
- Kamera perspektywiczna, startowo FOV 40–50° w pionie; dopasować do urządzenia. Po wystrzale delikatny recoil, opcjonalny minimalny screen shake, bez gwałtownych zoomów i utraty kontroli.
- Światy różnią się materiałami, ekspozycją i kolorystyką, a nie samą zmianą tła. W każdym zachowaj jedną czytelną arenę i spójne zasady światła.

### Modele i materiały

- Oryginalne, beztekstowe opakowania inspirowane kategoriami rzeczywistych produktów: brązowa szklana butelka coli z czerwonym papierem i niezależną geometrią etykiety, niebieska puszka z abstrakcyjnym motywem błyskawic, niebieskie opakowanie ciemnych ciastek przekładanych kremem, tuba chipsów, karton mleka, dżemy, sok. Żadnych logotypów, nazw marek, charakterystycznych znaków, odwzorowania konturów opakowań ani wzorów znanych etykiet 1:1. Koncepty są inspiracją jakości, nie wzorcem znaków towarowych.
- Własne modele lub legalnie licencjonowane, zweryfikowane assety; przygotować w Blenderze lub równoważnym DCC. Wszystkie modele w jednej skali, z poprawnymi UV, normalami i pivotami.
- Zaokrąglone krawędzie (bevel) dające highlight, delikatna tekstura kartonu, półmatowy plastik, metalowe wieczka, stylizowane szkło. Nie nadawać wszystkim materiałom tego samego połysku. Dla szkła preferować stylizowany opaque/fake glass tam, gdzie przezroczystość powoduje koszt renderingu lub problemy z sortowaniem.
- Produkt zwykle 500–2000 trójkątów, armata 4–10 tys. jako startowy budżet; ostateczne wartości na podstawie profilowania. Współdzielone materiały i atlasy 1K/2K, nie osobna tekstura 4K dla każdego pudełka. Wykorzystać MultiMeshInstance3D i współdzielone materiały tam, gdzie właściwe.
- Zaprojektować najpierw bibliotekę 12–18 produktów: trzy słoiki, trzy puszki, dwa kartony, dwie butelki, blok lodu, skrzynka, piłka itd. Warianty kolorystyczne wspólnej geometrii są dopuszczalne, ale nie zastępują różnorodności sylwetek.
- Armata ma charakterystyczną sylwetkę zabawki, np. turkusowy korpus, koralowe przeguby i kremowe obręcze, szeroka lufa, okrągła mechaniczna podstawa. Recoil, obrót lufy i przeładowanie mają własne krótkie animacje.

### Światło i kolor

- Jedno główne miękkie światło słoneczne, światło otoczenia, wypiekane tekstury oświetlenia statycznej scenerii i prosty ambient dla ruchomych przedmiotów, kontaktowe cienie z sensownym budżetem. Obiekty nie mogą wyglądać, jakby lewitowały nad podstawą.
- Kolory orientacyjne: błękit konstrukcyjny #28A8DF, jasny krem #F5E8D3, zielony #6EAD46, pomarańczowy #F39832, czerwony #E54E42, granat UI #24374D, złoty akcent #F7C34F. Są to wytyczne dla palety, nie obowiązkowy kolor każdego elementu.
- Tło mniej kontrastowe niż cele. Unikać skrajnej saturacji i mocnego bloom na wszystkich krawędziach. Żadnych fioletowych gradientowych paneli, szklistych kart, niepotrzebnych neonów i nadmiaru monet na ekranie.
- VFX: drobny kontaktowy błysk, odpryski, pył kartonowy, odłamki lodu, kilka kropel soku. Nie zakrywać reakcji łańcuchowej wielką eksplozją ani konfetti po każdym trafieniu.
- Dźwięk: różne brzmienia kartonu, szkła, puszki, lodu, drewna; miękki strzał zabawkowy, stłumiony odgłos podłogi, krótka melodia zwycięstwa. Limit jednocześnie odtwarzanych kolizji, by uniknąć kakofonii. Opcje muzyki, SFX i wibracji.

## 7. UX i ekrany

Najważniejsza decyzja: na ekranie gry NIE MA sklepu, mapy, reklam, paneli ulepszeń, kolekcji i kilku konkurujących banerów. Nie kopiować przeładowanych elementów z pierwszych concept artów.

### Gameplay

- Góra: numer poziomu i kompaktowy licznik celu (np. 8/12), mały przycisk pauzy. Waluty niepotrzebne podczas strzelania.
- Środek: realna scena 3D; żadnych stałych nakładek zasłaniających wieżę.
- Dół: licznik amunicji, armata, opcjonalnie 1 przycisk wybranego boostera w późniejszym etapie. Nie dublować obsługi gestem osobnym ogromnym FIRE, jeśli nie jest potrzebny dla dostępności.
- Kombo: krótki, niewielki tekst lub animacja informująca o reakcji łańcuchowej; kombo w MVP nie wpływa na ekonomię. Zniknięcie po ok. 0,6–1,0 s.
- Porażka: czytelne Retry / Mapa. Zwycięstwo: trzy miejsca na gwiazdki, liczba wykorzystanych strzałów, nagroda i przyciski Następny / Powtórz. Bez automatycznego pop-upu sklepu.

### Mapa i warsztat

Mapa: ilustrowana diorama świata lub prosta ścieżka poziomów z czytelnymi stanami completed/current/locked. Główna akcja to Graj. Mały licznik monet, wejście do warsztatu i ustawień. Nie projektować imitacji Candy Crush 1:1.

Warsztat: duży podgląd 3D armaty na stoliku warsztatowym, dwa wiersze ulepszeń (moc, amunicja) i zakładka kosmetyków po ich wdrożeniu. Każde ulepszenie pokazuje wartość przed/po, koszt i stan max. Zakup niemożliwy przy niewystarczającym saldzie; wyraźny komunikat, brak wymuszania zakupu waluty.

Wspólne zasady: jedna rodzina fontów z poprawnymi polskimi znakami, ręcznie zaprojektowane ikony, subtelne obramowania, naturalne mikroanimacje, jednolite cienie. Duże obszary dotyku (orientacyjnie 48dp), obsługa safe area, kontrast, oznaczenia kształtem/ikoną niezależne od samego koloru. Lokalizacja PL i EN przez klucze, nie tekst wklejony w tekstury UI. Bez zbędnych emotikonów, losowych ilustracji, dwudziestu kart i nagłówków, które mają imitować premium. Wersja startowa ma być estetycznie spójna także na ekranie pauzy i błędów.

## 8. Architektura implementacji

Sceny Godot: `Bootstrap.tscn`, `MainMenu.tscn` (mapa + warsztat), `Gameplay.tscn`. Autoload wyłącznie dla trwałego zapisu, audio i ustawień; runtime poziomu lokalny dla sceny. Środowisko świata jako instancjonowalna scena PackedScene. `Gameplay` nie zależy od istnienia UI sklepu. Dane poziomów, profili produktów, pocisków i ekonomii oddzielone od kodu. Używaj Resource lub walidowanego JSON jako konfiguracji i zwykłych struktur runtime dla zapisu.

Moduły:
- `GameFlow`: automat stanów, pauza i zakończenie próby.
- `LevelDefinition`, `LevelLoader`, `TowerBuilder`: jawne ręcznie przygotowane pozycje/rotacje, walidacja konfiguracji; layout nie może się sam zmienić między próbami.
- `AimController`, `CannonController`, `ProjectileFactory`: input, obliczanie trajektorii, faktyczny strzał.
- `ProductBody`, `MaterialProfile`, `DamageReceiver`, `DestructionService`: RigidBody3D, uszkodzenia, wizualne fragmenty i powiadomienia.
- `GoalTracker`, `StarEvaluator`: zbiór unikatowych ID obiektów, stan ukończenia, progi gwiazdek.
- `EconomyService`, `ProgressionService`, `InventoryService`: naliczanie, wydawanie i zapis; logika niezależna od HUD.
- `SaveRepository`: wersjonowany JSON, walidacja danych, zapis atomowy (plik tymczasowy + zastąpienie, backup), obsługa migracji i nieczytelnego zapisu. Dane lokalne nie są zabezpieczeniem ekonomii online; jeśli pojawią się zakupy/synchronizacja, zaprojektować stosowne dodatkowe mechanizmy.
- `AudioService`, `VFXPool`, `SettingsService`, `LocalizationService`.

Dane startowe mają jednolity format snake_case: `03_DATA/products.json`, `level_01.json`, `level_plan.json`, `economy.json`, `worlds.json`, `save_example.json`. Współrzędne obiektów w `level_01.json` są geometrycznym szkicem 12 produktów; poziomy 2–10 mają plany, a nie gotowe układy. Należy zweryfikować stabilność i ręcznie przygotować pozostałe poziomy. Katalog produktów zawiera wymiary, masę, typ collidera oraz ścieżki modeli GLB. `04_GODOT_STARTER` jest nieuruchamianym tutaj szkicem jednego poziomu, a nie kompletną grą.

Format zapisu gracza znajduje się w `03_DATA/save_example.json`.

Dane ukończenia poziomu zawierają `best_stars` i `completed`, a transakcja nagrody zapisuje postęp oraz saldo razem. Dodatkowe identyfikatory transakcji, jeśli w przyszłości wystąpią operacje asynchroniczne/zakupy. Idempotencja przy wielokrotnym callbacku Victory, zakaz wydawania ujemnej kwoty, zakup tylko do limitu i tylko przy wystarczających środkach. W przypadku awarii przed zapisaniem transakcji powtórzenie poziomu jest dozwolone; po zapisaniu nagroda nie może zostać przyznana ponownie.

## 9. Wydajność i testy

- Cel: 60 FPS na telefonie Android średniej klasy (profil referencyjny ok. 2022 r., wybrać konkretne urządzenie do benchmarku), opcjonalny profil 30 FPS. Nie ogłaszać osiągniętego FPS przed pomiarem realnego builda.
- Budżet początkowy: do 60–80 istotnych aktywnych RigidBody3D i ograniczona liczba odłamków fizycznych. Nie dopuścić do kumulacji tysięcy fragmentów na podłodze. Pooling pocisków/VFX i fragmentów z pełnym resetem stanu; nie alokować w każdej klatce.
- Oświetlenie statyczne i umiarkowana liczba draw calls. Profilować CPU/GPU/GC, pamięć, temperaturę i baterię podczas kilku minut gry, nie tylko pustej sceny. Quality settings: cienie, MSAA/render scale, VFX, bez zmiany trudności fizyki.
- Testy jednostkowe: progi gwiazdek, ekonomia, zakup, brak duplikacji nagrody, odblokowania, migracja, błędne dane poziomu. Testy uruchomieniowe: pocisk trafia we wskazany cel, klik UI nie strzela, limit amunicji, ostatni strzał może wygrać, pause/resume, retry, pojedyncze zaliczenie przedmiotu, poprawne wczytanie zapisu po restarcie.
- Testy wizualne: 9:16, 19.5:9, tablet, PL/EN, długie napisy, safe area. Porównuj prawdziwe screenshoty builda z art direction; nie przedstawiaj wygenerowanego concept artu jako screenshotu implementacji.
- Pomiar fizyki: każdy poziom stabilny bez strzału przez co najmniej 3 s po inicjalizacji; każda plansza przechodzona armatą bazową; sprawdzić progi 3 gwiazdek na urządzeniach, nie tylko w edytorze. Playtest z graczami: przyczyny porażek, czytelność celu, liczba retry, czas poziomu, uczciwość ekonomii.
- Telemetria po MVP (opcjonalnie i zgodnie z prywatnością): level_start, level_end, shots_used, retry, time_to_complete, economy_source/sink, bez niepotrzebnych danych osobowych. Bez śledzenia i SDK reklamowego w offline MVP.

## 10. Plan wykonania dla modelu programistycznego

### Milestone A — fizyka i jedna scena

Zaimplementuj wejście, celowanie, armatę, balistykę, trzy różne materiały, jedną stabilną wieżę i reakcję łańcuchową. Zbuduj prostą grywalną scenę z poprawną kamerą oraz limitem strzałów. Wolno użyć placeholderów wyłącznie na tym etapie. Przed przejściem dalej wykonaj rzeczywisty test.

### Milestone B — vertical slice o jakości docelowej

Przygotuj jedną kompletną scenerię nadmorskiego molo, 12–18 oryginalnych modeli produktów, dopracowaną armatę, oświetlenie, efekty i dźwięk. Jeden poziom ma wyglądać i działać jak produkt, nie prototyp. Pokaż rzeczywiste zrzuty z gry: przed strzałem, podczas kolizji, po zawaleniu. Jeśli assety nie są dostępne, jasno wskaż braki i zadania artystyczne; nie twierdź, że prostokąt z teksturą jest finalnym assetem.

### Milestone C — 10 poziomów, progres i ekonomia

Ręcznie przygotuj poziomy, dodaj edytor/layout tool, HUD, ekran wyniku, mapę, warsztat, lokalny zapis, monety, dwa rodzaje ulepszeń, ustawienia i lokalizację. Doprowadź wszystkie poziomy do stabilności oraz wykonaj testy transakcji i zapisu.

### Milestone D — test i wydanie Android

Zbuduj APK/AAB odpowiednio do etapu, przetestuj na urządzeniu, popraw dotyk, skalowanie, FPS, błędy progresu i warunki zakończenia poziomu. Dostarcz instrukcję uruchomienia i listę użytych assetów wraz z licencjami.

### Dopiero po udanej wersji podstawowej

Nowe światy, boostery, kolekcja skórek, wyzwania dzienne, opcjonalna monetyzacja. Każda funkcja ma wynikać z realnej potrzeby gracza. Brak sezonów, leaderboardów, multiplayera, cloud save, rozbudowanego backendu, płatności, reklam i kont w początkowym MVP.

## 11. Kryteria akceptacji (Definition of Done dla MVP)

- [ ] Android build działa, 10 poziomów można przejść od startu do końca offline.
- [ ] Celowanie i fizyczne uderzenie są zgodne; różne materiały zachowują się zauważalnie inaczej.
- [ ] Wszystkie wieże pozostają stabilne bez interakcji; bazowa armata wystarcza do przejścia i 3 gwiazdek.
- [ ] Zwycięstwo, porażka, retry i pauza nie mają wyścigów stanów; ostatni strzał może wygrać.
- [ ] Nagrody i zakupy są idempotentne; saldo, gwiazdki i odblokowania przetrwają restart.
- [ ] HUD nie zasłania celu; żaden dotyk UI nie wystrzeliwuje pocisku.
- [ ] W docelowej scenie nie ma niezamierzonych placeholderów, losowych gradientów, pseudo-tekstu, mieszanych stylów ikon, przypadkowych materiałów ani wygenerowanego obrazu jako tła udającego 3D.
- [ ] Oryginalne/zweryfikowane modele i licencje assetów, spójne światło, cienie, tekstury i dźwięk.
- [ ] Rzeczywiste screenshoty builda i wyniki profilowania na wybranym urządzeniu, bez deklarowania nieprzeprowadzonych testów.

## 12. Polecenie startowe dla modelu wykonującego

Przyjmij ten GDD jako specyfikację. Najpierw sprawdź repozytorium i środowisko, ustal wersję silnika i zaproponuj minimalną architekturę zgodną z nim. Nie buduj wszystkich funkcji jednocześnie. Sprawdź starter i rozpocznij od Milestone A, następnie doprowadź jeden poziom do jakości artystycznej Milestone B. Po każdym etapie uruchom testy, podaj rzeczywiste wyniki i nie ukrywaj brakujących assetów. Jeśli nie możesz uruchomić Godot lub wygenerować/pozyskać spójnych modeli, przygotuj możliwy do zastosowania kod i listę blokad, bez udawania działającego produktu. Priorytet: jakość fizyki, czytelność, piękna oprawa 3D, a dopiero potem dodatkowe funkcje ekonomii. Nie zastępuj prawdziwej gry statycznymi obrazami, przeładowanymi dashboardami, kartami z gradientami lub przypadkowymi procedurami. Przy konfliktach danych stosuj ten dokument, a nie liczby z concept artów.
