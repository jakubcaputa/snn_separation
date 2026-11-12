# Kalibracja ex vivo, R_w i przewidywanie dla gabazyny

*Stan: 2026-10-31. Zrobione: kalibracja v1–v4 i przewidywanie zapisane 2026-10-27 (commit
`75ccd60`), przed analizą danych Oli i Kingi. Otwarte: wysłanie przewidywania i pytań do
prof. Błasiak (STATUS sek. 2 i 4).*

Skąd ten wątek: odpowiedź prof. Błasiak z 2026-10-22
([korespondencja](../../korespondencja/2026-10-22_odpowiedz_blasiak.md)) — kalibrować model
do skrawka (wejście = salwy z protokołu Madara, nie ciągłe tło 400 Hz), hamowanie toniczne
ma za dużą wagę względem fazowego (B1), obok dekorelacji mierzyć R_w.

## Stan w skrócie

| | dane Madara (GC, n = 7, bin 10 ms) | model (v4) |
|---|---|---|
| kontrola: częstotliwość GC | 3.0 Hz | 2.99 Hz |
| kontrola: R_w / R_b | 0.49 / 0.29 | 0.41 / 0.30 |
| kontrola: FS | 8.4 Hz | 9.6 Hz, FS odpalają przed GC |
| gabazyna 100 nM: ×częstotliwość GC | ×1.6 [1.3–11] | ×1.77 [1.36–2.76] |
| gabazyna: R_w / R_b | 0.80 / 0.55 | 0.71 / 0.54 |
| bursty GC | rosną po gabazynie | **brak** — GC modelu nie dają burstów |

**Warunek dopasowania:** w modelu gabazyna musi obniżać hamowanie fazowe FS→GC **i** toniczne
(o 30%). Gdy blokuje tylko fazowe, największy efekt w całej siatce v4 to ×1.41 (najlepsze
dopasowanie ×1.12). Albo więc 100 nM gabazyny w skrawku obniża też prąd toniczny GC, albo —
jeśli nie (Stell & Mody 2002: niskie stężenia go oszczędzają) — hamowanie fazowe w modelu
jest za słabe względem tonicznego, czyli dokładnie uwaga B1. To pytanie do prof. Błasiak.

**Przewidywanie** ([PREDICTION_gabazine.md](PREDICTION_gabazine.md); R_in 0.5 / 0.75 / 0.95,
5 i 10 powtórzeń): dla R_in 0.75 i 5 powtórzeń — częstotliwość GC ×1.82, R_w 0.42 → 0.75,
R_b 0.32 → 0.57, separacja R_in − R_b 0.44 → 0.19 (gorsza). Bursty: brak przewidywania.
Założenia do potwierdzenia z zespołem: protokół jak u Madara (P10Hz, 5 pociągów po 2 s),
100 nM gabazyny.

## Najlepszy punkt (`dg_core.exvivo.exvivo_best_config` + v4)

Salwa 20 mV (40 włókien/GC, każde z p_rel 0.6), PP→FS 0.5, FS→GC 2, GC→FS ≈ 0, FS→FS 1,
K_GC z V_rest = −76 mV (K = 6.24) ze zróżnicowaniem między GC (SD 2.5), τ IPSC 8 ms; bez tła.

## Czego nauczyła kalibracja (v1–v4)

1. **v1:** −30% FS→GC nie zmieniało częstotliwości GC (×1.01–1.05), bo **FS odpalały po GC**
   (10.4 vs 8–9 ms od salwy) — hamowanie fazowe było nie tylko za słabe, ale spóźnione.
   Mechanistyczna wersja uwagi B1.
2. **v2** (192 pkt): napęd PP→FS jako oś → FS przed GC, kontrola trafiona, ale gabazyna ×1.25
   i FS 19 Hz.
3. **v3** (162 pkt): GC→FS ≈ 0 i FS→FS 1–2 → kontrola zgodna we wszystkich miarach
   (strata 0.25); gabazyna dalej za słaba (najwyżej ×1.46).
4. **v4** (36 pkt): osie τ IPSC (8/15/25 ms), zróżnicowanie GC (SD 0/2.5/5), blok toniczny
   (0/0.3), FS→GC (2/4). Rozstrzyga blok toniczny; zróżnicowanie GC daje realistyczny rozrzut
   efektu między komórkami; dłuższe IPSC niewiele zmieniają (strata 0.043).

Model ex vivo jest używany w E3.6x (`run_dgtask.py --regime exvivo`).

## Cele z danych

Pełna tabela: `results/madar_targets.md` (bin 10 ms, 10 powtórzeń).

| | częstotliwość [Hz] | R_w | R_b |
|---|---|---|---|
| GC, wszystkie (n = 110) | 6.25 [1.87–8.41] | 0.38 [0.35–0.43] | 0.24 [0.17–0.31] |
| GC przed gabazyną (n = 7, R_in 0.76) | 3.04 [1.13–4.56] | 0.49 [0.37–0.54] | 0.29 [0.14–0.32] |
| GC po gabazynie 100 nM (te same 7) | 7.50 [4.29–8.98] | 0.80 [0.64–0.84] | 0.55 [0.32–0.58] |
| FS (n = 20) | 8.41 [7.09–9.19] | 0.35 [0.34–0.38] | 0.20 [0.15–0.25] |
| HMC (n = 18) | 8.42 [5.70–10.56] | 0.55 [0.36–0.69] | 0.23 [0.15–0.32] |

5 vs 10 powtórzeń (pytanie prof. Błasiak): na poziomie populacji różnice ≤ 0.03 w R_w i R_b,
więc 5 powtórzeń wystarcza do median; pojedyncze komórki — niesprawdzone.

## Kod i dane

| plik | rola |
|---|---|
| `dg_core/io_madar.py` | protokoły (`.prt.axgx`), nagrania (`.axgd`), impulsy (−20 mV), R_in / R_w / R_b wiernie wg `SimilarityAnalysis.m` / `SimMat_WandB.m` — ta sama funkcja dla danych i modelu |
| `dg_core/exvivo.py` | obwód napędzany salwami (tryb per włókno z p_rel), gabazyna (`gabazine_block`, `gabazine_tonic_block`), `EXVIVO_BEST` |
| `madar_targets.py` | cele z danych → `results/madar_targets.md` |
| `grid.py`, `grid_v4.py` | siatki kalibracyjne → `results/grid_v*_all.json` |
| `predict_gabazine.py` | przewidywanie → `PREDICTION_gabazine.md` |

Dane (`dataset/`, poza gitem): zip z BioStudies S-BSST219 i repo analiz Madara
(`PatSepSpikeTrains`, listy nagrań `NameFiles/*.m`); odczyt AxoGraph przez `neo`.
Jeden sweep `exvivo` ≈ 5.6 s (Brian2), punkt siatki ≈ 100 sweepów.

## E1x — E1′ w reżimie skrawka (kryterium zapisane 2026-11-01, PRZED uruchomieniem)

Pytanie: czy wynik E1′ („przy wyrównanej aktywności hamowanie fazowe nie zmienia separacji”,
STATUS sek. 3.4, reżim z ciągłym tłem) utrzymuje się w modelu skalibrowanym do skrawka?
Otwarte pytanie nr 1 artykułu biologicznego. Skrypt `e1_regime_map/run_matched_slice.py`.

- Model: najlepszy punkt v4 (τ IPSC 8 ms, zróżnicowanie K SD 2.5), bez gabazyny.
- Osie: protokół Madara R_in ∈ {0.5, 0.75, 0.95} × docelowa średnia częstotliwość GC
  ∈ {1.5, 3, 6} Hz × W_FS_GC ∈ {0, 1, 2, 4, 8} × sieci 0–4 = 225 punktów.
- Wyrównanie: bisekcja po K_GC (hamowanie toniczne), aż średnia częstotliwość GC (1 powtórzenie
  każdego pociągu) trafi w cel ±15%; punkty nietrafione wypadają z testu (raportujemy ich liczbę).
- Pomiar: 5 powtórzeń, inny szum; per GC z częstotliwością > 0.2 Hz: R_w, R_b; mediany po GC
  **separacji** `sep` = R_in − R_b i **dyskryminowalności** `disc` = R_w − R_b (separacja względem
  powtórzenia — odporna na szum, jak `sep_t` w E1″).

**Kryterium** (`prereg_test`): w każdej komórce (metryka × częstotliwość × R_in, 18 testów)
regresja liniowa metryki względem W_FS_GC po trafionych punktach.
- **Zależność** od hamowania fazowego, jeśli nachylenie istotne po Bonferronim (p < 0.05/18)
  **i** potwierdzone z tym samym znakiem w sąsiednim R_in (ta sama metryka i częstotliwość) —
  wtedy wynik E1′ się nie przenosi.
- **Brak efektu potwierdzony**, jeśli zależności nie ma, a w każdej komórce 95% CI zmiany
  metryki na pełnym zakresie W (0 → 8) mieści się w ±0.10.
- W pozostałych przypadkach: brak zależności, ale **nierozstrzygające**.

### Wynik E1x (2026-11-03)

**Werdykt wg kryterium: ZALEŻNOŚĆ — wynik E1′ nie przenosi się do reżimu skrawka.** 225/225 punktów
trafiło w zadaną częstotliwość; 10 z 18 komórek ma zależność potwierdzoną w sąsiednim R_in.
Zmiana na pełnym zakresie W_FS_GC 0 → 8 przy stałej częstotliwości GC (średnie po 5 sieciach):

| częstotliwość GC | separacja R_in − R_b | dyskryminowalność R_w − R_b | rzetelność R_w (W 0 → 8) |
|---|---|---|---|
| 1.5 Hz | **rośnie** +0.11 … +0.35 | **maleje** −0.03 … −0.28 | 0.71–0.79 → 0.23–0.24 |
| 3 Hz | rośnie +0.03 … +0.11 (R_in 0.95 n.i.) | bez zmian / maleje do −0.12 | 0.55–0.60 → 0.37–0.47 |
| 6 Hz | **maleje** −0.05 … −0.14 | **rośnie** +0.02 … +0.10 | 0.63–0.69 → 0.85–0.88 |

Co z tego wynika:
- **W skrawku hamowanie fazowe zmienia odpowiedź przy tej samej częstotliwości** — ale przede
  wszystkim jej **rzetelność** (R_w), a dopiero przez nią „separację”. Przy niskiej aktywności
  zastąpienie tonicznego fazowym robi odpowiedzi mniej powtarzalnymi: R_b spada (separacja R_in − R_b
  rośnie), ale R_w spada jeszcze bardziej, więc odpowiedzi trudniej rozróżnić (R_w − R_b maleje).
  To jest pułapka pomiarowa tego samego typu co „separacja przez ciszę” w E1 — tu **„separacja przez
  szum”**; dokładnie przed tym ostrzegała prof. Błasiak, prosząc o R_w.
- Przy 6 Hz kierunek się odwraca: fazowe hamowanie podnosi rzetelność i dyskryminowalność.
- Zastrzeżenie: E1′ mierzyło separację **przestrzenną** (wektory częstotliwości populacji dla
  różnych wzorców wejścia), E1x — **czasową** (odpowiedź pojedynczej GC na różne pociągi, jak
  u Madara). To nie jest to samo pytanie, więc „nie przenosi się” znaczy: w reżimie skrawka, przy
  mierze Madara, hamowanie fazowe nie jest obojętne.
- Punkt kalibracyjny (3 Hz, W_FS_GC 2): R_w 0.39–0.41, zgodnie z danymi (0.49) i z kalibracją v4.

Wyniki: `e1_regime_map/results/matched_slice/`, `matched_slice_summary.json`.

## Dalej

1. **Wysłać przewidywanie i pytania** (100 nM a prąd toniczny; protokół Oli i Kingi; B4 — siła
   MC → GC) — przed analizą ich danych.
2. Po ich danych: porównanie z przewidywaniem (kierunki i wielkości, per komórka).
3. R_w do porównań modelu: E1/E1′ w reżimie ex vivo, z R_w obok dekorelacji (hipoteza: przy
   bardzo niskiej aktywności R_w spada, więc miara z R_w może mieć optimum).
4. Bursty GC — wymagają zmiany neuronu (np. parametry Izhikevicha z burstami); tylko jeśli dane
   Oli i Kingi pokażą, że to istotne.

## E1xs — E1′ w reżimie skrawka, separacja PRZESTRZENNA (kryterium zapisane 2026-11-07, PRZED uruchomieniem)

Pytanie: E1x (separacja czasowa, miara Madara) i E1′ (separacja przestrzenna wzorców populacji) mierzą co innego. Czy w modelu skalibrowanym do skrawka
**przestrzenna** separacja przy wyrównanej aktywności zależy od hamowania fazowego? Skrypt `e1_regime_map/run_matched_slice_spatial.py`.

- Model jak w E1x (v4, bez gabazyny). Wejście: wzorzec wskazuje, które GC dostają salwy (p_active 0.25, schemat jak w E1′, `make_patterns`); salwy w pociągu Poissona
  10 Hz, 2 s, ten sam dla wszystkich wzorców w punkcie.
- Osie: R_in ∈ {0.5, 0.75, 0.9} × średnia częstotliwość GC ∈ {1.5, 3, 6} Hz × W_FS_GC ∈ {0, 1, 2, 4, 8} × sieci 0–4 = 225 punktów; bisekcja po K_GC jak w E1x
  (średnia po wzorcach 0 i 1), ±15%.
- Pomiar: 4 wzorce × 2 powtórzenia (inny szum zawodności synaps). `dec` = r_in − średnia korelacja wektorów częstotliwości między wzorcami; `disc` =
  korelacja z własnym powtórzeniem − korelacja między wzorcami.
- **Kryterium identyczne jak w E1x** (`prereg_test`, 18 testów, Bonferroni, potwierdzenie w sąsiednim R_in; równoważność ±0.10).

### E1xs — wynik nieważny (2026-11-08) i poprawka E1xs2 (zapisane PRZED uruchomieniem)

**E1xs jest nieważne, nie zerowe.** Wzorzec przestrzenny pobudza 25% włókien, więc napęd PP→FS (skalibrowany pod salwę do wszystkich włókien) spada czterokrotnie
i FS milkną (0 Hz wobec 11 Hz przy pełnej salwie). Hamowanie fazowe w ogóle nie działa, dlatego W_FS_GC nic nie zmienia (wszystkie 18 komórek: zmiana ≈ 0).
Do tego powtarzalność r_rep ≈ 0.99–1.00, więc `disc` niewiele różni się od `dec`. Formalny werdykt („brak zależności, nierozstrzygające”) nie jest wynikiem.

**E1xs2:** to samo, ale W_PP_FS × 1/p_active (= 2.0), żeby średni napęd FS był taki jak przy pełnej salwie; FS 10.7 Hz w punkcie testowym (kalibracja: 9.6–11 Hz).
Reguła skalowania ustalona z zasady (stały napęd FS), sprawdzona tylko na częstotliwości FS. Osie, pomiar i kryterium bez zmian; `results/matched_slice_spatial_fs/`.
Warunek ważności: średnia częstotliwość FS ≥ 5 Hz w punktach W_FS_GC > 0.

### Wynik E1xs2 (2026-11-08) — ważny, ale nierozstrzygający

FS 9.8 Hz (warunek ważności spełniony); 225/225 punktów trafiło w zadaną częstotliwość. **Werdykt wg kryterium: brak zależności, nierozstrzygające** —
żadna istotna zmiana nie potwierdziła się w sąsiednim R_in, a przedziały nie mieszczą się w ±0.10.

Opisowo (nie dowód):
- **We wszystkich 18 komórkach zmiana ma ten sam znak:** silniejsze hamowanie fazowe obniża i separację `dec` (−0.01…−0.10), i dyskryminowalność `disc` (−0.01…−0.10).
- **Ale wyrównujemy średnią częstotliwość, a nie odsetek aktywnych komórek.** Przy tej samej częstotliwości silniejsze hamowanie fazowe rozkłada aktywność na więcej komórek
  (odsetek aktywnych 0.21 → 0.26 przy 1.5 Hz, 0.27 → 0.40 przy 3 Hz, 0.46 → 0.65 przy 6 Hz). Więcej aktywnych komórek samo obniża dekorelację — ten sam czynnik zakłócający
  co w E1, więc spadku nie można przypisać hamowaniu.
- **Model skrawka w ogóle nie separuje przestrzennie:** `dec` < 0 prawie wszędzie (wyjście bardziej skorelowane niż wejście; do −0.43 przy 6 Hz i R_in 0.5), niezależnie od
  hamowania. Powtarzalność odpowiedzi jest prawie pełna (r_rep ≈ 0.99), więc szum zawodności synaps niewiele zmienia.

**Wniosek dla artykułu biologicznego:** zdanie z E1′ trzeba zawęzić do reżimu z ciągłym tłem. W modelu skalibrowanym do skrawka (a) separacja czasowa zależy od hamowania fazowego
(E1x, głównie przez rzetelność R_w), (b) przestrzennej separacji nie ma, a test przy wyrównanej częstotliwości jest zakłócony przez odsetek aktywnych. Czysty test wymagałby
wyrównania odsetka aktywnych (jak w E1′) — nie liczone.
