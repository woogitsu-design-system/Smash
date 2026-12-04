# Boardwalk Alleys 169 · Turn the Gate (lab 13234)

Kandydat laboratoryjny 13234 został poziomem 169 „Turn the Gate”, dziewiątym na stronie „Boardwalk Alleys” („Alejki na molo”, id `boardwalk_alleys`). Lista produktów i `platform` (z `turn_step_degrees` 90) w `level_169.json` są identyczne z `level_13234.json`. Różnią się tylko pola `id`, `title` i `design`. Projekt świata jest w [boardwalk_alleys.md](../research/boardwalk_alleys.md), a poprzedni poziom w [boardwalk_level_168.md](boardwalk_level_168.md).

Wszystkie pomiary wykonano w Godot 4.6 stable na Linuksie (headless, `--fixed-fps 60`, Jolt). Laboratorium powstało na drzewie roboczym z HEAD `910ba0d` (168 poziomów); `main` po scaleniu PR #109 (`59cab72`) ma te same dane poziomów. Każdy przebieg startował w świeżym świecie. Żaden pomiar nie pochodzi z telefonu.

## Układ i decyzja

Poziom 168 miał obrotnicę z decyzją „teraz albo nigdy”: słoik chował się po dwóch obrotach. Poziom 169 ma te same zwykłe kule i obrotnicę 90° po każdym strzale, który nie kończy poziomu, ale odwrotną decyzję: „poczekaj na obrót”. Strzały padają przy 0°, 90°, 180° i 270°.

- **Z prawej z przodu** stoi liczący się słoik dżemu p01 (0,72; 0,55), a za nim w osi działa liczące się puszki p02 (0,68; 0,15) i p03 (0,68; −0,25). Słoik jest bramą: zatrzymuje kulę przed puszkami.
- **Z przodu w poprzek stołu** (z 0,55) stoją liczące się kubeł popcornu p04 (x −0,25) i wata cukrowa p05 (x 0,20). Słoik p01 zamyka ten rząd z prawej. Przy 90° rząd stoi w osi działa (x 0,55): popcorn z przodu, wata w środku, słoik z tyłu.
- **Między rzędem a puszkami** stoi nieliczący się murek (0,34; 0,08): żelazny odważnik i dwa worki z piaskiem, wszystkie obrócone o 90°. Przy 180° jest ścianą alejki obok puszek, a przy 90° stoi za rzędem, poza jego linią.
- **Z tyłu z lewej** stoi nieliczący się słup (−0,75; −0,35): trzy żelazne odważniki i dwie kostki lodu. Na nim stoją liczące się tuba żelków p14 i słoik pomarańczowy p15 (góra na y 3,52).

Cel to `count(7)`. Poziom ma 5 zwykłych kul, a progi to 3★ ≤ 3 i 2★ ≤ 4. Nie ma chronionego przedmiotu ani porażki od jednego strzału.

Siatki celowań zmierzono w Lite na 13234 (te same produkty co 169):

- **Słoik przy 0°.** 15 z 20 celowań zabiera tylko słoik, 5 nic. W gęstej siatce 195 celowań (x 0,55–0,90, y 0,84–1,20) żadne nie zabrało słoika z obiema puszkami; 4 zabrały słoik z tylną puszką. 25 celowań nad słoik (y 1,30–1,68) nic nie zaliczyło.
- **Rząd w osi (90°).** Po otwarciu wieżą jedna kula zabiera popcorn, watę i słoik: 15/15.
- **Puszki w osi (180°).** Po wieży i rzędzie jedna kula zabiera obie puszki: 15/15.
- **Wieża.** 12 z 18 celowań zabiera tubę i słoik, 6 wysokich tylko słoik.
- **Rząd w poprzek (0°).** W siatce 192 celowań (x −0,75…0,80, y 0,90–1,32, płaszczyzna z 0,55) żadne nie zabrało dwóch przedmiotów rzędu, rzędu ze słoikiem ani obu puszek. Słoik z jedną puszką: 2 celowania. Przedmioty wieży: 4 celowania (niskie odbicia od stołu), bez niczego więcej.

Trasa na 3★ jest jedna: wieża przy 0°, rząd ze słoikiem przy 90°, puszki przy 180°. Otwarcie słoikiem (nawyk z 163: „najpierw zdejmij słoik”) albo przedmiotem rzędu zostawia wieżę na czwarty strzał, więc wynik to najwyżej 2★.

## Jak powstał układ

Fiksy mają numery 12001–13234 (`layout_tool.py` przyjmuje dla laboratorium tylko numery od 9000, a bloki 9xxx zajęły wcześniejsze laboratoria). Receptury `b1.py`–`b16.py` są w `lab/`. Przeglądy odległości `b3.py`, `b4.py`, `b6.py` i `b12.py` (12100–12449, 12600–12791, 12900–13139) odtwarza `lab/bld.sh`; w archiwum są tylko wyniki `d*.txt`.

| Lab | Układ | Wynik pomiaru | Werdykt |
| --- | --- | --- | --- |
| b1, b2 12001–12024 | Płaski stół: brama, rząd, pojedynczy słoik; potem słoik na słupie pośrodku | 12001: trasa na 3★ i trasa 2★ działają, słoik dżemu zatrzymuje kulę 4/4. Odległość 0,13–0,28 | Mechanika działa, odległość za mała |
| b3, b4, b6 | Przegląd typów: słup z lodu lub odważników, kolumna z pianek | Słup z lodu i pianki do 0,33 | Słup z lodu |
| b5 12501 | Kolumna z galaretek, słup z lodu pośrodku | Galaretki przy 180° całe tylko 5/15; przedmioty rzędu przewracają słup | Odrzucone |
| 12668, 12676, 12801, 12803 | Słoik pomarańczowy przed piankami, słup z dwóch odważników i trzech kostek lodu | 20/20 tylko słoik, rząd 10/15, ale kula przez przerwę między watą a słoikiem trafia pianki: 15–16 ze 192 | Kolumna szersza niż brama odpada |
| b8 12811–12820 | Wąskie puszki za słoikiem, słup z lewej | Przedmioty rzędu wpadają w puszki: 24 ze 192 (12813) | Potrzebny murek |
| b9–b11 12821–12845 | Murek z odważnika i worków między rzędem a puszkami | 12833: rząd 15/15, puszki 15/15, ale strzał w popcorn zrzuca też słoik ze słupa (1/192). 12842 (trzy odważniki pod lodem): 0/192 | Słup z trzech odważników |
| b12 12900–13139 | Przegląd odległości wokół 12842 | 12924 (murek trzy warstwy): 0,323 | 12924 |
| 12924 | Pełny zestaw | Puszki za słoikiem pomarańczowym (0,5 m) niewidoczne z działa (`r12924.png`). Solwer: FAIL we wszystkich trzech trybach (najlepiej 5/6): otwarcie wieżą dawało jedno zaliczenie, tyle co słoik | Odrzucone |
| b13, b14 13201–13216 | Słoik dżemu jako brama (puszki widać nad nim), dwa przedmioty na wieży | 13211: solwer PASS w trzech trybach, ale niskie celowanie w lewy dół słoika zabiera słoik z obiema puszkami: 1 ze 195 | Taran |
| b15, b16 13221–13234 | Odstęp i przesunięcie puszek | Puszki dalej z tyłu (13221, 13222): nadal 1 taran. Puszki w prawo (13231, 13232): tarany i puszki bez słoika. Puszki 0,04 m w lewo od środka słoika (13234): 0 ze 195 | **Kandydat 13234** |

W archiwum są fiksy w wersji końcowej (bez przeglądów). Odległości liczył `lab/distance.py` (kampania 1–168 z HEAD), a przeglądy `lab/dfast.py`.

## Solwer i losowe trasy

- Solwer (`slow_solvability.gd`) na 169 wygrał we wszystkich trzech trybach w trzech strzałach. Lite: (−0,75; 2,48; −0,35) → (0,55; 1,04; 0,25) → (−0,68; 1,06; 0,25). Real-scene: (−0,75; 3,12; −0,35) → (0,44; 1,04; 0,25) → (−0,68; 1,06; −0,15). Wiązka 6: (−0,63; 2,48; −0,35) → (0,66; 1,04; 0,25) → (−0,68; 1,06; −0,15). Każde otwarcie trafia wieżę (górną kostkę lodu albo słoik) i zalicza oba przedmioty z jej szczytu. Drugi strzał to rząd ze słoikiem, trzeci to puszki. Na 13234 wynik był taki sam.
- 200 losowych tras na 13234 bez wymuszonego otwarcia, z celowaniem tylko w liczące się przedmioty: 11 na 3★, 19 na 2★, 32 na 1★, 138 bez gwiazdek. Wszystkie trasy na 3★ zaczynały się od wieży. 200 tras z celowaniem we wszystkie przedmioty: 0 na 3★.
- Wymuszone złe otwarcia na 13234, po 80 losowych kontynuacji, osobno z celowaniem w liczące się przedmioty i we wszystkie (11 × 80 × 2 = 1760 tras): słoik (0,72; 0,97; 0,55), wysoko w słoik (0,72; 1,1; 0,55), nisko w lewy dół słoika (0,65; 0,9; 0,55), nad słoik (0,72; 1,4; 0,55), popcorn (−0,25; 1,04; 0,55), góra popcornu (−0,25; 1,3; 0,55), wata (0,2; 1,06; 0,55), przerwa między watą a słoikiem (0,45; 1,1; 0,55), góra murka (0,34; 1,6; 0,08), stół (0,0; 0,85; 0,3) i pudło (1,9; 4,4; 0). Wynik to 0 tras na 3★.
- Po złym otwarciu 2★ zostało osiągalne po każdym z jedenastu otwarć (kontynuacje z celowaniem w liczące się przedmioty): lewy dół słoika 22/80, murek 18/80, słoik 12/80, wysoko w słoik 11/80, nad słoik 10/80, popcorn 9/80, góra popcornu 9/80, pudło 9/80, stół 17/80, wata 5/80, przerwa 5/80.

## Trasy w trzech trybach

Celowania w zapisie binary32: wieża (−0,75; 2,85; −0,35) to `-0.75, 2.8499999046325684, -0.3499999940395355`, rząd przy 90° (0,55; 1,04; 0,25) to `0.550000011920929, 1.0399999618530273, 0.25`, puszki przy 180° (−0,68; 0,96; 0,25) to `-0.6800000071525574, 0.9599999785423279, 0.25`. Otwarcie słoikiem (0,72; 0,97; 0,55) to `0.7200000286102295, 0.9700000286102295, 0.550000011920929`, otwarcie popcornem (−0,25; 1,04; 0,55) to `-0.25, 1.0399999618530273, 0.550000011920929`, rząd przy 90° po popcornie (0,55; 1,06; −0,2) to `0.550000011920929, 1.059999942779541, -0.20000000298023224`, a wieża przy 270° (0,35; 2,85; −0,75) to `0.3499999940395355, 2.8499999046325684, -0.75`.

| Trasa | Pierwsze kontakty (klatka Lite / Full) | Zaliczenia na strzał (klatki Lite / Full) | Wynik (Lite, Full, Full z HUD) |
| --- | --- | --- | --- |
| A: wieża → rząd (90°) → puszki (180°) | p14 (39/39), p04 (165/164), p03 (270/269) | p14, p15 (105, 106 / 104, 105); p01, p05, p04 (208, 214, 222 / 200, 213, 221); p02, p03 (331/330) | 3★, 3 strzały |
| W: słoik → rząd (90°) → puszki (180°) → wieża (270°) | p01 (33/33), p04 (153/153), p03 (240/240), p13 (353/353) | p01; p05, p04; p02, p03; p15, p14 (p14 418/419) | 2★, 4 strzały |
| X: popcorn → wata i słoik (90°) → puszki (180°) → wieża (270°) | p04 (32/32), p05 (124/124), p03 (235/235), p13 (350/350) | p04; p01, p05; p02, p03; p15, p14 (p15 414/413) | 2★, 4 strzały |

Wszystkie trzy trasy dały w Lite, Full i Full z HUD te same pierwsze kontakty, te same zaliczenia na strzał i te same gwiazdki. Full i Full z HUD mają identyczne klatki. Na trasie A w Full przedmioty wieży są zaliczone 1 klatkę wcześniej, słoik z drugiego strzału 8 klatek wcześniej (spada do morza), a późniejsze kontakty i zaliczenia 1 klatkę wcześniej. Na trasach W i X jedno zaliczenie czwartego strzału przesuwa się o 1 klatkę, a reszta jest identyczna. Takie przesunięcie od wody scenerii znamy z 161 i 163–168.

## Stabilność, podobieństwo, czytelność i integracja

- Oba ścisłe okna stabilności (`LAB_STRICT_SETTLE=1`, 3,5 s i 20 s) przeszły na 13234 i na 169. Maksymalne przesunięcie wyniosło 2,12 mm, przechylenie 0,08°. Nic nie zostało uszkodzone ani usunięte.
- `distance.py` (168 poziomów z HEAD) dla `level_169.json`: brak identycznego lub lustrzanego układu. Najbliższe w kampanii są 163 (0,334), 166 (0,339), 107 (0,344), 134 (0,347) i 124 (0,349). Do poziomów świata: 161 0,492, 162 0,509, 164 0,417, 165 0,448, 167 0,373, 168 0,362.
- Kadr Mobile (`runs/r169.png` w archiwum, `tools/gameplay/render_level.sh 169`): z lewej z tyłu wysoka wieża z trzech granatowych odważników i dwóch niebieskich kostek lodu, na niej tuba żelków i żółty słoik pomarańczowy. Z przodu czerwono-biały kubeł popcornu i wata cukrowa, za watą jasne worki murka. Z prawej z przodu niebieski słoik dżemu, a nad nim widać górę czerwonej i turkusowej puszki (`runs/r169_zoom.png`). Widać wszystkie siedem liczących się przedmiotów. Licznik pokazuje 0/7 i pięć zwykłych kul. Wcześniejszy kandydat 12924 ze słoikiem pomarańczowym jako bramą zasłaniał puszki całkowicie (`runs/r12924_zoom.png`).
- Receptura `level(169, "boardwalk", "Turn the Gate", count(7), 5, (3, 4), …, turn_step_degrees=90)` w `tools/gameplay/level_recipes.py`. Pełny `layout_tool.py build` zapisał `level_169.json` i dopisał 169 do `level_plan.json` i `index.json`. Żaden inny plik poziomu się nie zmienił.
- `data/worlds.json`: zakres `boardwalk_alleys` to teraz [161, 169].
- `tests/gameplay/solutions.json`: nowy wpis 169 to trasa A z wartościami binary32 (`sims` 0). Przed wpisaniem hasha odtworzono wszystkie zapisane rozwiązania (`slow_solutions_replay.gd -- all`). Wynik: 169 zwycięstw na 3★ w 785 strzałach, 0 porażek i jeden nieaktualny hash (169). Fizyka `a143328fb2b1068f` się nie zmieniła. Hash `bb178df1d320e289` wpisano ręcznie. Potem `level_hashes.gd` podał 169 aktualnych hashy.
- Testy: `test_data.gd` sprawdza zakres [161, 169]. `test_progression.gd`: wygrana na 168 prowadzi teraz do 169 i nie kończy strony. Nowy test `test_boardwalk_alleys_continues_after_level_168` sprawdza stary zapis ze stroną [161, 168] i ukończonym 168: gra wznawia się na 169, powtórka 168 wraca do 169, a wygrana na 169 kończy obecną stronę. `test_menus.gd` sprawdza zapis z ukończonym 168: mapa zostaje na stronie Boardwalk Alleys, wybiera grywalny 169, 161–168 są ukończone, 169 bieżący, a dalsze poziomy zablokowane.

Wyniki pełnego zestawu (`tools/sandbox.sh agent169 import && tools/ci/run_tests.sh /tmp/ssbox/agent169`):

| Grupa | Wynik |
| --- | --- |
| 16 zestawów Godota | wszystkie PASS |
| Testy jednostkowe | 94/94, 1160 asercji |
| Menu | 606 sprawdzeń, 0 błędów |
| Katalog produktów | 4597 PASS |
| Stabilność (zestaw CI) | 169 poziomów, 0 błędów |
| Python `tests/gameplay` | 102 testy OK |
| Python `tests/ci` | 5 testów OK |

## Otwarte kwestie

- Słoik dżemu jako brama nie jest szczelny w każdym wariancie: przy puszkach za prawą połową słoika albo dalej z tyłu niskie celowanie w lewy dół słoika zabierało słoik z obiema puszkami (1–3 ze 195). Na 169 (puszki 0,04 m w lewo od środka słoika) żadne ze 195 celowań tego nie zrobiło, a 4 zabrały słoik z tylną puszką (to nie daje 3★). To granica, której nie warto przesuwać.
- Wieża ma na szczycie lód. Niskie strzały odbite od stołu czasem zrzucają z niej przedmioty (4 ze 192 celowań w rząd, nic więcej nie zaliczają); to otwarcie wieżą, nie ucieczka z decyzji. Solwer z wiązką 6 otwierał tak na 13211.
- Wysokie celowania w wieżę zabierają tylko górny słoik (6 z 18). Tuba żelków zostaje wtedy na lodzie i trzeba na nią osobnej kuli.
- W Full słoik dżemu z rzędu spada do morza i klatki zaliczeń przesuwają się względem Lite o 1–8 klatek. Kontakty, zaliczenia na strzał i gwiazdki są te same.
- Nie było testu na Androidzie ani iOS.

## Odtworzenie

Archiwum [receipts_169.tar.gz](boardwalk_level_169/receipts_169.tar.gz) (SHA-256 `24ddf44e4339c06b4731bcd33e0ecf04f3e8a66e106bfc11c5b4615bf3fd9b4e`, 265 plików w `SHA256SUMS`) zawiera `NOTES.md`, narzędzia z `lab/` (receptury `b1.py`–`b16.py`, `lib.py`; skrypty `plib.py`, `pr.py`, `bat.py`, `lat.py`, `hd.py`, `rs.py`, `distance.py`, `dfast.py`, `bld.sh`, `probe.sh`, `rnd.sh`, `tr.sh`, `dist.sh`, `dfast.sh`, `forced.sh`, `runforced169.sh`, `modes.sh`, `m.sh`, `solve.sh`, `stab.sh`; pozostałe skrypty przejęto z laboratorium 168), fiksy `fixtures/` w wersji końcowej (bez przeglądów odległości), skrypty Godota `tools/` (`measure.gd`, `probe.gd`, `rnd.gd`, `trace.gd`, w laboratorium pod `res://tools/agent169/`) i surowe wyniki `runs/` (siatki `bat*`, `lat*`, `hd*`, przeglądy odległości `d*.txt`, solwer, stabilność, losowe i wymuszone trasy, trzy trasy w trzech trybach, `dist169.json`, `replay_all.log`, `level_hashes.log`, `ci.log`, logi testów Pythona, kadry `r169.png`, `r169_zoom.png` i wycinek `r12924_zoom.png`). Polecenia z `tools/agent169/` uruchamiano w repozytorium laboratorium (`/tmp/agent169/repo`).

```sh
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent169/measure.gd -- 169 "-0.75,2.85,-0.35;0.55,1.04,0.25;-0.68,0.96,0.25" fullhud A
tools/sandbox.sh <box> run --fixed-fps 60 -s res://tools/agent169/rnd.gd -- 169 80 101 "0.72,0.97,0.55" 1
SOLVE_REAL=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd -- 169 169 /tmp/solve169
LAB_STRICT_SETTLE=1 LAB_LONG_SETTLE=1 tools/sandbox.sh <box> run --fixed-fps 60 -s res://tests/gameplay/test_stability.gd -- 169 169
```
