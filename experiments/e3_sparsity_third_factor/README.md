# E3 — rzadkość kodu DG jako trzeci czynnik uczenia

> **2026-12-20:** ten plik opisuje E3 (stan z 2026-11-08). Eksperymenty do artykułu ECAI (E5, E6): [prereg.md](prereg.md) sek. 8 i [wyniki_szczegolowe.md](wyniki_szczegolowe.md) sek. 13–19;
> plan: [PLAN_PUBLIKACJI.md](../../article/PLAN_PUBLIKACJI.md). Skrypty `run_e*.sh` są w `runners/`; uruchamiać z tego folderu: `./runners/run_e52.sh …`.

*Stan: 2026-11-08. Wszystkie eksperymenty E3.0–E3.22 są policzone i opisane; w tle nic się nie liczy.
**Kolejny krok to decyzja o tezie i miejscu publikacji (sek. 7).** Kolejność prac w projekcie: [STATUS.md](../../STATUS.md) sek. 4.*

| plik | co zawiera | kiedy czytać |
|---|---|---|
| **README.md** (ten) | pytanie, odpowiedź, werdykty, mechanizm, dalsze kroki, model w skrócie | najpierw |
| [results.md](results.md) | każdy wykres z objaśnieniem, słowniczek (czytniki, ACC, BWT) | przed spotkaniem, przy pisaniu |
| [wyniki_szczegolowe.md](wyniki_szczegolowe.md) | wszystkie tabele liczb (sek. 12–12x) | gdy potrzebna konkretna liczba |
| [prereg.md](prereg.md) | hipotezy i kryteria zapisane przed uruchomieniem (sek. 2, 6–6x) | przy ocenie werdyktu |
| [literatura.md](literatura.md) | przegląd literatury, zderzenie z wynikami, sek. 14: podsieci, SupSup, replay | przy pisaniu |
| [archiwum_plan.md](../../archive/docs/archiwum_plan_e3.md) | plan z 2026-10-12, decyzje Q1–Q9, implementacja E3.0 | rzadko |

Kod powstaje tylko w `snn_separation`; repo `snn_stdp_vs_surrogate_gradient` jest co
najwyżej źródłem danych (MNIST) i nie jest modyfikowane. W PLAN_BADAWCZY „E3” oznaczało
niezbudowany eksperyment Sobol/LHS — on nazywa się teraz „E3-S”.

---

## 1. Pytanie

Hamowanie toniczne `K` ustawia jednym skalarem, jaki odsetek **f** neuronów warstwy DG
odpala na bodziec (STATUS sek. 3.3–3.4). E3 zamienia tę zmienną w zmienną sterowaną:

> **Czy sterowanie gęstością kodu sygnałem nowości zmniejsza zapominanie przy uczeniu
> kolejnych zadań bardziej niż ta sama średnia gęstość ustawiona na stałe?**

Nowość to drugi trzeci czynnik obok nagrody: nagroda decyduje, *czy* zmienić wagi, nowość
— *ile neuronów* koduje bodziec, czyli gdzie nauka zostawia ślad. Zadanie główne:
Split-MNIST class-incremental (5 zadań po 2 cyfry, jeden czytnik 10-klasowy, bez
informacji o granicach zadań); drugie: separacja wzorców w modelu `dg_core`.

## 2. Odpowiedź (2026-11-08; korekta 2026-11-09)

> **2026-11-12 — nowy kierunek artykułu ML:** „dekorelacja, nie rozrzedzenie” — plan i pilotaże w [article/PLAN_PUBLIKACJI.md](../../article/PLAN_PUBLIKACJI.md) sek. 3, liczby pilotaży w wyniki_szczegolowe.md sek. 14.

> **Korekta 2026-11-09 (E4.1b, E4.1c; wyniki_szczegolowe.md sek. 13c–13d).** Punkt 1 jest wycofany jako efekt nowości.
> - Względem kontroli momentu (ten sam przebieg f przesunięty o pół zadania) oba filary odwracają znak na Split-MNIST:
>   - rgate × rzadziej: −0.004;
>   - delta × gęściej: −0.02 do −0.05.
> - Zyski względem stałego f są prawdziwe, ale biorą się ze zmienności f w czasie, nie z synchronizacji z nowością.
> - Na Split-CIFAR-100 synchronizacja pomaga delcie i rgate × rzadziej (do +0.065), na Split-MNIST nie. Spójnego efektu nowości brak.
> - Pułapka nr 4: kontrole tej samej średniej i tego samego poziomu oceny nie kontrolują zmienności f.

1. **Kierunek korzystnego sterowania zależy od reguły uczenia.** Przy regule tylko wzmacniającej (`rgate`) pomaga „nowość → rzadziej”,
   przy regułach z osłabianiem (delta; R-STDP kierunkowo) — „nowość → gęściej”. Odporne na 6 architektur i rozmiar warstwy 1k–20k
   (E3.5, E3.12), stoi po kontroli poziomu oceny na 20 sieciach (E3.18). Znak odwraca już niewielkie osłabianie (λ = 0.25, E3.8).
   **Efekt dotyczy starych zadań** (rgate +0.014, delta +0.05…+0.06); rgate × „rzadziej” kosztuje ACC.
2. **Mechanizm: równowaga między starymi a nowymi klasami, nie ochrona wiedzy.** Przy osłabianiu wiedza o starych klasach zostaje
   (wybór z 2 klas 83–92%), ale wygrywają wyjścia nowych (E3.9). Prosta korekta wyjść (WA) zastępuje sterowanie (E3.10, E3.16).
3. **Nie znaleźliśmy warunków, w których sterowanie daje lepszą sieć niż proste metody** — przy k-WTA, rekrutacji neuronów, sieciach
   głębokich (backprop), 4 scenariuszach uczenia ciągłego i 3 zbiorach (E3.12–E3.22). Podsieci przydzielane nowością biją EWC bez bufora
   (domain-IL, MNIST i Fashion-MNIST), ale **replay wygrywa wszędzie**, a idea jest już opisana (SupSup).
4. **Pułapki pomiaru zmieniały nasze wnioski:** brak kontroli tej samej średniej rzadkości (E3.3), ocena na innym poziomie rzadkości
   (E3.6x — **wynik wycofany**), BWT nagradzające słabsze uczenie (sek. 12q w wyniki_szczegolowe.md).
5. **Metodologia (wcześniej):** optimum rzadkości dla uczenia leży przy f ≈ 10–25%, a dekorelacja go nie widzi (E3.1); o zapominaniu
   bardziej niż rzadkość decyduje reguła czytnika, a globalny próg nie wyrównuje aktywności między wzorcami (E3.0, E3.4).

## 3. Werdykty

> **Uwaga z 2026-11-05:** BWT nagradza też słabsze uczenie. Rozbicie na „nauka” i „stare na końcu” (wyniki_szczegolowe.md sek. 12q) zostawia kierunki z E3.5, ale wielkości efektów w BWT są zawyżone. Od E3.16 miary główne to stare zadania na końcu i ACC.

Kryteria: [prereg.md](prereg.md); liczby: [wyniki_szczegolowe.md](wyniki_szczegolowe.md);
wykresy: [results.md](results.md). „Δ” = BWT(modulacja) − BWT(stałe f o tej samej średniej);
> 0 znaczy, że modulacja zapomina mniej.

| exp. | pytanie | wynik | fig. |
|---|---|---|---|
| E3.1 | czy dokładność ma optimum w f, a dekorelacja rośnie do ciszy? (H-E3a) | ✅ 4/4 kombinacje, 5/5 sieci; optimum 10–25%, spadek trwa do f = 90% | 1 |
| E3.2 | czy hamowanie fazowe przy stałym f nie zmienia dokładności? (H-E3b) | ❌ obniża ją (6/8 testów) | 2 |
| E3.3 | czy „nowość → rzadziej” zapomina mniej niż stałe f? (H-E3c) | ❌ zapomina **więcej** (R-STDP, delta; dwa zestawy sieci) | 3, 4 |
| E3.3 | rzadkość vs tempo uczenia (H-E3d) | ❌ bez różnicy | 3 |
| E3.3 | czy „nowość → gęściej” zapomina mniej? (H-E3e, potwierdzenie na sieciach 5–9) | ⚠️ kierunek 8/8, kryterium niespełnione dla Izhikevich × R-STDP | 3 |
| E3.4 | kod czy reguła decyduje o zapominaniu? | reguła; DG bez wyrównania aktywności przegrywa z k-WTA | 5 |
| E3.5 | czy obalenie H-E3c jest ogólne? | ❌ nie — przy `rgate` „rzadziej” pomaga w 12/12 komórkach, przy R-STDP/delcie szkodzi w 24/24 | 7 |
| E3.6 | to samo na zadaniu separacji (`dg_core`, stara kalibracja) | kierunek zależy od reguły i R_in (3/9 zgodnych z obaleniem) | 8 |
| E3.6x | to samo na modelu skalibrowanym do skrawka | ❌ **wycofane 2026-11-05:** wzór zależny od R_in to efekt poziomu oceny (sek. 12s) | 9 |
| E3.8 | dlaczego reguła? („rozcieńczanie szkody”) | ❌ rozcieńczania nie ma; λ = 0.25 osłabiania już odwraca znak | 10 |
| E3.7 | czy zasada przenosi się na warstwę ukrytą (AGREL)? | ⚠️ nierozstrzygające — obie wersje zapominają całkowicie | 11 |
| E3.9 | przy osłabianiu: zniszczenie wag czy przewaga nowych klas? | ✅ przewaga nowych klas; „gęściej” ogranicza przejmowanie (delta ✅, R-STDP: kierunek zgodny, p = 0.16) | 12 |
| E3.7b | warstwa ukryta bez osłabiania heterosynaptycznego | ⚠️ formalnie nierozstrzygające (uczą się 2/6 wariantów); w uczącym się (pule na klasę) zasada obowiązuje 20/20 | 13 |
| E3.9h | wspólna warstwa ukryta: przewaga czy zniszczenie? | zniszczenie (w obrębie zadania 0.61–0.67, losowo 0.50) | — |
| E3.10 | czy sterowanie daje coś ponad korektę przechylenia WA? | ⚠️ wg kryterium tak (4/4), ale: przy delcie przewaga znika względem kontroli poziomu oceny; przy R-STDP WA szkodzi, więc porównanie nie rozstrzyga | 14 |
| E3.11 | potwierdzenie na sieciach 5–9 | E3.9 ✅; E3.5 5/6 (rgate ✅ 20/20; LIF × R-STDP za słabo) | — |
| E3.12 | k-WTA: nowość steruje liczbą aktywnych (4 czytniki × N 1k–20k) | kandydaci tylko R-STDP × „gęściej”; na nowych sieciach (E3.15) nie przechodzi drugiego zadania | 16 |
| E3.13 | rekrutacja rzadko używanych neuronów | ❌ 0 kandydatów | 16 |
| E3.14 | sieci głębokie (backprop, 1–3 warstwy) | CE maskowana × 1 warstwa × „rzadziej”: zysk na starych zadaniach na MNIST i Fashion-MNIST, nie na CIFAR-10; pełna CE zapomina wszystko | 16 |
| E3.16 | czy korekta wyjść (WA) zastępuje sterowanie przy CE maskowanej? | ✅ zastępuje (MNIST, CIFAR-10); Fashion-MNIST nie rozstrzyga | — |
| E3.17–E3.19 | inne scenariusze; podsieci przydzielane nowością; warianty | podsieci w domain-IL: ACC +0.13…+0.17 względem stałego kodu, bez etykiet zadań; w class-IL i task-IL nie | 17 |
| E3.18 | kontrola poziomu oceny dla E3.5 | ✅ zasada kierunku stoi (rgate, delta); R-STDP za niespójnie — **zrewidowane przez E4.1c** | 15 |
| E4.0 | środowisko Split-CIFAR-100 + 10 metod odniesienia | ✅ test poprawności 5/5 (BiC 0.56, ER 0.54, CE maskowana bez bufora 0.52) | 13 |
| E4.1 | zasada kierunku na Split-CIFAR-100 | ❌ nie przechodzi; kontrole dają przeciwne wnioski | 13 |
| E4.1b | kontrola momentu (przebieg f przesunięty), CIFAR-100 | moment się liczy; „rzadziej” pomaga albo jest neutralne dla wszystkich reguł (delta +0.065) | 13 |
| E4.1c | kontrola momentu na Split-MNIST (ustawienie E3.18) | ❌ zasada kierunku wycofana jako efekt nowości: rgate i delta odwracają znak | 13 |
| E3.19c | podsieci, nowe sieci 15–19 | ✅ MNIST, Fashion-MNIST; CIFAR-10 tylko przy innym udziale jednostek | 17 |
| E3.21 | podsieci a replay | ❌ ER (200 i 1000 przykładów) wygrywa wszędzie; połączenie szkodzi | 17 |
| E3.22 | podsieci w class-IL (detektor przez dopasowanie), sieci 15–19 | ❌ 1/6 komórek; ER lepszy o 0.26–0.49 | 17 |

## 4. Mechanizm — obraz na dziś

| sieć / reguła | jak zapomina | korzystny kierunek przy nowości | przez co działa |
|---|---|---|---|
| czytnik liniowy z osłabianiem (R-STDP, delta) | przewaga nowych klas; wiedza zostaje | gęściej | mniej obrazów przejmuje ostatnie zadanie |
| czytnik bez osłabiania (`rgate`), CE maskowana, pule na klasę | mało, błędy bez przechylenia | rzadziej | stare klasy zyskują, ostatnie zadanie traci |
| wspólna warstwa ukryta, pełna CE | zniszczenie reprezentacji | brak — sieć i tak nie pamięta | — |

W każdym zmierzonym przypadku sterowanie przesuwa równowagę stabilność–plastyczność; prosta korekta wyjść robi to samo.
Otwarte: **dlaczego** kierunek odwraca się z regułą. **Korekta 2026-11-09:** kolumna „korzystny kierunek” opisuje wpływ zmienności f w uczeniu, nie sygnału nowości (E4.1c).

## 5. Ograniczenia

- Mała skala: MNIST, Fashion-MNIST, cechy CIFAR-10 (ResNet18); sieci 1–3 warstwy; jedna epoka na zadanie.
- Czytnik nie jest impulsowy; impulsowa jest tylko warstwa DG (E3.0–E3.11). E3.12–E3.22 używa k-WTA bez impulsów.
- Bardzo wiele porównań (kilkaset). Łagodzą to kryteria zapisane z góry i potwierdzenia na nowych sieciach (5–9, 10–14, 15–19), ale
  każdy pojedynczy wynik eksploracyjny trzeba czytać ostrożnie.
- Sieci głębokie: lr na brzegu siatki strojenia w części komórek; EWC: λ często na brzegu.
- `rgate`: η i f_gęsty (Izh. 50%) na brzegu siatki strojenia.
- E3.1: przy LIF i f = 90% hamowanie toniczne K ≈ −4 (strzelanie bez wejścia).

## 6. Model i metody w skrócie

**Warstwa DG** (`model.py`): 2000 neuronów Izhikevicha (parametry GC z `dg_core`) albo LIF;
każdy widzi 30 losowych pikseli; wejście Poisson 200 Hz × 1 mV, 100 ms, obraz znormalizowany
do stałej sumy jasności. `K` w równaniu napięcia, jeden skalar dla warstwy. Warstwa się
nie uczy, więc **kody liczymy raz** (`precompute_codes.py`, GPU): 70 000 obrazów × 17 poziomów
f (1–50%, tablica `K(f)` z bisekcji); f = 70/90% w osobnych plikach `*_hi`. Zgodność z
Brian2: `tests/test_e3_layer.py`.

**Czytniki** (`learning.py`; wejście ĉ = c/‖c‖, chyba że `_raw`):

| reguła | Δw | osłabia? |
|---|---|---|
| `rstdp` | η (R − R̄)(post − p) ĉ, wyjście losowane z softmax (REINFORCE) | tak |
| `delta` | NLMS z etykietą | tak |
| `rgate` | tylko przy nagrodzie: wagi do wybranego wyjścia + η ĉ, normalizacja kolumny; ε = 0.1, β = 20 | nie |
| `rmix` | `rgate` + przy pomyłce − λ η ĉ | λ |
| `fly` | FlyModel: + η c do klasy docelowej | nie |
| `rstdp_raw`, `delta_raw` | jak wyżej, bez normalizacji per obraz | tak |

**Regulator:** nowość = niepewność czytnika (`unc`), wygładzona (τ = 50 obrazów),
przeskalowana percentylami 5–95 z pilotażu; f przesuwa się w skali log między f_spoczynek
a f_nowość. **Dawka g ∈ [−1, 1]:** f_spoczynek = f_c·r^{g/2}, f_nowość = f_c·r^{−g/2},
f_c = √(f_gęsty·f_rzadki), r = f_gęsty/f_rzadki; g = +1 to „nowość → rzadziej”.
**Kontrola:** stałe f równe średniemu f zrealizowanemu przez modulację, ten sam przebieg
danych; wariant `matched_inv_evalrest` ocenia na tym samym poziomie co modulacja.

**Miary:** ACC (końcowa dokładność, średnia po 5 zadaniach), BWT (średni spadek dokładności
zadań 1–4 od chwili nauki do końca; 0 = nic nie zapomniano, −1 = wszystko). E3.9: dokładność
w obrębie zadania (wybór z 2 klas), część błędów → nowsze / ostatnie zadanie, dokładność po
wyrównaniu wyjść.

**Hiperparametry** (`hparams.json`, strojone na sieci 99, walidacja = ostatnie 10k obrazów
treningowych):

| | η (izh / lif) | f_gęsty / f_rzadki (izh) | (lif) |
|---|---|---|---|
| `rstdp` | 0.25 / 0.5 | 10% / 3% | 10% / 3% |
| `delta` | 0.05 / 0.05 | 20% / 5% | 25% / 6% |
| `rgate` | 0.01 / 0.01 | 50% / 12% | 12% / 3% |

**Warstwa ukryta** (`run_hidden.py`): 500 jednostek ReLU, AGREL (nagroda × sprzężenie od
wybranego wyjścia); warianty `agrel`, `agrel_pos` (E3.7), `pos_bound`, `pos_pool`,
`agrel_bound` (E3.7b) — opis w docstringu.

**Zadanie separacji** (`run_dgtask.py`): `dg_core` (200 GC + FS + HMC, Brian2), 10 prototypów
o podobieństwie R_in, uczone parami; `--regime exvivo` = model skalibrowany do skrawka
([../calib_exvivo/README.md](../calib_exvivo/README.md)).

## 6a. Otwarte pytania (żywa lista dla artykułu ML)

*Ostatnia zmiana: 2026-11-08.*

| # | pytanie | status |
|---|---|---|
| Q-ML1 | Czy sterowanie daje coś ponad korektę przechylenia wyjść? | **ZAMKNIĘTE: nie** (E3.10, E3.16) |
| Q-ML2 | Czy E3.5 i E3.9 powtarzają się na nowych sieciach? | **ZAMKNIĘTE: tak** (E3.11, E3.18) |
| Q-ML5 | Czy są warunki, w których sterowanie daje lepszą sieć? | **ZAMKNIĘTE: nie znaleźliśmy** (E3.12–E3.22) |
| Q-ML6 | Czy nowość może przydzielać podsieci bez etykiet zadań? | **ZAMKNIĘTE:** tak w domain-IL, ale replay lepszy, a idea znana (SupSup) |
| Q-ML7 | Czy wyniki to efekt poziomu oceny? | **ZAMKNIĘTE:** E3.6x tak (wycofane); E3.5 i CE maskowana nie |
| Q-ML3 | Dlaczego kierunek odwraca się z regułą uczenia? | **PRZEFORMUŁOWANE (E4.1c):** to nie efekt nowości; otwarte: jak zmienność f w uczeniu działa na różne reguły |
| Q-ML8 | Czy wyniki 1–4 z sek. 2 powtarzają się na większym zbiorze (Split-CIFAR-100)? | **ZAMKNIĘTE (E4.1, E4.1b):** zasada kierunku nie; moment sterowania tam działa, na MNIST nie |

## 7. Stan i decyzje (2026-11-08)

Eksperymentowanie jest zamknięte; dalsze rundy szukania zwiększałyby tylko liczbę porównań. **Decyzja do podjęcia z promotorem:**

| opcja | teza | ocena |
|---|---|---|
| **A (rekomendacja)** | „Kiedy sterowanie rzadkością nowością pomaga w uczeniu ciągłym: warunki i pułapki pomiaru” — wyniki 1–4 z sek. 2 | materiał jest; na ECAI szanse niskie bez większego zbioru; dobrze pasuje do TMLR albo warsztatu o uczeniu ciągłym |
| A + Split-CIFAR-100 | to samo, z wynikami 1 i 4 powtórzonymi na większym zbiorze | ok. 1–2 tygodnie obliczeń; poprawia szanse na ECAI |
| B | podsieci bez bufora (gdy nie wolno przechowywać danych) | wąska teza; wymaga porównania z SupSup |

Termin ECAI: 2027-01-20. **Plan eksperymentów pod ECAI (E4.0–E4.4): [plan_ecai.md](../../archive/docs/plan_ecai.md)** — skala (Split-CIFAR-100, TinyImageNet), metody odniesienia, audyt pułapek na metodach opublikowanych, model analityczny kierunku.

## 8. Pliki i uruchamianie

| plik | rola |
|---|---|
| `model.py`, `calibrate.py`, `tasks.py`, `learning.py` | warstwa DG, tablica K(f), MNIST/Split-MNIST, czytniki i regulator |
| `precompute_codes.py` | kody DG (GPU) → `results/codes/` |
| `run_static.py` | E3.1, E3.2, strojenie η |
| `run_split.py` | E3.3 (wszystkie warunki), pilotaż regulatora |
| `run_factorial.py` | E3.4 |
| `run_dose.py` | E3.5 (dawka–odpowiedź) |
| `run_dgtask.py` | E3.6, E3.6x |
| `run_mechanism.py` | E3.8 |
| `run_hidden.py`, `run_hidden_errors.py` | E3.7, E3.7b, E3.9h |
| `run_errors.py` | E3.9 |
| `run_wa.py` | E3.10 |
| `run_knobs.py` | E3.12, E3.13, E3.15 (k-WTA, rekrutacja; `--dataset`) |
| `run_deep.py` | E3.14, E3.16 (sieci głębokie, WA) |
| `run_scenarios.py`, `run_ctx.py` | E3.17–E3.22 (scenariusze, podsieci, replay) |
| `extract_cifar_features.py` | cechy CIFAR-10 (ResNet18) |
| `make_hparams.py`, `hparams.json` | hiperparametry |
| `analyze.py` → `results/summary.json` | wszystkie kryteria |
| `make_summary_figures.py` → `figures/` | fig. 0 (schemat sieci) i fig. 1–17 (śledzone w gicie) |
| `run_e3*.sh` | partie na klaster |

Klaster: `../hpc/e3_driver.sh` wysyła kolejne linie `../hpc/e3_queue.txt` na `plgrid-now`
(jedno zadanie naraz, 1 h, 16 CPU + 1 GPU, konto `plgdyplomanci8-gpu-a100`); kroki w linii
rozdzielone `;`, więc pętle tylko w skryptach `run_*.sh` (z `xargs -r`). Driver:
`pgrep -f "^/bin/bash ./e3_driver.sh"`; start: `nohup ./e3_driver.sh >/dev/null 2>&1 &`
z `experiments/hpc`.
