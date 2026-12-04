# Boardwalk Alleys (161–180) — projekt świata

Data: 03.12.2026. Dokument projektowy dziewiątej strony mapy. Pomiary poziomu 161 są w [boardwalk_level_161.md](../verification/boardwalk_level_161.md).

## Decyzja

| Pytanie | Wybór | Uzasadnienie |
| --- | --- | --- |
| Zakres | Poziomy 161–180, rozdział 9 | Szablon rozdziału z [levels_1000.md §3.2](levels_1000.md#32-chapter-template-20-levels) ma 20 poziomów. |
| Sceneria | Istniejąca sceneria Boardwalk (`Boardwalk.tscn`, muzyka, skórka stołu i paleta z `boardwalk`), id strony `boardwalk_alleys`, nazwa „Boardwalk Alleys” / „Alejki na molo” | Plan dla 101–200 wymienia „Boardwalk festival” i „Harbor fog morning” jako warianty. Alpine wykorzystano już w trzech rozdziałach (41–60, 101–120, 141–160). Plan dopuszcza najwyżej trzy rozdziały na jeden wygląd, więc Alpine odpada. Fabryka Słodyczy była w 121–140, a Boardwalk od poziomu 20 nie wracał. Wariant festiwalowy (niebo, girlandy, światła) wymaga pracy w `tools/environment`. Do czasu tej pracy strona używa scenerii bez zmian, tak jak Alpine Return i Druga zmiana. |
| Mechanika przewodnia | Alejki: linia przedmiotów ustawiona w osi działa (A4 „end-on towers” z katalogu planu) | Mechaniki planu dla 101–200, które nie istnieją jeszcze w kodzie (wybuchowa przekąska, powierzchnia stołu, wiatr, cel wysokości), zmieniają pliki objęte hashem fizyki (`goal_tracker.gd`, `destruction_service.gd`, `ballistics.gd`, kolizje stołu). Hash `a143328fb2b1068f` ma zostać bez zmian. Klocki bouncy i grippy, obrotnica, chronione przedmioty i przyznane kule już są w kampanii. Alejki to wyłącznie dane i receptury. |
| Odrzucone | Domino (A3) | Pomiar w laboratorium: linia kartonów w osi strzału jest w całości wypychana przez kulę, a schodkowy łańcuch kartonów nie przewraca się. Szczegóły w dokumencie poziomu 161. |

## Mechanika i jej warianty

Kula waży 0,45 kg i leci z prędkością 15 m/s. Lekkie przedmioty stojące jeden za drugim w osi działa kula zabiera razem: na 9601 każde z 15 celowań w przedni karton zrzuciło słoik stojący za linią czterech kartonów, a na 9602–9606 (po 4 celowania) kula wypchnęła za stół co najmniej trzy z czterech przedmiotów linii. Na 161 linia tuby, kartonu mleka i butelki spadła w całości po 13 z 20 celowań w przednią tubę. Ciężki przedmiot z przodu zatrzymuje kulę: przy słoiku dżemu z przodu 8 z 20 celowań w przód zaliczyło tylko słoik (9631). Ściany alejki to leżące długie skrzynie. Strzał w ścianę nic nie zalicza (18/18 celowań).

Kolejność wprowadzania w rozdziale:

1. Jedna alejka w osi działa i para obok (161).
2. Alejka w osi i linia ustawiona skośnie, którą zbiera tylko strzał w wewnętrzny bok przedniego przedmiotu (162).
3. Ciężki przód: słoik przed lekkimi puszkami, czyli wybór wysokości celowania.
4. Alejka i jedna wcześniejsza mechanika: chroniony przedmiot na końcu linii albo przyznana ciężka kula do linii z żelaza.
5. Od slotu 10: alejki na obrotnicy (linia wchodzi w oś działa dopiero po obrocie, jak na 154/155).

## Koncepcje pierwszych pięciu poziomów

| Poziom | Roboczy tytuł | Pomysł | Decyzja gracza | Status |
| --- | --- | --- | --- | --- |
| 161 | One Ball Down the Lane | Alejka między dwiema długimi skrzyniami: tuba, karton mleka i butelka w osi działa. Obok dwie tuby na kostkach lodu. Cel: wszystkie 5. Gwiazdki 3★ ≤ 2, 2★ ≤ 3, 5 kul. | Kula w przód alejki zabiera trzy przedmioty. Kula między tubami zabiera obie, a w jedną tubę tylko ją. Złe otwarcie kosztuje gwiazdkę. | Zrobiony, zmierzony |
| 162 | Only One Lane Points Home | Z prawej alejka bez ścian w osi działa: dwie waty cukrowe i kubek. Z lewej trzy waty w skośnym rzędzie. Cel: wszystkie 6. Gwiazdki 3★ ≤ 2, 2★ ≤ 3, 5 kul. Obrócone ściany odpadły, bo `layout_tool.py` liczy obrysy jako AABB. | Kula w środek przedniej waty skośnego rzędu zabiera tylko ją. Kula w jej wewnętrzny bok albo w przerwę zabiera cały rząd. Strzał „jak w alejkę” kosztuje gwiazdkę. | Zrobiony, zmierzony ([pomiary](../verification/boardwalk_level_162.md)) |
| 163 | Heavy at the Gate | Z prawej słoik dżemu przed alejką czterech puszek. Z lewej dwa worki z piaskiem (płasko i na krawędzi) przed długą skrzynią z dwiema butelkami i watą. Cel: wszystkie 8. Gwiazdki 3★ ≤ 3, 2★ ≤ 4, 5 kul. Pomiar zmienił koncepcję: przy wyższych przedmiotach za słoikiem strzał w górną krawędź słoika zabierał całą alejkę, a niskie puszki przepuszczają kulę lecącą nad słoikiem. | Kula w słoik zabiera tylko słoik, kula nad słoikiem nic, potem jedna kula zabiera cztery puszki. Kula w środek butelek trafia w górny worek. Skrzynię czyści tylko kula w górną część butelek. Każde złe otwarcie kosztuje gwiazdkę. | Zrobiony, zmierzony ([pomiary](../verification/boardwalk_level_163.md)) |
| 164 | Mind the Glass | Z lewej chroniona szklana butelka coli leży na boku w poprzek przed alejką dwóch butelek i waty. Z prawej słoik pomarańczowy przed dwiema piankami. Cel: wszystkie 6 bez strącenia szkła. Gwiazdki 3★ ≤ 3, 2★ ≤ 4, 5 kul. Pomiar zmienił koncepcję: szklanka na końcu alejki, za skośnym rzędem albo za parą spadała prawie po każdym strzale w linię (18/18, 40/40, 51/54), więc szkło stoi przed alejką. | Kula w środek przedniej butelki trafia w szkło i kończy poziom porażką. Tylko kula w górną część butelki przelatuje nad szkłem i zabiera alejkę. Słoik trzeba strącić przed piankami. Kula nad słoikiem albo pudło kosztuje gwiazdkę. | Zrobiony, zmierzony ([pomiary](../verification/boardwalk_level_164.md)) |
| 165 | Iron Lane | Kule 1 i 4 są ciężkie. Z lewej liczący się żelazny odważnik przed wyższym kubkiem napoju. Z prawej alejka tuby żelków, waty i butelki, rosnąca ku tyłowi, a obok słoik pomarańczowy na dwóch małych skrzynkach. Cel: wszystkie 6. Gwiazdki 3★ ≤ 3, 2★ ≤ 4, 5 kul. Pomiar zmienił koncepcję: ciężka kula nie rusza dwóch odważników w linii (0/9), a niskie przedmioty za odważnikiem są z działa zasłonięte, więc linię tworzą jeden odważnik i wyższy kubek. | Ciężka kula w odważnik zabiera go razem z kubkiem, zwykła kula nigdy go nie zdejmuje. Ciężka kula w alejkę daje więcej zaliczeń, ale odważnik czeka wtedy na kulę 4 i wynik to najwyżej 2★. Żadnej porażki od jednego strzału. | Zrobiony, zmierzony ([pomiary](../verification/boardwalk_level_165.md)) |
| 166 | Corner Pocket | Kule 1 i 4 są odbijające. Z tyłu pośrodku nieliczący się żelazny odważnik obrócony o 45° jako banda, na nim dwie kostki lodu i napój. Z lewej schodkowy rząd puszki, dżemu i puszki w poprzek stołu, z prawej słoik pomarańczowy na trzech workach z piaskiem. Cel: wszystkie 5. Gwiazdki 3★ ≤ 3, 2★ ≤ 4, 5 kul. Pomiar zmienił koncepcję: alejka w osi działa obok bandy podawała odbicia w rząd (14–30 na 200 tras), a wysoka wieża z lodu dawała taran ze słupa lub gruzu, więc alejki nie ma, a wieża ma dwie kostki. | Kula odbijająca w lewą ścianę odważnika odbija się w bok i zabiera cały rząd, zwykła kula w rząd zabiera najwyżej dwa przedmioty. Kula odbijająca w inny cel zostawia rząd na kulę 4 i wynik to najwyżej 2★. Żadnej porażki od jednego strzału. | Zrobiony, zmierzony ([pomiary](../verification/boardwalk_level_166.md)) |
| 167 | Top Shelf | Kule 1 i 4 są wybuchowe. Z tyłu trzy nieliczące się słupki z dwóch żelaznych odważników i trzech lub czterech worków z piaskiem, na nich wysoko napój, słoik dżemu (na wyższym, środkowym słupku) i napój. Z prawej alejka waty, kubka i butelki w osi działa, z lewej słoik dżemu na stole. Cel: wszystkie 7. Gwiazdki 3★ ≤ 3, 2★ ≤ 4, 5 kul. Pomiar zmienił koncepcję: wybuch ma promień 1,15 m, a stół 1,08 m, więc na wysokości stołu jeden wybuch zbierał wszystko (do 6 z 6 z jednego miejsca). Półka nad stołem rozdziela wybuchy w pionie, a wyższy środkowy słupek zatrzymuje łańcuch zwykłej kuli po półce. | Kula wybuchowa w półkę zrzuca trzy przedmioty, zwykła kula w półkę zabiera jeden albo dwa. Kula wybuchowa w alejkę albo w słoik zostawia półkę na kulę 4 i wynik to najwyżej 2★. Żadnej porażki od jednego strzału. | Zrobiony, zmierzony ([pomiary](../verification/boardwalk_level_167.md)) |

## Krzywa trudności

Wzór planu (§4.2) daje dla rozdziału 9 bazę `S_base = 6,5 + 0,15·5 = 7,25`, o jeden mniej w rozdziale z nową mechaniką, czyli 6,25 strzału solwera. Alpine Trials 141–160 odeszło od tej skali: poziomy z jedną decyzją miały 2–4 strzały solwera. Boardwalk Alleys trzyma się praktyki 141–160. Otwarcie (161) ma 2 strzały. Sloty 2–9 mają 2–4, kamień milowy 170 ma 5–6, a finał 180 ma 6–8. Na każdym poziomie złe otwarcie ma kosztować gwiazdkę, co sprawdzają siatki, solwer i wymuszone losowe trasy, jak na 151–160.

## Otwarte pytania do właściciela

1. Czy rozdział ma dostać wariant festiwalowy scenerii Boardwalk (niebo, girlandy, światła)? Wymaga to pracy w `tools/environment`. Obecnie strona używa scenerii bez zmian.
2. Czy mechanika przewodnia może być oparta na samych danych (alejki), skoro mechaniki z kodem (wiatr, cel wysokości, powierzchnia stołu, wybuchowa przekąska) zmieniłyby hash fizyki? Decyzja o zamrożeniu fizyki pozostaje otwarta.
3. Nazwa: „Boardwalk Alleys” / „Alejki na molo” jest robocza.
4. W Boardwalk przedmioty spadają do morza. Klatki zaliczeń w Full różnią się od Lite o kilka klatek (szczegóły w dokumencie 161). Czy „ten sam wynik” (te same zaliczenia, kontakty i gwiazdki) wystarcza jako kryterium dla światów z wodą?
