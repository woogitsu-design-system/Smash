# Alpine · szkice 151–153

Plansze poniżej służą do pracy poza indeksem kampanii. Źródło prób to `ed73aba3b31d4b088e6556da2c3df79ed33b4a6b`, a pomiary wykonano w Godot 4.6 stable na Linuksie.

| Szkic | Stan i kolejna próba | Materiały |
| --- | --- | --- |
| 151 · Crates Above and Below | Dodany do kampanii jako poziom 151, zob. [pomiary](alpine_level_151.md). Na 9270 gracz wybiera dwie z trzech skrzyń. Oba okna stabilności przeszły. Solwer znalazł 3★ po dwóch zwykłych strzałach w Lite i Full bez HUD. Następny pomiar sprawdzi, czy niskie i wysokie otwarcie zaliczają inne skrzynie oraz czy wspólny strzał kończy obie trasy. | [Układ i model](alpine_151_153_drafts/9270-static.tar.gz) · [Surowe testy i rozwiązania](alpine_151_153_drafts/9270-stock-receipts.tar.gz) · [Plan próby porównawczej](alpine_151_153_drafts/9270-opening-plan.tar.gz) |
| 152 · Cola and Carton | Szkic przeszedł kontrolę statyczną. Odsłonięcie tylnego celu przez trafienie przedniej butelki powtarza decyzję z poziomu 141. Zachowano wariant jako materiał porównawczy. | [Układ i statyczny odczyt](alpine_151_153_drafts/152-held-reveal.tar.gz) |
| 153 · Bottle Over Can | Model dwóch wysokości celowania w tylną butelkę przewiduje, że wyższy tor trafia butelkę, a niższy spotyka przednią puszkę. Piętnaście próbek powierzchni obrazu sprawdziło tę różnicę w modelu. Następny krok to osobny numer laboratoryjny, stabilność i pomiar rzeczywistych kontaktów oraz zaliczeń. | [Układ, celowania i model](alpine_151_153_drafts/153-static.tar.gz) |

Archiwa zawierają manifesty SHA-256. Po rozpakowaniu uruchom `sha256sum -c SHA256SUMS`. Dla archiwum surowych testów 9270 użyj `sha256sum -c PACKAGE-SHA256SUMS`. Dokumenty wewnątrz opisują odtworzenie i warunki każdej próby.
