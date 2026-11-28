# Snack Smash – art bible 0.2

## Referencje i hierarchia
- **01_boardwalk_gameplay.png**: najważniejsza referencja jakości, otwartego świata, proporcji widoku, turkusowo-koralowej armaty, prostego HUD-u. Koncept pokazuje dekoracyjne panele, które należy uprościć, i produkty z przypadkowymi motywami graficznymi, których nie wolno kopiować 1:1.
- **02_harbor_impact.png**: kompozycja portu i czytelność momentu uderzenia. Armata, waluty i ikony nie są docelowe.
- **03_alpine_station.png**: górska stacja jako odrębny świat; przykład drewna, lodu, głębi i oświetlenia. Armata, waluty i ikony nie są docelowe.
- Obrazy są concept artem, nie działającymi screenshotami, UI assetami ani gotową scenerią 3D. Nie używać ich jako płaskich tła gameplayu.

## Styl
Kolorowy, dopracowany styl zabawkowej makiety 3D, z wiarygodnym światłem i materiałami, bez fotorealistycznej przemocy. Jasne niebo, delikatny ambient, kontrastowe produkty, czytelny kształt, przyjemne zaokrąglenia i miękkie cienie. Tło ma być bogate, ale spokojniejsze niż wieża. Cel główny znajduje się w środkowych 55–70% wysokości ekranu. W dolnej strefie armata, na górze wąski HUD. Jedna scena przestrzenna, nie kolaż.

## Autorska identyfikacja
- Korpus działa #14A4AF, koral #E76A51, krem #F3D5A1, granat #203A51, turkus konstrukcji #40B6D9.
- Okrągła platforma jak zabawkowy stolik w kolorach krem/koral, bez złotych gwiazd i piorunów z referencji wejściowej. Boczne obręcze i widoczne elementy mechaniczne.
- Etykiety: niebieska puszka z motywem błyskawic i bąbelków bez czerwono-biało-niebieskiego znaku, butelka coli z prostą szyjką i czerwono-kremowym motywem szklanki, niebieskie opakowanie ciemnych ciastek z autorskim wzorem tłoczenia, pomarańczowa tuba chipsów z rysunkiem produktu. Bez logo, tekstu pseudo-AI, powielania layoutu znanych opakowań i ich charakterystycznych konturów. Traktuj podobieństwo do realnych produktów wyłącznie jako inspirację kategorią.
- Katalog GLB zawiera uproszczone, oryginalne modele proceduralne. Przed produkcją: bevel, prawidłowe UV, poprawa geometrii czapeczek i pakowania, wygładzenie i kalibracja PBR. Wszystkie warianty zachowują tę samą skalę i collider.

## Scena molo: lista assetów produkcyjnych
1. Modularne drewniane deski, drewniane słupki, balustrady i liny; baked AO w atlasie, brak fizyki dekoracji.
2. Jedna charakterystyczna budka lodów, jedna budka przekąsek, markizy, skrzynie z owocami, rośliny, girlandy.
3. Ocean i niebo; uproszczony diabelski młyn na dalszym planie, wolna animacja. Nie generować drogich symulacji wody; shader animowany, bez SSR.
4. Platforma o promieniu 1,08 m, stabilna w MVP. Opcjonalny obrót dopiero później, po osobnych testach fizyki.
5. 14 produktów, 3–5 wariantów materiałów fizycznych; fragmenty, efekty rozlania, osobne odgłosy.
6. Armata z osobnymi węzłami base/yaw/pitch/barrel/muzzle; recoil i animacja po strzale. Skórki zmieniają materiały, nie geometrię kolizji.

## Renderer i budżet
- Godot Mobile: DirectionalLight3D, WorldEnvironment, lightmap lub wypiek AO tam, gdzie rzeczywiście przetestowany. Jedno światło cieniujące. Baked reflections/roughness, proste środowisko odbić. 2x/4x MSAA wg benchmarku.
- Tekstury wspólnych produktów 512–1024 px; atlas 1024–2048. ETC2/ASTC zgodnie z urządzeniami. Mesh produktu ok. 500–2000 trójkątów; armata 4–10 tys. jako budżet produkcyjny, nie minimalne wymaganie.
- Zróżnicuj roughness: karton 0,65–0,8, szkło stylizowane 0,15–0,3, metal 0,2–0,4, drewno 0,55–0,8. Nie wszystko powinno wyglądać na plastik. Lód stylizowany, bez drogich efektów refrakcji.
- Ruchome produkty to RigidBody3D z prostym colliderem, nie trimesh. Dekoracje poza strefą gry bez kolizji. Ogranicz aktywne bryły, cząsteczki i audio. Zniszczenie oznacza zmianę stanu produktu i małe odłamki, a nie globalną gotową animację.
- Nie próbuj osiągnąć jakości referencji przez shader bloom, rozmycie tła albo wysoką saturację wszystkiego. Wymagana jest prawidłowa geometria, czytelne materiały i artystyczna kompozycja.

## Przegląd artystyczny
Oceń realne screenshoty z builda w trzech stanach: przed strzałem, kontakt, po zakończeniu reakcji. Porównaj z referencjami, zaznacz różnice i popraw. Nie uznaj za finalne surowych pudełek/lathe z paczki. Nie publikuj produktu z pseudoznakami, nieczytelnymi labelami, bez licencji na zewnętrzne assety lub z kopiowanym brandingiem.
