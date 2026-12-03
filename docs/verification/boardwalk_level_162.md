# Boardwalk Alleys 162 · Only One Lane Points Home (lab 9543)

Kandydat laboratoryjny 9543 został poziomem 162 „Only One Lane Points Home”, drugim na stronie „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Lista produktów w `level_162.json` jest identyczna z `level_9543.json`. Różnią się tylko pola `id`, `title` i `design`. Projekt świata jest w [boardwalk_alleys.md](../research/boardwalk_alleys.md), a poprzedni poziom w [boardwalk_level_161.md](boardwalk_level_161.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `edb9d18` (161 poziomów). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Poziom zostawia alejkę ze 161 i dodaje drugą linię, która nie wskazuje działa. Z prawej, na gołym stole i bez ścian, stoją w osi działa trzy liczące się przedmioty: wata cukrowa p01 (0,6; 0,5), kubek napoju p02 (0,6; 0,1) i wata cukrowa p03 (0,6; −0,3). Z lewej stoją trzy liczące się waty w skośnym rzędzie: p04 (−0,80; 0,40), p05 (−0,53; 0,05) i p06 (−0,26; −0,30). Patrząc od działa (0; 3,6), każda wata rzędu stoi 0,32–0,35 m w bok od poprzedniej. Cel to `count(6)`, poziom ma 5 zwykłych kul, a progi to 3★ ≤ 2 i 2★ ≤ 3.

Siatki celowań zmierzono na 9543 (te same produkty co 162):

- **Kula w przód alejki** zabiera całą linię: 19/20 celowań w przednią watę (x 0,52–0,68, y 0,93–1,29). Jedno celowanie (0,68; 0,93) najpierw trafiło w stół i zaliczyło kubek i tylną watę.
- **Kula w środek albo zewnętrzną część przedniej waty rzędu** zabiera tylko ją: 24/24 celowania na x od −0,92 do −0,77 (y 0,95–1,25, z 0,4).
- **Kula w wewnętrzny bok przedniej waty** muska ją i leci dalej wzdłuż rzędu w p05, a potrącone waty zbijają p06. Tak zabiera wszystkie trzy: 6 z 8 celowań na x −0,74 i −0,71 (na x −0,74 jedno celowanie dało jedną watę, a jedno dwie). **Kula w przerwę** między p04 i p05 (x od −0,725 do −0,605, z 0,225) zabiera trzy: 10/10. Celowanie w zewnętrzny bok p05 (x −0,59) to to samo cięcie: 2/2 celowania zaliczyły trzy waty. Ślad kuli przy cięciu (−0,66; 1,1; 0,22), zmierzony na układzie 9511 z tym samym rzędem, biegnie prosto w tył przy x od −0,60 do −0,67, ociera się o p05 i mija p06 o 0,41 m.
- **Kula między p05 i p06** zabiera te dwie: 6/6. Kula w środek p05 daje jedną albo dwie waty, a w jej zewnętrzny bok trzy (6 celowań).

Trasa na 3★ to alejka i cięcie rzędu, w dowolnej kolejności. Strzał w środek przedniej waty rzędu, czyli naturalny strzał „w przód alejki” ze 161, zostawia dwie waty na kolejny strzał. Wtedy poziom kończy się najwyżej na 2★. Nowa lekcja: linia, która nie wskazuje działa, spada tylko po uderzeniu z boku.

## Jak powstał układ

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| f1 9501–9504 | Lustrzana alejka ze 161 (ściany z długich skrzyń, x −0,46) i skośny rząd tub, kubków, butelek albo kartonów z prawej | Alejka 14/20. Środek przedniej tuby rzędu daje jedną tubę (6/9), przerwa między dwiema pierwszymi trzy (8/10). Odległość od kampanii 0,215 (161) i 0,225 (135) | Mechanika działa, za blisko 161 |
| sw1 (`swl.py`) | Statyczny przegląd: produkty alejki, ściany (skrzynie, lód, deska, brak), produkty rzędu, lustro | Ściany trzymają odległość przy 161 i 135. Bez ścian, z plastikową alejką i rzędem wat: 0,356 | Alejka bez ścian |
| f2 9511–9514 | Alejka bez ścian (wata, kubek, wata, x 0,46) i skośny rząd wat, galaretek albo kubków | Alejka 20/20 na wszystkich czterech. Na 9511 i 9513 przerwa 10/10 trzy waty, środek przedniej waty jedna (24/24 na x ≤ −0,77). Solwer 3★ w dwóch, 0/640 wymuszonych tras na 3★, odległość 0,356 (135). Ale celowania w krawędź alejki wbijają przedmiot alejki w p06: 11 z 24 celowań w prawą krawędź. Po złym otwarciu (środek p04) jedno z 44 celowań w krawędź alejki (0,69; 0,95) zaliczyło alejkę, p05 i p06, czyli 3★ | Pierwszy kandydat, ucieczka |
| f6 9541–9543 | Alejka 9511 odsunięta od rzędu: x 0,55 (9541, 9542) albo x 0,6 i 5 cm do przodu (9543) | 9543: tylko 3 z 32 celowań w prawą krawędź alejki zaliczyły p06, bez p05. Po złym otwarciu 0 z 32 celowań w prawą krawędź dało 3★ | **Kandydat 9543** |
| f3 9521–9523 | Alejka pośrodku stołu (x 0) i dwa skośne rzędy po bokach, cel 9 | Strzał w alejkę rozrzuca jej przedmioty w tylne waty obu rzędów: 5–7 zaliczeń z jednego strzału | Odrzucone |
| f4/f5 9531–9534 | Skośny rząd czterech wat (pomysł na 3★ w trzech strzałach) | Cięcie p04/p05 daje dwie (8/10) albo cztery. Przerwa p05/p06 daje trzy (9/10), więc pojedyncza wata i jedno cięcie też czyszczą rząd w dwóch strzałach. Alejka zabiera tylną watę rzędu w 7/20 | Brak decyzji, odrzucone |

Obrócone ściany drugiej alejki (wariant „obrócona o 30°” z projektu świata) odpadły bez pomiaru. `layout_tool.py` liczy obrysy jako prostokąty AABB, więc obrócona długa skrzynia zajmuje miejsce przedmiotów w alejce (patrz dokument 161).

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 162: 3★ w dwóch strzałach. Lite i real-scene: tył alejki (0,60; 1,22; −0,30) → zewnętrzny bok p05 (−0,64; 1,06; 0,05), czyli cięcie rzędu. Wiązka 6: wewnętrzny bok p04 (−0,69; 1,06; 0,40) → alejka (0,60; 1,22; 0,50). Te same wyniki dał 9543.
- 200 losowych tras bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 19 tras na 3★, wszystkie przez całą alejkę i cały rząd. 200 tras z celowaniem we wszystkie przedmioty: 17 tras na 3★, tą samą drogą. Na 161 było to 11/200, więc pod tym względem 162 nie jest trudniejszy.
- Wymuszone złe otwarcia, po 80 losowych kontynuacji każde: środek przedniej waty rzędu (−0,8; 1,1; 0,4), jej część zewnętrzna (−0,86), górna (y 1,25) i dolna (y 0,95), środek p05 (−0,53; 1,1; 0,05), przerwa p05/p06 (−0,395; 1,1; −0,125), p06 (−0,2; 1,15; −0,3) i pudło. Wynik to 0 tras na 3★ z 640. Po każdym otwarciu w 11–73 trasach osiągnięto 2★.
- Siatki celowań w alejkę po złych otwarciach: po środku p04 48 celowań (prawa krawędź, środek, lewa krawędź), po p06 20 i po środku p05 20. Żadne nie dało 3★.

## Trasy w trzech trybach

Celowania w zapisie binary32: alejka (0,6; 1,17; 0,5) to `0.6000000238418579, 1.1699999570846558, 0.5`, cięcie rzędu (−0,66; 1,1; 0,22) to `-0.6600000262260437, 1.100000023841858, 0.2199999988079071`.

| Trasa | Pierwsze kontakty (klatka) | Zaliczenia, kolejność (klatka) | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: alejka → cięcie | p01 (33), p04 (110) | p01, p03 (83), p02 (94); p04 (148), p05 (155), p06 (163) | 3★, 2 strzały |
| B: cięcie → alejka | p04 (33), p01 (102) | p04 (71), p05 (78), p06 (86); p01, p03 (152), p02 (163) | 3★, 2 strzały |
| W: środek p04 → alejka → przerwa p05/p06 | p04 (33), p01 (88), p05 (167) | p04 (72); p01, p03 (138), p02 (149); p05 (204), p06 (212) | 2★, 3 strzały |

Wszystkie trzy trasy dały identyczne kontakty, klatki, zaliczenia i gwiazdki w Lite, Full i Full z HUD, na 9543 i na 162. Przedmioty spadają z boków stołu, a nie nad morze za stołem, więc różnica klatek od wody scenerii Boardwalk, opisana przy 161, tu nie wystąpiła.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 9543 i na 162. Maksymalne przesunięcie wyniosło 0,01 mm, przechylenie 0,00°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (161 poziomów z `edb9d18`) dla `level_162.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 127 (0,347), 139 (0,351), 148 (0,365), 135 (0,370) i 129 (0,398). Do 141–161 odległość wynosi od 0,365 (148) do 0,611 (145). Do 161 wynosi 0,453.
- Kadr Mobile (`runs/r162.png` w archiwum): z prawej przednia wata, a nad nią biała pokrywka kubka i czubek tylnej waty, czyli trzy przedmioty w jednej linii. Z lewej trzy waty stoją schodkami w głąb w prawo i każdą widać prawie w całości. Licznik pokazuje 0/6.
- Receptura `level(162, "boardwalk", "Only One Lane Points Home", count(6), 5, (2, 3), …)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_162.json` i dopisał 162 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `boardwalk_alleys` to teraz [161, 162].
- `tests/gameplay/solutions.json`: nowy wpis 162 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 162 zwycięstwa na 3★ w 764 strzałach, 0 porażek i jeden nieaktualny hash (162). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `ff53776ca20634bd` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Potem `level_hashes.gd` podał 162 aktualne hashe.
- Testy: `test_data.gd` sprawdza zakres [161, 162]. `test_progression.gd`: wygrana na 161 prowadzi teraz do 162 i nie kończy strony. Nowy test `test_boardwalk_alleys_continues_after_level_161` sprawdza stary zapis z jednopoziomową stroną [161, 161] i ukończonym 161: gra wznawia się na 162, wyniki, monety i ulepszenie zostają, powtórka 161 wraca do 162, a wygrana na 162 kończy obecną stronę. `test_menus.gd` sprawdza zapis z ukończonym 161: mapa zostaje na stronie Boardwalk Alleys, wybiera grywalny 162, 161 jest ukończony, 162 bieżący, a dalsze poziomy zablokowane.

Wyniki pełnego zestawu (`tools/sandbox.sh agent162 import && tools/ci/run_tests.sh /tmp/ssbox/agent162`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 87/87, 1013 asercji |
| Menu | 501 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Poziom ma 2 strzały solwera, tak jak 161. Losowe trasy dają 3★ częściej niż na 161 (19/200 wobec 11/200), bo alejka bez ścian spada w całości prawie przy każdym celowaniu, a okno cięcia jest szerokie (od wewnętrznego boku przedniej waty po zewnętrzny bok drugiej). Trudność polega na tym, że strzał „w przód linii” ze 161 nie działa na skośnym rzędzie. Próba z trzema strzałami (rząd czterech wat) nie dała decyzji.
- Wszystkie przedmioty to plastikowe waty i jeden kubek. Odległość od kampanii wymagała usunięcia ścian ze 161 i drewnianych skrzyń.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_162.tar.gz](boardwalk_level_162/receipts_162.tar.gz) (SHA-256 `9cc16f5ae5c877d5a9882e52cce761babc48a786030b151fdb1790987dcf2ac5`, 281 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `f1.py`–`f6.py`, przeglądy `swl.py`, `sw1.py`, `sw2.py`, geometrię `latc.py`, skrypty siatek `gg.sh`, `gr.py`, `gs.py`, `unf.sh`, `forced.sh`, `modes161.sh`, `solve.sh`, `stab.sh` i `distance.py`), fiksy `fixtures/level_95*.json`, skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent162/`) i surowe wyniki `runs/`.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent162/measure.gd -- 162 "0.6,1.17,0.5;-0.66,1.1,0.22" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent162/rnd.gd -- 162 80 20000 "-0.8,1.1,0.4" 1
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 162 162
```
