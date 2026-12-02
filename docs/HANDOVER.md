# Snack Smash — handover (2026-11-30)

Status of the project at hand-over to a new machine/session, how it is organised, how to set up a new
environment, and what to do next. Written by the lead session that coordinated the agents.

The repository is `https://github.com/woogitsu-design-system/Smash.git`. The default and integration branch is `main`.
Historical PR links refer to the original repository, where `ccr-a943878f-tivv81` was merged into `main` through PRs #1–#9 and later.

## 0. Przekazanie projektu do nowej sesji Codex — 30.11.2026

**Domyślna gałąź i baza PR-ów to `main`.** Polecenie klonowania znajduje się w §4. Gotowy prompt dla nowej sesji jest w [docs/CODEX_START.md](CODEX_START.md).

| Część | Co można uruchomić | Dowód lub instrukcja |
|---|---|---|
| Kampania | 150 poziomów na ośmiu stronach mapy. „Druga zmiana” zajmuje poziomy 121–140 w istniejącej scenerii Fabryki Słodyczy. Zapis po ukończeniu 120 wznawia grę na 121, po 125 na 126, po 130 na 131, a po 135 na 136. Closing Bell zamyka Drugą Zmianę. Ukończenie 140 otwiera Alpine Trials, poziomy 141–150 w istniejącej scenerii Alpine. Zapis po ukończeniu 145 wznawia grę na 146. | [Alpine Trials 146–150](verification/alpine_trials_campaign_146_150.md) · [Alpine Trials 141–145](verification/alpine_trials_campaign_141_145.md) · [Poziomy 121–125](verification/candy_second_shift.md) · [Poziomy 126–130](verification/candy_second_shift_126_130.md) · [Poziomy 131–135](verification/candy_second_shift_131_135.md) · [Poziomy 136–140 i powtórki](verification/candy_second_shift_136_140.md) |
| Generator v0 | 20 odtwarzalnych plansz laboratoryjnych Alpine, ID 9100–9119. Generator zapisuje receptury, a benchmark mierzy osiem filtrów. | [PR #16](https://github.com/woogitsugames/Snack-smash/pull/16), [komendy](../tools/gameplay/gen/README.md), [wyniki 20 plansz](verification/generator_v0.md) |
| Obrotnica | Poziom laboratoryjny 9200 sprawdza skoki o 45° i 90°, w tym pauzę w połowie ruchu. Celowanie wraca po zakończeniu ruchu, a migawka solwera zachowuje krok obrotu. | [PR #18](https://github.com/woogitsugames/Snack-smash/pull/18), [test i instrukcja laboratoryjna](agents/turntable_lab.md), [obrót po strzale](screenshots/cannon/turntable_lab_9200.jpg) · [Znacznik ochrony podczas obrotu](verification/alpine_9200_rotating_protection_hud.md) |
| Atlas produktów | Generator potrafi rozmieścić kolejne produkty na następnej stronie. Test przekracza granicę pojemności i sprawdza wygląd produktu. | [PR #17](https://github.com/woogitsugames/Snack-smash/pull/17), [opis atlasu](agents/products.md), [render testowy](screenshots/products/atlas_page_2_fixture.png) |

**Alpine Trials 141–145.** Ósma strona mapy używa istniejącej scenerii Alpine. W obu trybach trzy gwiazdki dały odsłonięcie słoika na 141, wybór jednego z dwóch słoików na 142, procentowy cel na 143 i lodowa podpora na 144. Obrotowa 145 dała trzy gwiazdki w czterech strzałach w Full i pięciu w Lite. Zintegrowana powtórka dała 145 zwycięstw po trzy gwiazdki w Lite. Stary zapis z ukończonym 140 otworzył 141 przez przycisk Play. [Zintegrowane testy kampanii i mapy](verification/alpine_trials_campaign_141_145.md). [141](verification/alpine_prototype_141.md) · [142](verification/alpine_prototype_142.md) · [143](verification/alpine_prototype_143.md) · [144](verification/alpine_prototype_144.md) · [145](verification/alpine_prototype_145.md)

**Alpine Trials 146–150.** Clear Corner chroni słoik. Side Lanes prowadzi po wspólnym otwarciu do dwóch zakończeń. Bottle Before Box daje różne wyniki pierwszego strzału. Quarter-turn Shield wymaga ponownego wycelowania po obrocie. Bottle Terraces kończy odcinek celem pięciu butelek i trójstrzałowymi rozwiązaniami. [Powtórki kampanii i zachowanie zapisu 145](verification/alpine_trials_campaign_146_150.md) · [Pomiary porównawcze](verification/alpine_146_150_branches.md)

**Różnorodność Drugiej Zmiany 121–140.** Najbliższe układy są na 136–138. Powtórki prowadzą przez inne miejsca, a warunki celu obejmują dowolny wybór próbek, pełne czyszczenie planszy i ochronę złotej próbki. Po przesunięciu słoika 137 nowa trasa lite daje trzy gwiazdki po trzech strzałach. [Porównanie rozdziału i odtworzenie danych](verification/candy_second_shift_variety.md)

**Kolejność strzałów na Jar Rack 128.** Obie kolejności tych samych strzałów dały trzy gwiazdki. Wysokie celowanie na otwarciu zaliczyło dwa słoiki, a niskie jeden. W obu trasach ocalał p03. [Dokładne celowania, kontakty i maski zaliczeń](verification/candy_second_shift_126_130.md#jar-rack-128-shot-order)

**Przesunięcia celowań na poziomach 137–140.** Wszystkie cztery trasy kontrolne ponownie dały trzy gwiazdki. Po przesunięciu każdego celowania o 30 mm w jednym z czterech kierunków trzy gwiazdki padły w 10 z 16 prób. Na 137 wygrały oba przesunięcia w osi X. Na 138 i 139 wygrały wszystkie cztery, a chroniona próbka p03 na 138 pozostała w grze w każdej próbie. Na 140 cztery próby zakończyły ustaloną trasę z 12, 9, 11 i 11 zaliczeniami wobec wymaganych 14. Plansza była gotowa na kolejny strzał i w każdej z tych prób pozostało siedem kul. [Dokładne powtórki i surowe wyniki](verification/candy_137_140_fixed_directions.md) Osobna próba przeniosła zapisaną trasę lite 140 do pełnej sceny i ponownie dała trzy gwiazdki po pięciu strzałach. Przesunięcia tej drugiej trasy w osi X zakończyły się z 10 i 11 zaliczeniami oraz siedmioma kulami. [Druga trasa i porównanie](verification/candy_140_full_route_transfer.md) Na Closing Bell powtórzono najlepszą z przesuniętych tras: po pięciu strzałach dała ponownie 12 z 14 zaliczeń. Ograniczone wyszukiwanie znalazło szósty strzał zaliczający p02. Siódmy nie dodał zaliczenia, a plansza wróciła do gotowości z wynikiem 13. W tej gałęzi wyszukiwania nie znaleziono zakończenia na trzy gwiazdki w limicie siedmiu strzałów. [Próba dokończenia trasy i surowy zapis](verification/candy_137_140_fixed_directions.md#closing-bell-recovery-from-the-original-30-mm-x-route) Drugi w rankingu cel szóstego strzału również zaliczył p02 i odtworzył ten sam zestaw 13 zaliczeń. Próba wymagała zaliczenia p09 lub p10, aby przejść do siódmego strzału, więc zakończyła się po sześciu. [Powtórka drugiego celowania i zapis](verification/candy_137_140_fixed_directions.md#runner-up-sixth-aim)

**Znacznik wyboru na mapie.** Na renderze „Drugiej zmiany” panel statystyk zasłaniał piłkę wyboru 139 przez wszystkie 64 obserwowane klatki. Poprawka umieszcza piłkę obok wybranego poziomu, gdy zakres animacji przecina panel. Powtórny render pokazał pełną piłkę i co najmniej 8,001 piksela logicznego odstępu od panelu. Wszystkie 157 testów menu przeszło, w tym wybór 139 i animacja przy 137–140. [Porównanie i pełne klatki Mobile](verification/candy_second_shift_map_marker.md)

**Drugie dotknięcie na HUD.** Przycisk Pauzy przejmował dotknięcie drugiego palca, a celowanie pozostawało aktywne. Po poprawce dotknięcie anuluje celowanie, a obie kolejności puszczania palców zachowują amunicję. Przeszło 115 kontroli w Godot na Linuksie. Przed aktualizacją hashy odtworzono wszystkie 140 zapisanych tras lite z użyciem 709 celowań. Każda dała trzy gwiazdki. [Test HUD i powtórki kampanii](agents/turntable_lab.md#second-touch-on-the-hud)

**Pierwsze strzały na prototypach 9221–9225.** Osobne próby sprawdzają szynę, pary produktów, cele na różnych wysokościach, chroniony słoik i lodową osłonę. Na 9221 wspólne otwarcie wzdłuż szyny prowadzi do dwóch wygranych tras na trzy gwiazdki w dwóch strzałach. Oba zestawy zaliczeń powtórzyły się w Lite. Odwrócenie kolejności strzału na lewą stronę i wzdłuż szyny też dało trzy gwiazdki, z tym samym końcowym zestawem celów. Na 9223 oba strzały zaliczyły wyłącznie swój cel. Obie trasy dały po trzy gwiazdki w pięciu strzałach w pełnej scenie i w Lite. Pozostawiły inne słoiki na półce. Na 9224 dwa otwierające strzały dały trzy gwiazdki z zachowaniem słoika. Na 9225 pierwszy strzał usunął lodową osłonę i odsłonił cel w tym samym punkcie ekranu. Drugi strzał dał łącznie 3 z 6 zaliczeń. Trasa od krawędzi też osiągnęła 3 z 6 w dwóch strzałach, z innym zestawem celów. Drugi strzał przekroczył ustaloną liczbę jednego nowego zaliczenia, więc próbę zatrzymano. Czterostrzałowa trasa przez osłonę i tylny cel dała trzy gwiazdki w pełnej scenie i w Lite. Obie próby zaliczyły te same cele i oszczędziły te same dwa produkty. [Wyniki, odrzucenia i surowe zapisy](verification/lab_openings_9221_9225.md)

**Wybór po obrocie i ochrona.** Na 9228 po wspólnym otwarciu i obrocie o 45° dwa celowania zaliczyły inne pary. Obie próby doszły do 3 z 6 i zachowały przeciwną parę. Na 9229 po przesunięciu dwóch makaroników te same dwa strzały doprowadziły do dokładnie 4 z 6. Obie dwustrzałowe odnogi 9228 powtórzyły się w Lite. Osobną próbę dokończenia w pełnej scenie zatrzymano po trzecim strzale, gdy jeden z produktów przekroczył ustalony limit przemieszczenia przy obrocie. Na 9229 od identycznego stanu 4/6 bezpieczny strzał dał trzy gwiazdki i zachował słoik. Strzał od środka zakończył się utratą słoika i porażką przy 5/6. Po cofnięciu p06 o 230 mm na 9240 oba wyniki się powtórzyły. W ryzykownej trasie p06 pozostał na blacie bez zaliczenia i osiadł około 267 mm od punktu startu zamiast 677 mm. Lite powtórzył oba wyniki i zestawy zaliczeń. [Pomiary i surowe zapisy](verification/lab_turn_and_protection_9228_9229.md)

**Ciężka kula i wspólne otwarcie.** Na 9230 ciężka kula zniszczyła skrzynię i zużyła ładunek. Zwykła kula w tym samym punkcie tylko ją uszkodziła. Strzał w przednią puszkę zaliczył dwa cele i zachował ładunek. Obie trasy potem dały po trzy gwiazdki w trzech strzałach. Pierwsza zostawiła puszkę, druga skrzynię i niewykorzystaną ciężką kulę. Lite powtórzył oba wyniki, zestawy zaliczeń i zapisany stan ciężkiej kuli. Na 9232 dwa strzały zamknęły środkową grupę przy 3 z 6 zaliczeń. Obie boczne grupy pozostały całe. Od tego wspólnego otwarcia lewa i prawa trasa dały po trzy gwiazdki w czterech strzałach. Każda zachowała całą przeciwną grupę. Lite powtórzył oba wyniki i zachował te same całe grupy. [Pomiary i zapisy prób](verification/lab_openings_9230_9232.md)

**Odbicie i ochrona na 9233.** Dwa identyczne celowania miały ten sam pierwszy kontakt z metalową przegrodą. Zwykła kula dała trzy gwiazdki z zachowanym słoikiem. Odbijająca się kula strąciła chroniony słoik i przegrała przy spełnionym progu oraz sześciu pozostałych strzałach. [Pomiary i zapis obu prób](verification/lab_shallow_bank_9233.md)

**Osłona 9234.** Ten sam strzał w tylny cel zgłosił najpierw przednią butelkę. Po osobnym strzale usuwającym osłonę zgłosił tylny słoik. Trasa dała trzy gwiazdki w dwóch strzałach. Lite powtórzył celowania, kontakty, zaliczenia i wynik. Kadry Mobile na Linuksie pokazują słoik przed rozbiciem butelki i po odsłonięciu. [Pomiary, próby i kadry](verification/lab_screen_and_gap_9234.md)

**Czytelność 9235.** Po przesunięciu tylnego pudełka o 80 mm w bok dwa oryginalne strzały powtórzyły wspólne otwarcie przy 3 z 6 zaliczeń. Obie boczne grupy pozostały całe. Potem lewa i prawa trasa powtórzyły po trzy gwiazdki w czterech strzałach w Full i Lite. Każda zachowała całą przeciwną grupę. Kadr renderera Mobile na Linuksie pokazuje więcej pokrywki i prawego brzegu pudełka. [Kadry, pomiary i zapisy prób](verification/lab_shared_islands_9235.md)

**Bezpunktowe przygotowanie.** Na 9238 przeszkoda wypadła poza blat, a strzał kontrolny pośrednio zaliczył tylny cel. Na 9239 skrzynia pozostała na stole, a kontrola zakończyła się przy jednym zaliczeniu. Skrzynia osiadła 77 mm od pozycji sprzed strzału, poniżej ustalonego progu 150 mm. Próba zatrzymała się przed pomiarem odsłonięcia i końcowym strzałem. W osobnym modelu wszystkie pięć promieni nadal trafiało w skrzynię przy zarejestrowanym położeniu. Na 9241 nowe celowanie odwróciło składową ruchu w osi X. Skrzynia osiadła 92 mm od pozycji startowej, a model nadal wskazał ją na wszystkich pięciu promieniach. [Odrzucenia, surowe pomiary i model](verification/lab_zero_credit_preparation.md)

**Osłona 9243 bez punktu.** Przednia butelka p01 przestała liczyć się do celu. Jeden przebieg najpierw usunął ją bez punktu, potem zaliczył odsłonięty słoik i boczną puszkę. Przebieg 0 → 1 → 2 dał dwie gwiazdki w trzech strzałach. [Kontrola, pełny zapis strzałów i ponowny odczyt](verification/lab_zero_credit_preparation_9243.md)

**Ochrona na Clear Corner 9244.** Dwa celowania w to samo pudełko dały po jednym zaliczeniu. Strzał z lewej wyżej zostawił słoik w grze, ale przesunął go o 191,4 mm i zamknął zaplanowany drugi strzał. Strzał z prawej niżej zniszczył chroniony słoik i zakończył się porażką przy 1 z 2 zaliczeń. [Pełna scena Linuksa i surowy zapis](verification/lab_clear_corner_9244.md)

**Czas użycia ciężkiej kuli na Crate Last 9245.** Obie trasy lite zaliczyły wszystkie sześć celów w czterech strzałach i dostały dwie gwiazdki. Użycie ciężkiej kuli na początku zostawiło na koniec puszkę, a użycie jej w czwartym strzale zostawiło do tego strzału skrzynię. Każda próba zużyła jedną z posiadanych kul ciężkich. [Powtórki lite i zapis użycia](verification/lab_crate_last_9245.md)

**Dokończenie prób 9104, 9244 i 9245.** Na 9104 bezpunktowe otwarcie odsunęło kostkę z toru. Następny strzał zaliczył dwa cele. Na świeżej planszy to samo drugie celowanie pokazało kostkę jako pierwszy kontakt w próbie toru, więc strzał wstrzymano. Na 9244 dwa zwykłe strzały dały trzy gwiazdki, a przesunięty wcześniej słoik pozostał cały. Na 9245 zwykła kula na tych samych współrzędnych co ostatnia ciężka uszkodziła skrzynię i zostawiła 5/6. [9104](verification/alpine_seed_140.md#same-word-access-after-the-apron-intercept) · [9244](verification/lab_clear_corner_9244.md#finish-from-the-shifted-jar-pose) · [9245](verification/lab_crate_last_9245.md#normal-control-at-the-late-heavy-aim)

**Widoczność i tor kuli w generatorze Spread.** W modelu 180 plansz z ziaren 141–149 pięć promieni wskazało cel dla 1 654 środków produktów. W 252 przypadkach oba modele kuli wskazały wcześniejszy kontakt z innym produktem albo podłożem. To pomiar statyczny nominalnych celowań, z zachowanymi osobno wynikami filtrów generatora. [Dane wejściowe, liczniki i reprodukcja](verification/spread_141_149_access.md)

**Pierwsze sito następnej piątki Alpine.** Pięć nieindeksowanych układów przeszło oba okna stabilności. Solwer w Lite i pełnej scenie bez HUD znalazł na każdej planszy dwustrzałową trasę na trzy gwiazdki. Kolejne próby sprawdzają ustawione rozgałęzienia i tempo przed doborem plansz do kampanii. [Źródło, układy i dokładne celowania](verification/alpine_146_150_screen.md)

**Pomiary kolejnej piątki Alpine.** Porównanie 9244 i 9246 pokazało, że przesunięcie chronionego słoika o 20 cm zmniejszyło jego ruch w otwarciu z 194,7 do 3,84 mm. Na 9262 dwa otwarcia w pełnej scenie dały 1/4 oraz 2/4 i różne zaliczone cele. Na 9267 piąta butelka zostawiła wcześniejszą trasę przy 4/5. Nowe trasy dały trzy gwiazdki w trzech strzałach w obu trybach. Na 9263 dwa otwarcia dały 2/3 po obrocie i zachowały słoik. Warunek jednego zaliczenia zatrzymał dalszą próbę. [Pomiary i dokładne zapisy](verification/alpine_146_150_branches.md)

**Weryfikacja historyczna.** Po dodaniu obrotnicy ponownie odtworzono wszystkie 100 dotychczasowych tras. Ich nowe hashe zapisano dopiero po 100 zwycięstwach na trzy gwiazdki. Lokalnie przeszło 16 zestawów testów. PR-y #15–#18 przeszły testy GitHuba i eksport Androida.

**Weryfikacja przed rozdziałem „Powrót w Alpy”.** Wszystkie 100 zapisanych tras kampanii ponownie dało trzy gwiazdki. W pełnej scenie odtworzono także 31 zwycięskich tras referencyjnych (20 w Rooftop Fair i 11 na planszach laboratoryjnych Alpine). Test obrotnicy w pełnej scenie potwierdził pauzę i wznowienie przy skokach o 45° i 90°. Na 11 zaakceptowanych planszach Alpine żaden ze sprawdzonych pierwszych strzałów nie przekroczył progu 65% celu stosowanego w filtrze 5. W osobnej próbie dla ziarna 2026 standardowy profil wykazał 4/7, a strzał z nowo uruchomionej sceny usunął 5/7. Ta plansza już wcześniej odpadła na filtrze 6. [Przebieg kaskady](verification/generator_first_shot.md) · [Porównanie pierwszych strzałów](verification/generator_first_shot_sweep.md)

**Obrót na planszy 104/9113.** W pełnej scenie zapisane pięć strzałów dało trzy gwiazdki na nieruchomym stole, a po włączeniu obrotu o 45° usunęło 10 z 16 wymaganych produktów. Osobne wyszukiwanie na obracanym stole znalazło inną trasę. Jej dokładna czterostrzałowa powtórka dała trzy gwiazdki. [Porównanie i dowody](verification/alpine_104_9113_step_turn.md)

**Rooftop Fair.** Zapisane rozwiązania lite wymagają kolejno 5, 5, 5, 5, 6, 6, 6, 7, 7, 8 oraz 6, 6, 7, 8, 8, 8, 8, 9, 10, 10 strzałów. W pełnej scenie początek wymagał 6 strzałów, poziom 90 wymagał 9, a finał 11. Celem finału jest 26 z 27 przedmiotów. To wyniki konkretnych tras. Inne punkty trafienia mogą dać krótsze zwycięstwo. Zapisano próby z odchyleniem celowania oraz trasy dla pełnej sceny. [Weryfikacja Rooftop Fair](verification/rooftop.md)

**Generator v0.** Dla ziarna 41 powstały 2282 propozycje. Do testów fizycznych zakwalifikowano 20 plansz. Cztery przeszły wszystkie osiem filtrów i powtórkę na trzy gwiazdki. Trzy odpadły na stabilności, sześć przez zbyt łatwy pierwszy strzał, siedem przez niedopasowanie krzywej trudności. Opcjonalny wariant `--grammar spread` zmienia rozmieszczenie celów w siedmiu z tych plansz. Domyślny generator v0 nadal odtwarza oryginalny zestaw. [Porównanie dla tego samego ziarna](verification/generator_spread.md)

**Kalibracja celu.** Przeliczenie 45 odrzuceń filtrów 5 i 6 z sześciu archiwalnych grup objęło 35 różnych plansz. Dla każdej benchmark wyliczył próg równy liczbie produktów zaliczanych do celu pomniejszonej o jeden. Raport zawiera profile usunięć i skrypt do przeliczenia progów bez uruchamiania Godota. [Analiza limitów celu](verification/generator_goal_limits.md)

**Próba po F6.** Dwie wcześniej niemierzone plansze Alpine osiągnęły cel profilu przed zamierzonym oknem. W osobnej próbie obie dały trzy gwiazdki w pełnej scenie. Pierwsza trasa była za krótka, a druga zmieściła się w oknie i miała dwa kolejne strzały bez postępu. Wynik według uzgodnionych warunków próby to 0 z 2. [Wyniki i dokładne trasy](verification/alpine_heldout_f6_shadow.md)

**Pełny rozdział dla nowego ziarna.** Dla ziarna 104 obie gramatyki zakwalifikowały te same 5 z 20 plansz. `spread` wykonał 327 dodatkowych prób i zmienił cztery plansze. Z pięciu różnych zwycięskich tras lite jedna dała trzy gwiazdki również w pełnej scenie przy tych samych punktach celowania. Dla pozostałych czterech znaleziono osobne trasy. Wszystkie pięć plansz ma potwierdzoną wygraną na trzy gwiazdki w pełnej scenie. [Wyniki wszystkich 40 pomiarów](verification/generator_seed104.md) · [Trasy i instrukcja powtórki](verification/generator_seed104_full.md)

**Przesunięcie jednego celu.** Na wybranej przed symulacją planszy 9103 z ziarna 105 zwykły wariant `spread` odpadł na filtrze 6. Po przesunięciu jednego produktu plansza przeszła osiem filtrów. Profil po raz pierwszy osiągnął cel w czwartym strzale, ale solwer znalazł dwustrzałowe zwycięstwo w lite. Te same dwa strzały w pełnej scenie usunęły 8 z 10 wymaganych produktów. To pomiar jednej pary plansz. [Wyniki i polecenia odtworzenia](verification/alpine_relocation_105.md)

**Trzy kolejne pary.** Dla ziaren 106–108 zwykły `spread` zakwalifikował 1 z 3 badanych plansz, a relokacja 2 z 3. Na 106 profil i zwycięska trasa lite osiągnęły cel po czterech strzałach. Na 107 relokacja pozwoliła przejść filtr pierwszego strzału, a cel wciąż padł przed dopuszczalnym oknem. Na 108 wszystkie 365 prób przesunięcia odpadło, więc oba pomiary użyły identycznej planszy. [Porównanie i odtworzenia](verification/alpine_relocation_heldout.md)

**Budżet relokacji.** Na trzech planszach wybranych przed pomiarem dla ziaren 109–111 kontrola i limit sześciu prób zakwalifikowały 2 z 3, a limit 24 i pełne wyszukiwanie 3 z 3. Limit 24 dał te same pliki co pełne wyszukiwanie w dwóch parach i wykonał dziewięć prób mniej. Każdą odrębną planszę zmierzono raz. [Wyniki, pliki i polecenia odtworzenia](verification/alpine_relocation_budget.md)

**Stałe trzy strzały na 110/9111.** Po przesunięciu tylko p06 te same celowania dały 7 z 9 zaliczeń zamiast zwycięstwa na trzy gwiazdki. Pierwsze kontakty nadal raportowały p01, p12 i p06. Zmieniła się kolejność zaliczeń i poza p06 w końcowym wyniku zabrakło p02. Osobny profil przesuniętej planszy znalazł własną czterostrzałową trasę, która przeszła F5 i F6. Przy zapisanym celu te cztery strzały dały trzy gwiazdki w Lite i 8 z 9 zaliczeń w pełnej scenie. Po tych samych czterech strzałach w pełnej scenie osobne piąte strzały zaliczyły p24 albo p04. Obie trasy dały trzy gwiazdki i zachowały po siedem strzałów. [Dokładne celowania, porównanie i zapisy prób](verification/alpine_110_9111_p06_fixed_pair.md)

**Limit 24 na sześciu kolejnych ziarnach.** W porównaniu 112–117 limit dał identyczną decyzję o zaliczeniu jak pełne wyszukiwanie na każdej z sześciu wybranych plansz. Wykonał 103 zamiast 869 prób relokacji i 47 zamiast 638 pełnych obliczeń układu. Jedyną różnicą w planszach było ziarno 113. Pełne wyszukiwanie znalazło pozycję w 28. próbie, co przesunęło odrzucenie z filtru 5 do filtru 6. [Pomiary i polecenia odtworzenia](verification/alpine_relocation_cap24.md) W pełnej scenie na trzech gwiazdkach potwierdzono wszystkie pięć różnych plansz, które zaliczyły benchmark lite. Na jednej zadziałała zapisana trasa lite. Dla czterech pozostałych znaleziono i zweryfikowano osobne trasy. [Trasy pełnej sceny](verification/alpine_relocation_cap24_full.md)

**Koszt wyszukiwania w pełnej scenie.** Na czterech skalibrowanych planszach wszystkie ustawienia wiązki i liczby punktów celowania dały trzy gwiazdki. Ustawienie 1×1 zużyło 278 symulacji, a 3×5 zużyło 2427 i skróciło trzy trasy o jeden strzał. Obie testowane reguły etapowe zatrzymały się na 1×1. [Macierz prób i dokładne trasy](verification/alpine_full_solver_matrix.md) Po przesunięciu każdego celowania o 3 cm zapisane trasy 1×1 wygrały w 7 z 32 kierunkowych prób, a trasy 3×5 w 2 z 32. Wszystkie osiem nieprzesuniętych powtórek ponownie wygrało. Na trzech z czterech plansz trasy miały różną liczbę strzałów. [Wyniki wszystkich kierunków](verification/alpine_full_aim_tolerance.md)

**Powtarzalność solvera.** Na 117/9108 wszystkie osiem wyszukiwań dało niezależnie potwierdzone trzy gwiazdki. Ustawienie 3×1 cztery razy znalazło identyczną trasę pięciostrzałową po 174 symulacjach. Ustawienie 1×5 zwróciło trzy różne listy celowań w czterech próbach. [Protokół, wyniki i trasy](verification/alpine_search_repeatability.md)

**Spowolnienie przy równoległej symulacji.** Na 117/9108 obserwator rejestrował spowolnienie aktywnej sąsiedniej sceny w każdej z czterech prób z grupami po 40 kandydatów. Przy jednym kandydacie cztery próby dały zero takich próbek klatek. Oba ustawienia dały po cztery zwycięstwa zweryfikowane osobną powtórką. Rozmiar grupy wpływa też na harmonogram solvera, więc nadal badamy przyczynę różnic w trasach. [Dane i odtworzenie prób](verification/alpine_full_batch_timing.md)

**Skala czasu przy grupach po 40 kandydatów.** W czterech próbach ze standardowym spowolnieniem krótszą deltę zarejestrowano w 1 895 z 2 255 próbek po klatce celu z aktywną sąsiednią sceną. W czterech próbach z natychmiastowym przywróceniem skali wszystkie 1 116 takich próbek miało normalną deltę. Solver cztery razy zwrócił wtedy identyczną trasę czterostrzałową. Wszystkie zapisane trasy i powtórki kontrolne dały trzy gwiazdki. Pomiar obejmuje jedną planszę, 117/9108, i wspólną skalę czasu dla scen w procesie. [Raport i odtworzenie prób](verification/alpine_full_slow_motion.md)

**Powtórzenie na dwóch planszach Alpine.** Na 105/9103 i 111/9105 po przywróceniu skali wszystkie późniejsze próbki z aktywną sąsiednią sceną miały normalną deltę. Na każdej planszy wszystkie cztery wyszukiwania zwróciły tę samą listę trzech celowań i taką samą liczbę symulacji, odpowiednio 329 i 294. Każda wygenerowana trasa i każda zapisana kontrola dała trzy gwiazdki w niezależnej powtórce. [Wyniki i dowody dla obu plansz](verification/alpine_full_scale_heldout.md)

**Pochodzenie dodatkowego viewportu.** W jednym przebiegu na 117/9108 przy grupach po 40 kandydatów cztery zdarzenia utworzenia sceny dały chwilowy szczyt 41 viewportów. W każdym obok 40 kandydatów pozostawał viewport zakolejkowany do usunięcia. Raz pochodził z powtórki startowej, a trzy razy z wewnętrznego sprawdzenia trasy. Każdy wyszedł z drzewa przy tych samych licznikach klatek fizyki i procesu. Maksimum w próbkach klatek wyniosło 40. Pomiar ustala pochodzenie viewportu w tym przebiegu. [Raport i ślad zdarzeń](verification/alpine_full_lifecycle_observation.md)

**Oczekiwanie na wyjście viewportu.** W dwóch parach na 117/9108 obie próby bazowe miały po cztery zdarzenia z 41 viewportami. Obie próby z oczekiwaniem miały maksimum 40 i tworzyły następnych kandydatów po zarejestrowaniu wyjścia poprzedniego viewportu. Pierwsza para miała identyczne celowania. W drugiej wariant bazowy znalazł trasę czterostrzałową, a wariant z oczekiwaniem pięciostrzałową. Wszystkie wygenerowane trasy i kontrole wygrały w osobnych powtórkach. [Raport i chronologia](verification/alpine_full_viewport_fence.md)

**Dodatkowy cel na planszy Alpine.** Opcja `--ground-target ID` pozwala przetestować pojedynczą zmianę w wariancie `spread`. Dwie z trzech plansz wybranych po wcześniejszym odrzuceniu przeszły wszystkie osiem filtrów i powtórkę w pełnej scenie. W czterech próbach wybranych przed pomiarem wszystkie filtry przeszła jedna plansza w wariancie bazowym i dwie po dodaniu celu. [Porównanie prospektywne](verification/generator_ground_target_prospective.md) Polecenie `--benchmark --level ID` sprawdza jeden poziom i pozwala dodawać kolejne wyniki do raportu. [Wyniki i sposób odtworzenia](verification/generator_ground_target.md)

**Autorskie próby Alpine 9117–9119.** Customs Marker daje trzy gwiazdki po tych samych trzech strzałach w lite i pełnej scenie. Osobna próba potwierdziła porażkę i komunikat HUD po strąceniu chronionej butelki. Lodowy most zakończył się zwycięstwem po dwóch strzałach w obu trybach. Na składzie ta sama czterostrzałowa trasa pełnej sceny wygrała z ciężką kulą i bez niej. Porównanie renderów wcześniejszych plansz pokazało też, że różne receptury mogą mieć podobną sylwetkę z kamery gracza. [Customs Marker](verification/alpine_9117_customs_marker.md) · [Trestle Break](verification/alpine_9118_trestle_break.md) · [Overweight Freight](verification/alpine_9119_overweight_freight.md) · [Porównanie widoków](verification/alpine_opening_visual_review.md)

**Freight Dividend 9119 i obrót o 45°.** Jeden strzał zakupioną kulą Heavy trafił tę samą skrzynię w obu próbach. Bez obrotu dwie puszki pozostały uśpione na tej samej wysokości przez 240 klatek od gotowości. Po obrocie obie były jeszcze uśpione w klatce gotowości. W następnym pomiarze spadały i osiadły około 420 mm niżej. Licznik celu w obu próbach wyniósł 0 z 3. [Dokładne pomiary obrotu i toru puszek](verification/alpine_9119_freight_dividend_turn45.md)

**Split Ice Mast 9217.** W wersji rozdzielonej cel trzech z czterech brył lodu wymaga zaliczeń z dwóch grup. Oba układy przeszły krótką i długą próbę stabilności. Pierwszy strzał usunął tylko słoik poza celem, a wszystkie bryły lodu przesunęły się o mniej niż 1 mm. Warunek drugiego strzału wymagał dwóch zaliczeń z prawej grupy, więc próba zakończyła się po otwarciu. [Porównanie układów i odrzuconego otwarcia](verification/alpine_9217_split_ice_mast.md)

**Quarter-turn Customs 9114.** Po tym samym otwarciu obrót o 90° odsłonił słoik. Drugie celowanie na nieruchomym stole najpierw trafiło w drewnianą osłonę, a na obracanym w odsłonięty cel. Trasa zachowująca oba otwierające strzały dała trzy gwiazdki po pięciu strzałach w pełnej scenie. [Test obrotu](verification/alpine_9114_quarter_turn_customs.md) · [Pełna trasa](verification/alpine_9114_quarter_turn_completion.md) · [Widok po pierwszym strzale](verification/alpine_9114_first_ready.md)

**Rim Index 9114 na dachu.** W obu przebiegach pierwsze trafienie zaliczyło p01, a po obrocie o +45° pozycje pozostałych puszek były identyczne. Celowanie w aktualne położenie p02 zaliczyło p02, a celowanie w jego położenie sprzed obrotu zaliczyło p03. Obie trasy dały po trzy gwiazdki i pozostawiły turkusową puszkę p04 na stole. W osobnej powtórce drugiej trasy trzeci strzał zgłosił najpierw kontakt z p04, choć plan przewidywał p02. Gra zaliczyła p02, a p04 pozostała nieuszkodzona w tej samej pozycji i orientacji. Zapis określa pierwszy zgłoszony kontakt i wynik, bez rozstrzygania przebiegu kolejnych zderzeń. [Porównanie po obrocie i pierwsza trasa](verification/rooftop_9114_rim_index.md) · [Dokończenie drugiej trasy](verification/rooftop_9114_rim_index.md#the-stale-route-also-won-three-stars)

**Wyspy jarmarku 9215.** Cel procentowy wymaga sześciu z dziewięciu produktów w trzech grupach. Lewe otwarcie zaliczyło p01 i p02, a prawe p07 i p08. Oba wróciły do gotowości z wynikiem 2/6 i ośmioma kulami. Przeciwna trójka zachowała pozycje i orientacje. Środkowa grupa przesunęła się bez zaliczeń. Oba okna stabilności przeszły. [Układ, celowania i zapis strzałów](verification/rooftop_9215_fairground_islands.md) Dalsze strzały doprowadziły obie lustrzane trasy do trzech gwiazdek w trzech strzałach. Lewa trasa dała 2, 3 i 6 zaliczeń, a prawa 2, 4 i 6. Przeciwna trójka zachowała pozycje i pozostała nieuszkodzona w obu próbach. Po prawej drugi strzał zaliczył również środkowe p06, więc trzeci miał dwa pozostałe cele w środku. [Dokładne celowania, kontakty i zaliczenia](verification/rooftop_9215_fairground_islands.md#continuing-both-openings-to-three-stars)

**Strefa rozprysku 9213.** Po tym samym otwarciu oba strzały rozpryskowe zaliczyły drugi cel. Trafienie w dalsze pudełko dało trzy gwiazdki. Po trafieniu bliższego pudełka gra zaliczyła oba cele, po czym utrata chronionego słoika zakończyła próbę porażką. Zwykła kula trafiła bliższe pudełko w tym samym punkcie, zachowała słoik i zakończyła próbę na 1/2. [Celowania i zapis zdarzeń](verification/candy_9213_burst_boundary.md)

Sundial Scatter, Picket Bypass, Frost Fork, Quarter-turn Customs, Three Heights, Side Pocket i Customs Marker można otworzyć w prywatnym imporcie Godota z normalnym HUD. Na Three Heights lewy lub prawy strzał otwierający zalicza dwie puszki. Potem te same dwa strzały w środek dają trzy gwiazdki, a przeciwna para pozostaje na stole. [Uruchomienie plansz laboratoryjnych](verification/alpine_lab_play.md) · [Obie trasy Three Heights](verification/alpine_9115_three_heights.md)

**Dotyk na Three Heights 9115.** W pełnej scenie z HUD dwa przebiegi z symulowanym naciśnięciem, przeciągnięciem i zwolnieniem dotyku na obszarze 540×960 dały po trzy gwiazdki. Po otwarciu z lewej lub prawej strony dwa strzały w środek podniosły licznik z 2/4 do 4/4, a przeciwna para puszek pozostała nieuszkodzona. Celowania z dotyku trafiały w przednią powierzchnię puszek i różniły się o 152–155 mm od zapisanych celowań w ich środki. Pomiar nie obejmował fizycznego telefonu. [Punkty dotyku, celowania i zapis prób](verification/alpine_9115_three_heights_portrait_touch.md)

**Return Bay 9116.** Po dwóch identycznych strzałach obie wersje zaliczyły cztery produkty. Przy trzecim celowaniu pociski najpierw trafiły w ten sam punkt metalowej osłony. Kula odbijająca się zaliczyła czerwony słoik, a zwykła niebieską puszkę. Zwykła kula zgłosiła również późniejszy kontakt ze słoikiem. Obie wersje zakończyły próbę na pięciu z siedmiu celów. [Kontakty i dokładne powtórki](verification/alpine_9116_return_bay.md)

Przy celu dwóch słoików ta sama trasa dała trzy gwiazdki z kulą odbijającą się. Na tej samej planszy bezpośrednie celowanie w czerwony słoik w drugim strzale również dało trzy gwiazdki, jeszcze przed przyznaniem specjalnej kuli. [Cel słoików](verification/alpine_9116_return_bay_jam_goal.md) · [Dwustrzałowa trasa](verification/alpine_9116_return_bay_direct.md)

**Side Pocket 9116.** W osobnym układzie z osłoniętym czerwonym słoikiem obie wersje przeszły próbę stabilności. Pierwszy strzał zaliczył pomarańczowy słoik wcześniej, niż zakładał plan, i przesunął metalową osłonę o 35 mm. Drugi strzał utrzymał wynik jednego słoika. Pomiar zakończył się przed próbą odbicia. [Dokładne ustawienia i odczyty](verification/alpine_9116_side_pocket.md)

W osobnej powtórce oba otwarcia odtworzyły ten sam stan planszy. Po drugim celowaniu kula odbijająca się zaliczyła czerwony słoik i dała trzy gwiazdki. Zwykła kula dotknęła słoika później i zostawiła go na stole. [Porównanie drugiego strzału](verification/alpine_9116_side_pocket_shot_two.md)

**Frost Fork 9112.** W obu otwarciach celuje się nisko, po przeciwnych stronach stołu. Strzał w pudełko zepchnął trzy kawałki lodu. Bezpośredni strzał w niepękniętą płytę strącił ją wraz z kostką. W osobnej próbie płyta zaczynała pęknięta i rozkruszyła się od tego samego strzału. Trasa z otwarciem w pudełko dała trzy gwiazdki w dwóch strzałach, a trasa z otwarciem w płytę w trzech. [Próba pierwszych strzałów](verification/alpine_9112_frost_fork.md) · [Obie wygrane trasy](verification/alpine_9112_frost_fork_cracked.md) · [Niezależna powtórka zapisanych celowań](verification/alpine_9112_frost_fork_fixed.md) · [Widoczne pęknięcie płyty](verification/alpine_9112_ice_slab_crack.md)

**Picket Release 9111 i Roll-off Siding 9110.** W Picket Release dwa różne celowania trafiły najpierw w tę samą puszkę. Jedno strąciło dwie puszki z podestu i przesunęło chroniony słoik o 158 mm. W Roll-off Siding boczny strzał przesunął i obrócił puszkę, a półka odjechała o 195 mm. W obu przypadkach warunki próby zatrzymały zaplanowany drugi strzał. [Picket Release](verification/alpine_9111_picket_release.md) · [Roll-off Siding](verification/alpine_9110_roll_off_siding.md)

**Picket Bypass 9111.** Strzał w lewy zestaw strącił trzy puszki i zostawił oba prawe produkty w ich pozycjach. Pierwszy kontakt wypadł na innej puszce, więc próba zatrzymała zaplanowaną dalszą trasę. Osobny strzał w wieczko prawej puszki najpierw trafił chroniony słoik, przesunął go o 515 mm i zaliczył puszkę. Słoik pozostał na stole. [Dwa zmierzone otwarcia](verification/alpine_9111_picket_bypass.md) Dalsza powtórka doszła do czterech zaliczeń i zatrzymała się po przesunięciu obu prawych produktów poza granice próby. [Powtórka do drugiego strzału](verification/alpine_9111_picket_bypass_continuation.md) Osobny przebieg odtworzył oba punkty kontrolne, a następnie zaliczył ostatnią lewą puszkę. Wygrana dała trzy gwiazdki i zostawiła słoik oraz prawą puszkę na stole. [Pełna trasa na trzy gwiazdki](verification/alpine_9111_picket_bypass_finish.md)

**Flanka generatora 123/9105.** Po przesunięciu kartonu i kostki w lewo oba sprawdzone otwarcia strąciły tę parę. Bezpośredni strzał zaliczył także element z sąsiedniego masztu. Profil osiągnął dziewięć zaliczeń w drugim strzale, podczas gdy poprzedni wariant osiągał ten próg w trzecim. Plansza odpadła na filtrze trudności F6. [Wyniki i zapis celowań profilu](verification/alpine_123_9105_flank_support.md) Dokładna powtórka potwierdziła 4 i 9 zaliczeń. Drugi strzał strącił pięć elementów z lewego i środkowego masztu. [Dwustrzałowa powtórka](verification/alpine_123_9105_flank_depth_two.md) Przesunięcie środkowego masztu zmieniło wynik tych samych celowań na 1 i 4 zaliczenia. Niezależne wyszukiwanie na zmienionej planszy znalazło inną trasę i ponownie doszło do dziewięciu w drugim strzale. [Porównanie masztu](verification/alpine_123_9105_center_spacing.md) · [Własna trasa generatora](verification/alpine_123_9105_center_spacing_profile.md) Po przeniesieniu wyłącznie niebieskiej puszki z masztu na blat te same dwa celowania profilowe dały 5 i 8 zaliczeń zamiast 5 i 9. Puszka została na stole. [Odłączenie puszki](verification/alpine_123_9105_detached_cap.md) Osobne wyszukiwanie na wariancie F dało wyniki 5, 8, 9 i 10. Cel dziewięciu zaliczeń padł w trzecim strzale i nadal nie przeszedł F6. Drugie celowanie różni się od wcześniejszej dokładnej powtórki. [Profil wariantu F](verification/alpine_123_9105_detached_cap_profile.md) Dokładna powtórka trzech strzałów wariantu F dała 5, 8 i 9 zaliczeń na F oraz 5, 8 i 8 na G. Po przesunięciu niebieskiej puszki o 100 mm w głąb blatu trzeci strzał nadal zgłosił z nią kontakt, a puszka została na stole. W osobnym wyszukiwaniu generator zaliczył ją po innym celowaniu i osiągnął dziewięć zaliczeń w trzecim strzale. Wariant G odpadł na F6. [Porównanie F i G](verification/alpine_123_9105_inboard_cap.md) · [Profil wariantu G](verification/alpine_123_9105_inboard_cap_profile.md) Wariant H zachował pierwsze dwa zestawy zaliczeń. Puszka przesunęła się o 22,203 mm, więc próba zatrzymała się przed trzecim strzałem przy ustalonym progu 20 mm. [Porównanie G i H](verification/alpine_123_9105_H_cap_shift.md) Osobny profil H osiągnął dziewięć zaliczeń w trzecim strzale i odpadł na F6. Program zachował pierwsze dwa celowania. Trzecie zaliczyło puszkę i było przesunięte o 93 mm w prawo względem położenia puszki zmierzonego w próbie kontrolnej. [Profil wariantu H](verification/alpine_123_9105_H_stock_profile.md) Przesunięcie całej czteroelementowej kolumny zasłoniło trzy modelowane podejścia do p08 i obniżyło widoczność trzech celów poniżej 30%. Wariant odpadł na F2. [Porównanie pełnej kolumny](verification/alpine_123_9105_full_column_screen.md) W osobnej próbie odsunięcie filaru p07 na blat obniżyło widoczność p03 do 26,75%. Ten wariant też odpadł na F2. [Próba z osobnym filarem](verification/alpine_123_9105_p07_standalone.md) Dokładna powtórka trzech celowań z profilu dała 5, 8 i 9 zaliczeń. Trzeci strzał zgłosił najpierw kontakt z niebieską puszką p08 i zaliczył tylko ją. Skrzynka p10 pozostała nieuszkodzona, a dwa produkty poza celem oznaczono jako usunięte. [Dokładna powtórka profilu H](verification/alpine_123_9105_H_stock_profile.md#fixed-replay-of-hs-stock-third-shot)


**Lodowa brama generatora 123/9106.** Obie próby stabilności dały 5,90 mm i 0,21°. Profil odtworzył 1 i 6 zaliczeń w 292 symulacjach i zapisał to samo pierwsze celowanie w obu głębokościach. Próg pięciu zaliczeń padł w drugim strzale, przed oknem F6. Dokładna powtórka dała 1 i 6 zaliczeń. W drugim strzale belka przekroczyła próg przechyłu siedem klatek pomiarowych przed przekroczeniem progu opadania przez górną kostkę. [Profil i zapis celowań](verification/alpine_123_9106_ice_lintel_profile.md) · [Powtórka i kolejność ruchu](verification/alpine_123_9106_ice_lintel_observation.md)

**Kostka p25 na blacie w próbie 123/9106.** Po przeniesieniu górnej kostki oba okna stabilności dały 4,12 mm i 0,13°. Te same dwa celowania zgłosiły najpierw te same produkty i dały w wariancie 1 i 3 zaliczenia wobec 1 i 6 w oryginale. Belka i kostka pozostały poniżej progów ruchu do końca pomiaru po drugim strzale. Osobny profil znalazł inne otwarcie i maksima 3 i 6 w 286 symulacjach. Próg pięciu zaliczeń padł ponownie na głębokości dwóch strzałów i plansza odpadła na F6. Dokładna powtórka nowej trasy dała 2 i 6 zaliczeń. Pierwszy strzał zaliczył przeniesioną kostkę i p01. Drugi najpierw zgłosił p02, a belka przekroczyła próg przechyłu po 36 klatkach. [Porównanie i osobny profil](verification/alpine_123_9106_ground_cap.md) · [Dokładna powtórka nowej trasy](verification/alpine_123_9106_ground_cap_renewed_witness.md) · [Próby przesunięcia p02](verification/alpine_123_9106_ground_cap_p02_sweep.md)

**Skrzynka p26 w wariancie C próby 123/9106.** Po przesunięciu wyłącznie niezaliczanej skrzynki p26 oba okna stabilności przeszły z wynikiem 4,12 mm i 0,13°. Dokładna powtórka dwóch nowych celowań B dała 2 i 3 zaliczenia wobec 2 i 6 na B. Pierwszy strzał najpierw zgłosił p25 i zaliczył p25 oraz p01. Przy pierwszym READY skrzynka była już przesunięta o 43 mm. Drugi strzał najpierw zgłosił p26 i zaliczył jedynie p04. Osobny profil C znalazł inne dwa celowania i dał 2 i 6 zaliczeń w 289 symulacjach. Próg pięciu ponownie padł w drugim strzale i C odpadł na F6. [Dokładna powtórka i osobny profil C](verification/alpine_123_9106_p26_screen.md) Dokładna powtórka własnej trasy C potwierdziła 2 i 6 zaliczeń oraz zwycięstwo po dwóch zwykłych strzałach. Pierwszy zaliczył p25 i p01. W drugim pierwszy zgłoszony kontakt dotyczył p02, co obaliło przewidywanie, że będzie to p04 lub p09. [Powtórka własnej trasy C i surowy zapis](verification/alpine_123_9106_p26_screen_stock_pair.md)

**Piramida z celami według rodzaju produktu 131/9103.** Wygenerowana plansza miała sześć zaliczanych produktów w czterech grupach podpór, w tym po jednym celu w trzech odrębnych grupach. Oba okna stabilności przeszły z wynikiem 2,23 mm i 0,07°. Osobny profil dał 3, 5 i 6 zaliczeń w 294 symulacjach. Próg pięciu padł w drugim strzale i plansza odpadła na F6. Najlepszy pierwszy strzał używał innego celowania niż trasy dwu- i trzystrzałowa. [Profil i surowe wyniki](verification/alpine_131_9103_tagged_pyramid.md) Dokładna powtórka dwóch strzałów dała 3 i 5 zaliczeń. Pierwszy strzał zaliczył trzy produkty z dwóch grup podpór: p08 na blacie oraz p05 i p06 z lewej wieży. W drugim pierwszy zgłoszony kontakt dotyczył lodowego słupka p03, a zaliczenie p02 przekroczyło próg pięciu. Przy celu sześciu produktów gra wróciła do gotowości po drugim strzale. [Dokładna powtórka i zapis zdarzeń](verification/alpine_131_9103_tagged_pyramid.md#fixed-replay-of-the-depth-two-stock-row)

**Przesunięcie puszki p02 na 131/9103.** Po przesunięciu wyłącznie p02 o 150 mm w osi X oba okna stabilności przeszły. Świeża próba kontrolna i zmieniona plansza przy tych samych dwóch celowaniach dały 3 i 5 zaliczeń. Obie najpierw zgłosiły p08, a w drugim strzale p03. Na zmienionej planszy p02 nadal zostało zaliczone, wcześniej niż p01. Próg pięciu padł o 107 klatek wcześniej i obie próby zakończyły się gotowością z czterema kulami. Test nie mierzył przenoszenia siły. Osobnego profilu przesuniętej planszy nie uruchomiono. [Dokładna powtórka i surowe wyniki](verification/alpine_131_9103_p02_shift.md)

**Próg procentowy na planszy 132/9109.** Oba okna stabilności przeszły z wynikiem 6,61 mm i 0,18°. Niezależny profil dał 8, 11, 13 i 14 zaliczeń w 269 symulacjach. Zapisany cel 75% oznaczał 11 z 14 produktów i padł w drugim strzale. Próg wyliczony przez profil wyniósł 13 i padł w trzecim. Osiem zaliczeń na otwarciu przeszło F5 dla tego progu, ale plansza odpadła na F6. Zapisano dokładne celowania dla obu progów. [Profil procentowy i surowe wyniki](verification/alpine_132_9109_percent_deck.md) Dokładna powtórka dała 8, 11 i 13 zaliczeń. Pierwsze zgłoszone kontakty dotyczyły kolejno p13, p14 i p07. W drugim strzale p06 przekroczyło próg 11, a w trzecim p07 przekroczyło próg 13. Pierwsze dwa strzały zaliczały cele z obu głównych grup podpór. Trzeci zaliczył dwa produkty z lewej grupy, a p02 pozostało w grze. [Dokładna powtórka i zapis zdarzeń](verification/alpine_132_9109_percent_deck.md#fixed-replay-of-the-exact-calibrated-crossing-row) Po przesunięciu wyłącznie p13 o 37 mm w lewo oba okna stabilności ponownie przeszły. Przy tym samym pierwszym celowaniu p13 nadal było pierwszym zgłoszonym kontaktem, o jedną klatkę później. Próba kontrolna zaliczyła osiem produktów, a zmieniona plansza cztery. Zachowała p13 i te same trzy cele z lewej grupy, a żaden z czterech celów z prawej grupy nie został ponownie zaliczony. Obie próby zakończyły strzał w gotowości z siedmioma kulami. [Dokładne porównanie otwarcia](verification/alpine_132_9109_percent_deck.md#fixed-opening-after-shifting-p13-left) Osobny profil przesuniętej planszy znalazł inne otwarcie i dał 7, 10, 12 i 14 zaliczeń w 311 symulacjach. Zapisany próg 11 padł w trzecim strzale, a wyliczony próg 13 w czwartym. Oba wyniki przesunęły się o jeden strzał względem profilu oryginalnej planszy. F5 przeszło, a F6 nadal odrzuciło planszę. [Niezależny profil po przesunięciu p13](verification/alpine_132_9109_percent_deck.md#independent-stock-profile-after-shifting-p13-left) Dokładna powtórka nowej trasy dała te same zestawy zaliczeń i zwycięstwo w czterech strzałach. Otwarcie zaliczyło po trzy cele z obu głównych grup oraz p13. p08 przekroczyło próg 11 w trzecim strzale, a p10 próg 13 w czwartym. [Zapis powtórki nowych celowań](verification/alpine_132_9109_percent_deck.md#fixed-replay-of-the-shifted-stock-route)

**Spread, ziarno 133.** Na 133/9119 oba okna stabilności przeszły. Profil zwykłych strzałów dał 3, 6, 9 i 10 zaliczeń. Obliczony próg dziewięciu zaliczeń padł przy trzech strzałach, więc plansza odpadła na F6 przy celu ośmiu strzałów. Dokładna trzystrzałowa trasa z powtórzonym celowaniem dała trzy gwiazdki w Lite. W pełnej scenie te same strzały zakończyły się przy 8 z 9 zaliczeń. Ustalony czwarty strzał zaliczył p23 i dał trzy gwiazdki. Pierwszy kontakt był z geometrią stołu. Na 133/9115 oba celowania zaliczyły tylko tylny słoik. Niższy strzał trafił najpierw podporę, a przed zaliczeniem zarejestrowano też kontakt kuli ze słoikiem. [Wybór na podstawie geometrii i pomiary Godota](verification/alpine_seed_133.md)

**Spread, ziarno 134.** Na 134/9117 oba okna stabilności przeszły. Dwa osobne strzały zwykłą kulą w pełnej scenie dały po jednym zaliczeniu z dziewięciu. Wysoki strzał zaliczył p20. Niski zaliczył p23 i później trafił p03. Elementy p03 i p06 poruszyły się i pozostały na planszy bez zaliczenia. Profil dał 3, 6, 8, 10 i 11 zaliczeń. Obliczony próg dziesięciu padł w czwartym strzale, poniżej zakresu od sześciu do ośmiu, więc plansza odpadła na F6. Przy zapisanym celu te same cztery celowania dały po trzy gwiazdki, z dziesięcioma zaliczeniami w Lite i dziewięcioma w pełnej scenie. Przesunięcie podpartego stosu o 240 mm zachowało oba nazwane otwarcia. To samo celowanie profilowe dało dwa zaliczenia zamiast trzech. Niezależne wyszukiwanie znalazło inną trasę i nadal osiągnęło próg w czwartym strzale. Jej pierwsze celowanie w Lite dało po dwa zaliczenia na obu ustawieniach. [Pomiary i zapisy prób](verification/alpine_seed_134.md)

**Spread, ziarno 135.** Na 135/9109 wszystkie pięć promieni kamery wskazało p02, a kula trafiła najpierw przedni p25. Osobny strzał usunął tylko p25, lecz ruch czterech sąsiednich elementów przekroczył limit próby. Kadr Mobile na Linuksie pokazuje przedni słoik i widoczną szyjkę butelki coli za nim. Przesunięcie słoika o 210 mm zmieniło drugi zaliczony cel. Po strzale usuwającym p25 te same cztery sąsiednie elementy nadal przekraczały limit ruchu. Powtórka ze śladem kontaktów zarejestrowała bezpośrednie trafienia kuli w p02 i p03 w obu ustawieniach. [Kadr, kamera, trafienia i przemieszczenia](verification/alpine_seed_135.md)

**Spread, ziarno 136.** Na 136/9115 dwa lustrzane strzały trafiły najpierw podpory. Lewy zaliczył tylko tylny p20, prawy zakończył się bez zaliczenia. Po 240 taktach od gotowości żaden wynik się nie zmienił. Słoiki opadły około 62 cm. W osobnej powtórce lewego strzału monitor kontaktów silnika zwracał pary p05–p01 i p07–p05 przez wszystkie 240 taktów po gotowości. [Trafienia, pozycje i obserwacja po gotowości](verification/alpine_seed_136.md) W osobnej analizie statycznej 160 z 330 pierwszych prób Spread odpadło na widoczności. Zmiana zaliczania zasłoniętych celów pozwoliła siedmiu z dwudziestu porównanych wariantów przejść F3 i w każdym obniżyła próg punktowy. Na 9112 oba profile przekroczyły swoje progi po trzech strzałach. Oryginał odpadł już na F2, a wariant na F6. Wariant zachowujący pierwotny próg wybrał inne celowania i także osiągnął próg po trzech strzałach. [Widoczność i zaliczane cele](verification/alpine_seed_136_cap_visibility.md)

**Spread, ziarno 137.** Na 137/9106 zwykła kula trafiła p21, a lód spadł z blatu i zaliczył jeden z dwóch celów. W osobnej próbie zwykła kula trafiła p23. Drewniana skrzynka pękła i została na planszy. Obie próby przeszły kontrole startowe. [Stabilność i zapis strzałów](verification/alpine_seed_137.md)

**Spread, ziarno 138.** Na 138/9107 wspólne prawe otwarcie zaliczyło p09 i dało identyczny zapis wszystkich 25 obiektów na granicy gotowości. Dwa wykończenia dały po trzy gwiazdki w dwóch strzałach. Wyższe celowanie zaliczyło p03 i zostawiło p08 w grze, a celowanie przy blacie zaliczyło p08 i zostawiło p03. Oba pozostałe słoiki były bez uszkodzeń w chwili właściwego rozstrzygnięcia. W Lite te same strzały dały po trzy gwiazdki i te same zaliczenia, a czasy uspokojenia planszy się różniły. [Dwie trasy i zapisy prób](verification/alpine_seed_138.md)

**Spread, ziarno 139.** Na 139/9109 drugi z zaplanowanych strzałów zaliczył poza niskim p04 także wysoki p25. Trzeci strzał zaliczył p24 i dał 4/8. Bramka pominęła czwarty strzał w p25, który był już zaliczony. [Stabilność, kolejność i przerwany przebieg](verification/alpine_seed_139.md)

**Spread, ziarno 140.** Na 140/9104 niski lewy strzał zaliczył trzy cele, a wysoki prawy dwa. Przy niskim prawym celowaniu pięć promieni kamery wskazało p02, a kula trafiła najpierw przednią kostkę p11. Kostka przemieściła się o około 76 cm i została na planszy. Ten strzał dał zero zaliczeń. Obie kontrole stabilności przeszły. [Generowanie i trzy pomiary otwarcia](verification/alpine_seed_140.md)

**Freight Dividend 9119.** Zwykła i ciężka kula trafiły skrzynię w tym samym miejscu. Po zwykłym strzale skrzynia pękła, a ciężka kula pozostała w ekwipunku, a zużycie ciężkiej zniszczyło skrzynię. Dwie puszki nad nią pozostały na początkowej wysokości do chwili gotowości do następnego strzału. Próba nie mierzyła ich późniejszego ruchu. Osobny zwykły strzał z prawej zaliczył dwie puszki i zachował ciężką kulę. [Wyniki trzech otwarć](verification/alpine_9119_freight_dividend.md) Osobne odtworzenie potwierdziło zniknięcie skrzyni i 240 klatek symulacji z obiema puszkami uśpionymi na tej samej wysokości. W kolejnej próbie jednorazowe wybudzenie tych dwóch puszek obniżyło je o około 42 cm na blat bez zaliczenia celu. [Obserwacja bez wejścia](verification/alpine_9119_freight_dividend_passive.md) · [Próba wybudzenia](verification/alpine_9119_freight_dividend_wake.md)

**Sundial Scatter 9108.** Dwa otwarcia użyły kuli rozpryskowej od pierwszego strzału. Przy tych samych celowaniach obie kule raportowały pierwszy kontakt z tą samą osłoną w tym samym miejscu. Rozprysk zaliczył po lewej dwa czerwone słoiki, a po prawej jedną limonkową puszkę. Zwykła kula w obu próbach zakończyła z zerem zaliczeń. Pomiar objął wyłącznie otwarcie. [Cztery dokładne powtórki](verification/alpine_9108_sundial_scatter.md) Po odtworzeniu otwarć pełne trasy dały trzy gwiazdki w dwóch i trzech strzałach. [Obie wygrane trasy](verification/alpine_9108_sundial_scatter_completion.md)

**Test telefonu i fizyka.** Właściciel zdecydował o pominięciu zaplanowanej próby na fizycznym Androidzie. Stan zamrożenia fizyki pozostaje otwarty. Pomiary w pełnej scenie Linuksa obejmują 20 zwycięskich tras Rooftop Fair oraz próbę wrażliwości wybranych tras na odchylenie celowania. [Wyniki dla dziewięciu poziomów](verification/rooftop_fixed_aim.md)

**Środowisko.** Projekt i CI używają standardowego Godota 4.6 stable. W tej sesji zainstalowano również JDK 17, Android SDK 35, Build Tools 35.0.1, szablony eksportu 4.6 i narzędzia do renderowania pod Linuksem. Na tej samej maszynie środowisko włącza `source /workspace/work/toolchain/activate.sh`. Nowa maszyna wymaga instalacji według §4. Każdy agent uruchamia Godota na osobnej kopii projektu z własnym katalogiem `.godot`. Import wykonuje `tools/sandbox.sh NAZWA import`, a testy `tools/ci/run_tests.sh /tmp/ssbox/NAZWA`. Eksport projektu iOS wymaga wartości Apple Team ID także w trybie eksportu samego projektu. Do kompilacji w Xcode potrzebny jest macOS, a instalacja na urządzeniu wymaga podpisu. [Dokumentacja iOS w Godot 4.6](https://docs.godotengine.org/en/4.6/tutorials/export/exporting_for_ios.html) · [Warunek Apple Team ID w eksporterze](https://github.com/godotengine/godot/blob/4.6-stable/editor/export/editor_export_platform_apple_embedded.cpp#L1634-L1658)

**Ustalenia właściciela.** Właściciel polecił kontynuować na GPT‑6.2 Sol i wykorzystywać maksymalną dostępną liczbę równoległych agentów. Agenci pracują w odrębnych zakresach plików i prywatnych kopiach projektu. Kolejne zweryfikowane części trafiają przez PR oraz zielone CI do `main`. Standardowe CI samo sprawdza eksport Androida. Osobny build lub wysyłkę APK wykonuje się na życzenie właściciela. Szczegóły wcześniejszych decyzji są w [docs/DECISIONS.md](DECISIONS.md).

Poniższe sekcje opisują również wcześniejsze etapy prac. Datowane wyniki i otwarte zadania z okresu przed Rooftop Fair są materiałem historycznym.

### Earlier handover on 2026-11-30 (before level 81)

- **main has levels 1–80** in 4 worlds plus 2 new: Boardwalk 1–20, Harbor 21–40, Alpine 41–60, Candy Works 61–80 (PR #13). The Rooftop Fair world (scene, skin, music, 12 products) exists but has **no levels yet**; it stays hidden until level 81 exists.
- **Protected-item cue** (shield chip, "Keep it on the table!" hint, floating badge, defeat reason) is done for level 71, the first protected level. It is in the PR after #13. Details are in `docs/agents/ui.md`; the contract is in CONTRACTS.md.
- **Next task: Rooftop Fair levels 81–100.** One gameplay-levels agent. Follow the "Candy Works 61–80" section at the top of `docs/agents/gameplay.md`, with the same tools and the same ~5-level validated batches.
  - A stopped agent's draft recipes for 81+ are in `docs/agents/drafts/rooftop_fair_81-100_recipes_draft.py`. They are unvalidated, so use them only as a starting point.
  - Difficulty must climb steadily, from about lite 5 at level 81 to lite 10–11 at the level 100 finale, with at most 2 breathers and a milestone at 90.
  - Use fair products prominently: tin-can pyramids, fair planks instead of brown crates, sandbags as anchors.
  - Mix goal types and avoid `remove_tagged: metal`.
  - Pin `tests/unit/test_progression.gd` to max_level 100.
- **Then, per `docs/research/levels_1000.md`:**
  - generator v0;
  - the turntable-between-shots mechanic;
  - a second products atlas (the first is ~80% full);
  - more worlds.
- **Owner decisions** are in `docs/DECISIONS.md` (evening 2026-11-29): worlds 61–100 are new worlds, granted balls come in a fixed sequence, the table turns only between shots, and physics freezes after the owner's phone test.
- **Physics-freeze guard:** any edit, even a comment, to the hashed gameplay scripts listed in `tests/gameplay/support/level_hash.gd` breaks CI until `tools/gameplay/check_levels.sh replay` restamps them.
- **Known level gaps:**
  - zero real-scene margin on 71, 74, 75 and 80;
  - Candy Works is easier than Alpine;
  - a direct hit on 71's tray does not knock it off, so the cake is only lost through collateral.
- **Model rule:** the owner wants all agents on Fable.

## 1. Game overview from the earlier handover

Portrait mobile 3D physics puzzle (Godot 4.6, Mobile renderer, Jolt Physics): shoot a toy cannon at towers of
original, brand-free snack products standing on a toy table, in a colourful toy-diorama world.

| Area | State |
|---|---|
| Worlds | **Sunny Boardwalk** (concept 01), **Harbor Festival** (concept 02), **Alpine Station** (concept 03) — real 3D scenes generated by `tools/environment/*` (`build.sh boardwalk|harbor|alpine`), 15–19 draw calls each |
| Levels | **All 60 done** (20 per world): every level passes the 3.5 s no-shot stability test and the solver proves a 3★ win with the base cannon; recorded solutions replay for all 60. Levels 41–60 were additionally solved in the real scene (`SOLVE_REAL=1`). Milestones 10/20/30/40/50, game finale at 60 |
| Goal types | `remove_count`, `remove_tagged`, `break_ice`, `remove_percent` |
| Products | 26 original products (cola bottles, lightning cans, gingham jam jars, chips tubes, cookie packs, cereal, milk, juice, crates, boxes, ice beams/cubes/slabs/pillars…), shared atlas + one shader, damaged variants and debris (`tools/products/build.sh`) |
| Cannon / table / ball | Articulated toy cannon (8 cosmetic skins), table with per-world skins, ball with 4 variants (normal / heavy / burst / bounce) — `tools/cannon/build_props.py` |
| Gameplay | State machine, drag-aim with ballistic guide, contact-impulse damage, debris, goal tracking, stars, combo + single growing combo label, slow-mo finish, boosters, pause, Android back button, auto-pause on app pause |
| Meta / UI | Bootstrap → world map (3 swipeable world pages, 20-node paths) → gameplay; workshop with live 3D cannon (upgrades, boosters, skins); settings; daily reward (7-day); star chests; PL/EN; Baloo 2 (OFL); 40 hand-made SVG icons; app icon |
| Save / economy | Versioned atomic JSON save with backup and corrupt-file recovery; GDD economy (base reward, star bonuses, milestones), upgrades, boosters, skins, chests, daily reward |
| VFX | Pooled CPUParticles3D (flash, star flash, puffs, chips, splinters, tinted drops, rings, sparkles, trail) |
| Audio | 42 SFX + 4 music loops generated with **ElevenLabs** (prompts in `tools/audio/ELEVENLABS.md`), listening page: https://claude.ai/artifact/JU1tFPccxaQMYiUnGprfj9 |
| Tests / CI | 11 headless test suites (`tools/ci/run_tests.sh`), GitHub Actions: import + tests + Android debug APK artifact on every PR |
| APK | First playable debug APK (40 levels, 2 worlds) was built from `main` and sent to the owner on 2026-11-29. Not yet tested on a real phone |

Screenshots of everything: `docs/screenshots/<area>/` (e.g. `environment/alpine_vs_concept_phone.png`,
`environment/harbor_vs_concept_phone.png`, `products/game_03.png`, `ui/map_boardwalk_progress_pl.png`).

## 2. Where things are (architecture map)

- `CONTRACTS.md` — **read first.** World-space contract (`scripts/core/arena.gd`), file ownership per area, scene/API
  contracts between areas (products.json schema v2, ToyCannon, VFXPool, AudioService, GameHUD, Profile, Router),
  scope v2, mobile rules (§6), CI rules (§7), play lane v2 (§8).
- `docs/agents/*.md` — one handoff doc per area, written by the agents: what exists, how to regenerate, gaps, TODO.
  `environment.md`, `products.md`, `cannon.md`, `gameplay.md` (+ `gameplay_solutions.md`), `ui.md`, `integration.md`,
  `polish.md`. `docs/requests/*.md` — open cross-area requests.
- `design/` — the original DevKit (Polish GDD, art direction, UI spec, concept art, data, untested starter).
- Code: `scripts/autoload/` (Settings, Profile, AudioService, Router), `scripts/gameplay/`, `scripts/ui/`,
  `scripts/meta/`, `scripts/cannon/`, `scripts/vfx/`, `scripts/world/`. Scenes under `scenes/`.
- Data: `data/products.json`, `data/levels/level_XX.json`, `data/level_plan.json`, `data/worlds.json`,
  `data/economy.json`, `data/projectile.json`, `i18n/strings.csv`.
- Generators (assets are generated, edit the generator not the output): `tools/environment/`, `tools/products/`,
  `tools/cannon/`, `tools/ui/`, `tools/audio/`, `tools/gameplay/` (layout tool, recipes, solver helpers).

## 3. How the earlier sessions were run

- **Agents:** the lead session briefed fresh sub-agents (Claude Fable, effort high), each owning one area per the
  `CONTRACTS.md` ownership table, never committing; the lead committed, ran CI and merged. Agents were never
  "resumed" — a new agent continued an area from its `docs/agents/<area>.md`.
- **Owner's rules:** at most **2 Fable agents at a time**; watch the **5-hour and weekly usage limits**; PR → CI green
  → merge to `main` without asking; build/offer an APK only when the owner wants it.
- **Usage-limit lessons:** one agent burns roughly 0.5–0.9 % of the 5-hour window per minute (~4–5 %/h of the weekly
  window); five parallel agents exhausted a window in ~30 min. Check usage before starting agents, stop starting new
  ones above ~75 %, tell agents to wrap up near ~87 %. Brief agents to work in small verified steps and keep their
  handoff doc current so a cut-off loses nothing. Agents that "write everything first, run later" (first round)
  produced unexecuted code — insist on running/rendering early.
- **Sandbox:** never run Godot directly in the repo while several agents work. `tools/sandbox.sh <name> import|run|render|shot`
  rsyncs a private copy to `/tmp/ssbox/<name>` and runs Godot there (renders with the Mobile renderer via Vulkan;
  on a headless Linux box via lavapipe + Xvfb).
- **Tests:** `tools/sandbox.sh lead import && tools/ci/run_tests.sh /tmp/ssbox/lead` runs every `tests/**/test_*.gd`
  + `tests/unit/run_all.gd`. Long ones are `slow_*.gd` (`RUN_SLOW=1`): `tests/gameplay/slow_solvability.gd`
  (solver, several minutes) and `slow_solutions_replay.gd`.
- **CI:** `.github/workflows/ci.yml` (push to main + PRs): import, tests, debug APK artifact.
- **APK:** `tools/build_android.sh` (debug, arm64, uses the working tree). For a clean build, export from a
  `git worktree` of `origin/main`. Presets in `export_presets.cfg` (Android + iOS Xcode project).

## 4. New-machine setup

### Required on any OS
1. **Git** and access to the repo: `git clone --branch main https://github.com/woogitsu-design-system/Smash.git && cd Smash`
   (work on a new branch off `main`).
2. **Godot 4.6 stable** (standard, not .NET): https://github.com/godotengine/godot/releases/tag/4.6-stable —
   put the binary on PATH as `godot`. Open the project once in the editor (or `godot --headless --path . --import`).
3. **Godot export templates 4.6** (`Godot_v4.6-stable_export_templates.tpz`): in the editor *Editor → Manage Export
   Templates → Install from file*, or unzip `templates/` to
   - Linux: `~/.local/share/godot/export_templates/4.6.stable/`
   - Windows: `%APPDATA%\Godot\export_templates\4.6.stable\`
   - macOS: `~/Library/Application Support/Godot/export_templates/4.6.stable/`
4. **Python 3.11+** with `pip install numpy trimesh Pillow` (asset generators, audio normaliser).
5. **ffmpeg** (audio conversion/normalisation).

### For Android builds
6. **OpenJDK 17** (e.g. Temurin 17).
7. **Android SDK** via command-line tools: `sdkmanager "platform-tools" "build-tools;35.0.1" "platforms;android-35"`
   and accept licenses (`yes | sdkmanager --licenses`).
8. **Debug keystore**:
   `keytool -genkeypair -keystore debug.keystore -storepass android -alias androiddebugkey -keypass android -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US"`
9. **Godot editor settings** (Editor → Editor Settings → Export → Android, or edit the file
   `editor_settings-4.6.tres` in the Godot config dir — Linux `~/.config/godot/`, Windows `%APPDATA%\Godot\`,
   macOS `~/Library/Application Support/Godot/`):
   ```
   export/android/android_sdk_path = "<path to Android SDK>"
   export/android/java_sdk_path = "<path to JDK 17>"
   export/android/debug_keystore = "<path>/debug.keystore"
   export/android/debug_keystore_user = "androiddebugkey"
   export/android/debug_keystore_pass = "android"
   ```
10. Build: `tools/build_android.sh` (bash; on Windows use Git Bash/WSL, or the editor's *Project → Export → Android*).
    Install on a phone: `adb install -r build/android/SnackSmash.apk`.
    For Google Play: release keystore + Gradle build + AAB (see `docs/BUILD_MOBILE.md`), change the package name
    `com.snacksmash.game` first.

### For headless renders/tests on Linux (what the previous sessions used)
11. `sudo apt install mesa-vulkan-drivers xvfb rsync` (lavapipe Vulkan + virtual display). On a desktop with a GPU
    you can skip lavapipe/Xvfb and just run Godot normally; `tools/sandbox.sh` expects `xvfb-run` for `render`/`shot`.

### iOS (later)
12. macOS + Xcode + Apple Developer team id; export the "iOS" preset (Xcode project) and build/sign in Xcode.

### Optional: AI services used for assets
- ElevenLabs (sound effects + music) was used through Composio; prompts are in `tools/audio/ELEVENLABS.md`.
  Confirm the ElevenLabs plan covers commercial use before release (`docs/ASSET_LICENSES.md`).

## 5. Open issues recorded in the earlier handover

1. **Solver lite vs real scene**: recorded solutions are exact only in the solver's lite mode; in the full scene the same shots can end differently (extra bodies reorder Jolt contacts). 41–60 were checked in the real scene; levels 1–40 were not (≈1.5 h run: `RUN_SLOW=1 SOLVE_REAL=1`). Six alpine levels have zero margin in the real scene (41, 44, 49, 50, 53, 57). See `docs/agents/gameplay.md` gaps.
   (Alpine street lamp overlap fixed 2026-11-29.)
2. **Test the APK on real phones** (mid-range Android 2022+): touch feel, framing on tall phones, FPS/thermal,
   audio balance (music vs SFX: `AudioService.MUSIC_DB`), back button, app pause/resume. Then fix what comes up.
3. **Compatibility renderer**: OpenGL3 fallback on + `CompatTuning` autoload (2026-11-29); products/table still a bit paler than Mobile. Verify on a real old phone.
4. **Cannon**: done 2026-11-29 (9.8k tris, pivot lowered to 0.735 so the barrel no longer hides the table).
5. **Harbor towers**: recoloured 2026-11-29 (brown share ≤ ~30 % on 21–40, re-solved).
6. **Break VFX** tuned but only the ball impact was reviewed in-game; review jar/ice/carton breaks.
7. **Motion polish**: train loop, boat bob/drift, lantern sway, gull flaps done 2026-11-29; deck gloss is satin, not wet/mirror.
8. **Human playtest** of difficulty (thresholds are solver+1 upper bounds); levels 21–22 require a full clear.
9. **Release prep**: package name, release keystore, AAB, store listing, privacy policy, trademark check of the
   working title "Snack Smash", ElevenLabs commercial licence check.
10. iOS build (after Android validation).

## 6. Start nowej sesji

Skopiuj treść z [docs/CODEX_START.md](CODEX_START.md). Stan przekazania i bieżące priorytety są w §0 powyżej.
