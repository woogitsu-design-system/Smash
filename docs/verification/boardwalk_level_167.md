# Boardwalk Alleys 167 · Top Shelf (lab 9823)

Kandydat laboratoryjny 9823 został poziomem 167 „Top Shelf”, siódmym na stronie „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Lista produktów i `ball_sequence` w `level_167.json` są identyczne z `level_9823.json`. Różnią się tylko pola `id`, `title` i `design`. Projekt świata jest w [boardwalk_alleys.md](../research/boardwalk_alleys.md), a poprzedni poziom w [boardwalk_level_166.md](boardwalk_level_166.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt), na bazie `47e5d23` (166 poziomów, gałąź z poziomem 166, PR #107). Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Poziom 165 uczył ciężkiej kuli, a 166 odbijającej. Tu przyznane kule są wybuchowe: kule 1 i 4 to kule wybuchowe (`ball_sequence` {1: burst, 4: burst}), kule 2, 3 i 5 są zwykłe. Kula wybuchowa przy pierwszym kontakcie daje promieniowy impuls wszystkim przedmiotom w promieniu 1,15 m (`data/projectile.json`, bez zmian). Nowością jest półka: grupa wysoko nad stołem, którą zrzuca tylko wybuch.

- **Z tyłu** stoją trzy nieliczące się słupki w rzędzie w poprzek stołu (z −0,42; x −0,66, −0,22 i 0,22). Każdy to dwa żelazne odważniki i worki z piaskiem obrócone o 90°: trzy worki na skrajnych słupkach, cztery na środkowym. Na górze stoją liczące się przedmioty półki: niebieskie napoje p20 i p22 na skrajnych słupkach (środek na y 2,41) i słoik dżemu p23 na wyższym środkowym słupku (środek na y 2,57).
- **Z prawej** stoi alejka w osi działa (x 0,72): liczące się wata cukrowa p04 (z 0,40), kubek napoju p05 (z 0,05) i butelka p06 (z −0,30).
- **Z lewej z przodu** na stole stoi liczący się słoik dżemu p07 (−0,75; 0,40).

Cel to `count(7)`. Poziom ma 5 kul, a progi to 3★ ≤ 3 i 2★ ≤ 4. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

Siatki celowań zmierzono w Lite na 9823 (te same produkty co 167):

- **Półka i kula wybuchowa.** Kula wybuchowa w półkę zrzuca wszystkie trzy przedmioty: 10/10 w siatce podstawowej i 48/48 w gęstej (24 × 2, x −0,78…0,37, y 2,35 i 2,5).
- **Półka i zwykła kula.** Zwykła kula w półkę nigdy nie zabrała trzech przedmiotów: 0 ze 120 celowań (24 × 5, y 2,3–2,7). Zabiera jeden (70) albo dwa (20) przedmioty, 30 celowań nie zabrało nic.
- **Alejka.** Zwykła kula w przód alejki zabiera całą alejkę (6/6), kula wybuchowa też (6/6).
- **Słoik na stole.** Zwykła kula zabiera słoik 5/6, kula wybuchowa 5/6. Brakujące celowanie to niskie celowanie (y 0,92), które trafia najpierw w stół.
- **Słupki.** Zwykła kula w słupki (24 celowania, y 1,1–2,0) nie zaliczyła nic w 21 przypadkach, a trzy razy rykoszet zabrał przedmiot z alejki albo słoik. Kula wybuchowa w słupki zabiera alejkę, gdy trafia nisko po prawej stronie, a przedmioty półki tylko przy szczytach słupków (y 2,0). Żaden wybuch w słupki nie zabrał półki i alejki naraz (24 celowania).

Decyzja dotyczy pierwszej, wybuchowej kuli. Trasa na 3★: kula wybuchowa w półkę (3 zaliczenia), potem zwykłe kule w alejkę (3) i w słoik (1), w dowolnej kolejności. Kula wybuchowa w alejkę albo w słoik zostawia półkę na co najmniej dwie zwykłe kule albo na kulę 4 i daje najwyżej 2★.

## Jak powstał układ

Fiksy mają numery 9701–9824. Receptury są w `lab/b1.py`–`lab/b11.py`, `lab/d1.py`, `lab/d2.py` i `lab/lib.py`.

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| b1 9701–9704 | Alejka słoików (dżem, pomarańczowy, gumball) albo puszek orzeszków po lewej, lekka alejka po prawej | Kula wybuchowa w przedni słoik zabiera tylko ten słoik (9/9, 8/9, 8/9), tak jak zwykła. Puszki orzeszków zwykła kula zabiera w całości (9/9) | Odrzucone |
| b2 9711–9714 | Dwa żelazne odważniki jako przedpiersie, za nimi rząd trzech wysokich przedmiotów, alejka z prawej | Wybuch w przedpiersie zabiera cały rząd (9714: 5/5), zwykła kula przez przedpiersie 1–2, nigdy trzy (0/18) | Prymityw działa |
| b3 9721–9724 | Trzecia grupa: słoik na stole z tyłu albo na końcu alejki | Wybuch w słoik z tyłu zabrał rząd, alejkę i słoik (6–7 zaliczeń). Słoik na końcu alejki odchodzi z alejką | Odrzucone |
| 9714 (przegląd stołu) | Wybuchy w różne miejsca stołu | Wybuch z tyłu pośrodku albo przy końcu przedpiersia zabrał wszystkie 6 (8 z 24 celowań) | Wybuch na wysokości stołu odpada |
| b4 9731–9734 | Półka z deski (`fair_plank`) na dwóch słupkach z odważników | Odległość 0,315–0,326. Wybuch przy desce zabrał półkę i alejkę (7). Deska pęka (próg 4,5) | Odrzucone |
| b5 9741–9744 | Trzy słupki z odważników (2–3 wysokie) z przedmiotami na szczytach | Zwykła kula zabrała trzy szczyty w 1–4 z 10 celowań. Wybuch w środek słupków zabrał alejkę i szczyty (6) | Odrzucone |
| b6 9751–9754 | Słupki z czterech odważników | Rozdział w pionie działa: żaden wybuch nie wziął szczytów i alejki. Wybuch w worek pod słoikiem zabrał alejkę i słoik. Odległość 0,27–0,31 (102) | Słoik na stół |
| b7, b8 9761–9774 | Słoik dżemu na stole, różne przedmioty na szczytach | 9761: zwykła kula zabrała trzy napoje 2/10. 9772 (napój, dżem, napój): 0/10 | Środek półki: dżem |
| d1, d2 9781–9796 | Przegląd odległości dla słupków z worków | Same odważniki 0,274 (102). Dwa odważniki i trzy worki: 0,334 | Słupki z worków |
| 9792 | Dwa odważniki i trzy worki, napój, dżem, napój | Solwer we wszystkich trybach 3★ w 3, 0/1600 wymuszonych tras na 3★. Gęsta siatka: zwykła kula zabrała trzy szczyty w 4 z 96 celowań | Odrzucone |
| b9, b10 9801–9814 | Przesunięcie środkowego słupka, większe odstępy, niższy albo wyższy środkowy słupek | Środkowy słupek do przodu 8/96, do tyłu 1/96, szerzej 5/96. Niższy środkowy 0, ale wybuch słabszy (23–26/48). 9814 (środkowy o worek wyższy): 0/120, wybuch 47/48 | 9814 |
| 9814 | Pełny zestaw | Solwer Lite i real-scene bez 3★ (najlepiej 6/7), wiązka 6: 3★ w 3. Wybuchy przy prawym słupku obok alejki przewidywały 4 zaliczenia i wypełniały wiązkę, a dokładna powtórka dawała 2–4 | Odrzucone |
| b11 9821–9824 | Większy rozdział prawego słupka i alejki | 9823 (słupki 4 cm w lewo, alejka 4 cm w prawo): w pierwszej wiązce solwera tylko wybuchy w półkę | **Kandydat 9823** |

Numery fiksów nie powtarzały się. Odległości na etapie przeglądu i końcową liczył `lab/distance.py`.

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 167 wygrał we wszystkich trzech trybach w trzech strzałach. Lite: (−0,66; 2,27; −0,42) → (0,64; 1,08; 0,05) → (−0,66; 0,98; −0,42). Trzecia kula trafia dolny odważnik lewego słupka i rykoszetem zrzuca słoik ze stołu. Real-scene: (−0,12; 2,29; −0,42) → (0,63; 1,11; −0,30) → (−0,35; 2,07; −0,54). Wiązka 6: (−0,12; 2,29; −0,42) → (0,63; 1,11; −0,30) → (−0,66; 1,23; −0,42). Każde otwarcie to kula wybuchowa w półkę. Na 9823 wynik był taki sam.
- 200 losowych tras na 9823 bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 69 na 3★, 67 na 2★, 33 na 1★, 31 bez gwiazdek. Każda trasa na 3★ zaczynała się od kuli wybuchowej w półkę. 200 tras z celowaniem we wszystkie przedmioty: 2 na 3★, obie z wybuchem w górny worek słupka tuż pod półką.
- Wymuszone złe otwarcia na 9823, po 80 losowych kontynuacji, osobno z celowaniem w liczące się przedmioty i we wszystkie (12 × 80 × 2 = 1920 tras): środek alejki (0,72; 1,1; 0,55), lewy bok alejki (0,65; 1,0; 0,55), wysoko w butelkę (0,72; 1,25; −0,3), słoik (−0,75; 0,97; 0,575), wysoko w słoik (−0,75; 1,12; 0,575), pudło (1,9; 4,4; 0), nisko w lewy, środkowy i prawy słupek (x −0,66, −0,22 i 0,22; y 1,1; z −0,24), środek prawego słupka (0,22; 1,6; −0,24), nad półką (−0,22; 3,0; −0,42) i stół (−0,4; 0,9; 0,0). Wynik to 0 tras na 3★.
- Po złym otwarciu 2★ zostało osiągalne w losowych kontynuacjach z celowaniem w liczące się przedmioty po każdym z dwunastu otwarć: słoik 65/80, nisko w lewy słupek i wysoko w słoik po 58/80, lewy bok alejki 34/80, wysoko w butelkę i prawy słupek po 33/80, środek alejki 32/80, środek prawego słupka 25/80, pudło 12/80, środkowy słupek 9/80, stół 8/80, nad półką 7/80.

## Trasy w trzech trybach

Celowania w zapisie binary32: półka (−0,23; 2,5; −0,25) to `-0.23000000417232513, 2.5, -0.25`, alejka (0,72; 1,1; 0,55) to `0.7200000286102295, 1.100000023841858, 0.550000011920929`, a słoik (−0,75; 1,0; 0,575) to `-0.75, 1.0, 0.574999988079071`. Na trasie W trzecia kula celuje w lewy napój (−0,68; 2,4; −0,25).

| Trasa | Pierwsze kontakty (klatka Lite / Full) | Zaliczenia na strzał (klatki Lite / Full) | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: wybuchowa w półkę → alejka → słoik | p21 (38/38), p04 (178/178), p07 (247/247) | p20, p22, p23 (95, 95, 100); p06, p04, p05 (221, 230, 231); p07 (247) — identyczne | 3★, 3 strzały |
| B: wybuchowa w półkę → słoik → alejka | p21 (38/38), p07 (178/178), p04 (232/232) | półka jak w A; p07 (178); p06, p04, p05 (275, 284, 285) — identyczne | 3★, 3 strzały |
| W: wybuchowa w alejkę → słoik → lewy napój → wybuchowa w półkę | p04 (33/33), p07 (107/107), p20 (166/166), p21 (252/250) | p04, p05, p06 (70, 78, 91); p07 (107); p20 (231/227); p22, p23 (309, 314 / 307, 312) | 2★, 4 strzały |

Na 167 i na 9823 wszystkie trzy trasy dały w Lite, Full i Full z HUD te same pierwsze kontakty, te same zaliczenia na strzał i te same gwiazdki. Full i Full z HUD mają identyczne klatki. Trasy A i B mają identyczne klatki we wszystkich trzech trybach. Na trasie W, po wybuchu w alejkę, przedmioty alejki spadają do morza, a w Full późniejsze zaliczenia przychodzą o 2–4 klatki wcześniej: napój w strzale 3 w klatce 227 zamiast 231, kontakt czwartej kuli w klatce 250 zamiast 252. Takie przesunięcie od wody scenerii znamy z 161, 163, 164 i 166.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 9823 i na 167. Maksymalne przesunięcie wyniosło 1,33 mm, przechylenie 0,04°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (166 poziomów z HEAD) dla `level_167.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 166 (0,354), 153 (0,361), 126 (0,368), 78 (0,382) i 129 (0,383). Do bliskich poziomów świata: 157 0,436, 161 0,525, 162 0,467, 163 0,389, 164 0,451, 165 0,446.
- Kadr Mobile (`runs/r167.png` w archiwum, `tools/gameplay/render_level.sh 167`): z tyłu trzy słupki z granatowych odważników z gwiazdką i jasnych worków, na nich dwie niebieskie puszki napoju z błyskawicą i słoik dżemu na wyższym środkowym słupku. Z lewej z przodu słoik dżemu na stole, z prawej wata cukrowa, a za nią widać górę butelki. Kubek napoju w środku alejki jest zasłonięty przez watę, jak karton mleka na 161. Licznik pokazuje 0/7, a licznik kul pokazuje ikonę kuli wybuchowej. Na stole nie ma znacznika ochrony.
- Receptura `level(167, "boardwalk", "Top Shelf", count(7), 5, (3, 4), …, balls={1: "burst", 4: "burst"})` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_167.json` i dopisał 167 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `boardwalk_alleys` to teraz [161, 167].
- `tests/gameplay/solutions.json`: nowy wpis 167 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 167 zwycięstw na 3★ w 779 strzałach, 0 porażek i jeden nieaktualny hash (167). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `f49c04f2bbd8c7da` (z `tools/gameplay/level_hashes.gd`) wpisano ręcznie. Potem `level_hashes.gd` podał 167 aktualnych hashy.
- Testy: `test_data.gd` sprawdza zakres [161, 167]. `test_progression.gd`: wygrana na 166 prowadzi teraz do 167 i nie kończy strony. Nowy test `test_boardwalk_alleys_continues_after_level_166` sprawdza stary zapis ze stroną [161, 166] i ukończonym 166: gra wznawia się na 167, powtórka 166 wraca do 167, a wygrana na 167 kończy obecną stronę. `test_menus.gd` sprawdza zapis z ukończonym 166: mapa zostaje na stronie Boardwalk Alleys, wybiera grywalny 167, 161–166 są ukończone, 167 bieżący, a dalsze poziomy zablokowane.

Wyniki pełnego zestawu (`tools/sandbox.sh agent167 import && tools/ci/run_tests.sh /tmp/ssbox/agent167`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 92/92, 1118 asercji |
| Menu | 566 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Stabilność (zestaw CI) | 167 poziomów, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Kubek napoju w środku alejki nie jest widoczny z działa (zasłania go wata cukrowa). Widać przód i górę tyłu alejki, jak na 161.
- Pierwsza przyznana kula to trzeci rodzaj kuli w trzech kolejnych poziomach (165 ciężka, 166 odbijająca, 167 wybuchowa). Kolejne poziomy mogą wrócić do samych zwykłych kul albo łączyć rodzaje.
- Wybuch przy niskiej części prawego słupka zabiera alejkę, a przy szczytach słupków przedmioty półki. To nie jest ucieczka (najwyżej trzy zaliczenia, 0/1920 wymuszonych tras na 3★), ale przy przyszłych półkach warto trzymać alejkę z dala od słupków.
- W Full przedmioty alejki po wybuchu spadają do morza i klatki zaliczeń na trasie W przesuwają się względem Lite o 2–4 klatki. Kontakty, zaliczenia na strzał i gwiazdki są te same.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_167.tar.gz](boardwalk_level_167/receipts_167.tar.gz) (SHA-256 `fe7e79b4cc8fbeb1710f8028809b2a333e1243b3d6abe5449037c29ff07a78da`, 616 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `b1.py`–`b11.py`, `d1.py`, `d2.py`, `lib.py`, skrypty `cands.py`, `rs.py`, `gr.py`, `gs.py`, `distance.py` oraz skrypty budowania, siatek i pomiarów `bld.sh`, `probe.sh`, `rnd.sh`, `dist.sh`, `g2.sh`–`g7.sh`, `dtop.sh`, `forced.sh`, `tr.sh`, `modes.sh`, `m.sh`, `solve.sh` i `stab.sh`; pozostałe pliki `lab/` przejęto z laboratorium 166), fiksy `fixtures/level_9701.json`–`level_9824.json`, skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent167/`) i surowe wyniki `runs/` (siatki, solwer, stabilność, losowe i wymuszone trasy, trzy trasy w trzech trybach, `dist167.json`, `replay_all.log`, `ci.log`, kadr `r167.png`). Kadr kandydata 9823 pominięto, bo jest identyczny z `r167.png` poza numerem poziomu. Polecenia z `tools/agent167/` uruchamiano w repozytorium laboratorium (`/tmp/agent167/repo`). Do diagnozy solwera na 9814 kopia `tests/gameplay/support/solver.gd` w laboratorium dostała jedną linię wypisującą stany wiązki; przed pomiarami 167 przywrócono oryginał.

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent167/measure.gd -- 167 "-0.23,2.5,-0.25;0.72,1.1,0.55;-0.75,1.0,0.575" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent167/rnd.gd -- 167 80 101 "0.72,1.1,0.55" 1
SOLVE_REAL=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 167 167 /tmp/solve167
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 167 167
```
