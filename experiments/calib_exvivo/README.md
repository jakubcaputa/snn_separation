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
| kontrola: FS | **brak danych w tym protokole** (dawne „8.4 Hz” — błąd przypisania plików, sek. „Druga poprawka odczytu”) | 9.6 Hz, FS odpalają przed GC |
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

Pełna tabela: `results/madar_targets.md` (bin 10 ms, 10 powtórzeń). **Przeliczone 2026-12-09 po dwóch poprawkach odczytu** (jednostki, przypisanie plików); wiersze GC przed/po gabazynie bez zmian.

| | częstotliwość [Hz] | R_w | R_b |
|---|---|---|---|
| GC, wszystkie (n = 110) | 5.75 [3.70–8.14] | 0.42 [0.31–0.56] | 0.24 [0.15–0.39] |
| GC przed gabazyną (n = 7, R_in 0.76) | 3.04 [1.13–4.56] | 0.49 [0.37–0.54] | 0.29 [0.14–0.32] |
| GC po gabazynie 100 nM (te same 7) | 7.50 [4.29–8.98] | 0.80 [0.64–0.84] | 0.55 [0.32–0.58] |
| FS (n = 20; tylko protokoły VariablePatterns) | 17.71 [9.58–33.82] | 0.84 [0.55–0.89] | 0.46 [0.32–0.56] |
| HMC (n = 18) | 8.09 [5.70–10.52] | 0.55 [0.38–0.69] | 0.23 [0.17–0.32] |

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

---

## Artykuł PLOS — analizy P1, P3 (kryteria zapisane 2026-12-09, PRZED uruchomieniem modelu)

Plan: `article/PLAN_PUBLIKACJI.md` sek. 2.3. P1 zamyka zarzut „kalibracja na 7 komórkach — czy to w ogóle model separacji?”, P3 — „dwa reżimy, jedna historia” (nierozstrzygające E1xs2).

### Poprawka odczytu danych przed P1 (2026-12-09)

**Błąd:** 22 ze 110 nagrań `gc_all` (protokoły CorrelatedPoisson: R 0.05 ×3, 0.25 ×4, 0.5 ×4, 0.75 ×2, 0.95 ×1, 1.00 ×8) mają w nagłówku AxoGraph jednostkę „mV”, ale wartości
są w woltach (percentyle: spoczynek ≈ −0.065, szczyty ≈ +0.04). `io_madar.read_sweeps` nie przeliczał ich, próg −20 mV nie był przekraczany i komórki liczyły się jako **nieme**
(R_w = NaN). Po przeliczeniu ×1000 te nagrania mają 3.5–15 impulsów na sweep. **Poprawka:** jeśli największa wartość bezwzględna sweepów < 1, traktujemy zapis jako wolty.
Zbiory FS, HMC i `gc_before_gzn` / `gc_after_gzn` (kalibracja i przewidywanie) **nie są dotknięte** (wszystkie nagrania w mV) — kalibracja v4 i `PREDICTION_gabazine.md` bez zmian.
Zmienia się tabela „GC, wszystkie” (wyżej, sek. „Cele z danych”) i `results/madar_targets.*` — przeliczone po poprawce.

**Co widziałem przed zapisaniem kryteriów:** mediany częstotliwości, R_w i R_b po protokołach dla nagrań w mV (sprzed poprawki), np. VariablePatterns: GC 6–10 Hz, R_w 0.33–0.43,
R_b 0.15–0.27; CorrelatedPoisson R 0.5–0.975: R_w 0.40–0.66, R_b 0.18–0.54. Wyników modelu dla tych protokołów (poza R 0.5 / 0.75 / 0.95 z przewidywania, 3 sieci) nie widziałem.

### Druga poprawka odczytu (2026-12-09, po pierwszym przebiegu analizy P1)

**Błąd:** `io_madar.local_path` szukał pliku po samej nazwie, a 67 nazw powtarza się w różnych folderach (np. „R0.975 002.axgd” w `2011-8-10/GC1` i `2011-8-10/GC2`).
Różne komórki dostawały ten sam plik: `gc_all` — 84/110 nagrań z kolizją nazwy, FS — 19/20, HMC — 4/18. **Kalibracja (`gc_before_gzn` / `gc_after_gzn`) bez kolizji**,
więc GC-owe cele kalibracji i przewidywanie się nie zmieniają. **Zmienia się cel częstotliwości FS (8.4 Hz)**, używany w stracie kalibracji v2–v4 — sprawdzić po przeliczeniu.
**Poprawka:** wybór kandydata z najdłuższym wspólnym końcem ścieżki (data / komórka / plik); po poprawce 110/110, 20/20, 18/18 nagrań wskazuje różne pliki.
Ten sam błąd był w analizie P1 (grupowanie po nazwie pliku) — poprawiony.

**Ujawnienie:** pierwszy przebieg analizy P1 (dane z błędnym przypisaniem plików, liczebności 2–7 komórek na protokół) widziałem — werdykt „nie odtwarza” (V1 ρ = 0.40, V2 2/4, V3 1/4, V4 3/3).
Widziałem też mediany modelu dla wszystkich protokołów (przebiegi modelu są poprawne i nie są powtarzane). **Kryteria P1 zostają bez zmian.**

### P1 — walidacja poza próbą na wszystkich nagraniach GC Madara (`validate_all_gc.py`)

- **Model:** najlepszy punkt v4 (kontrola, bez gabazyny), **bez ponownego dopasowania**; sieci 0–2; 10 powtórzeń każdego pociągu; komórka modelu = GC z częstotliwością > 0.2 Hz
  (jak w przewidywaniu). Mediana po komórkach wszystkich trzech sieci.
- **Dane:** `gc_all` po poprawce, bin 10 ms, 10 powtórzeń; komórki ze zdefiniowanym R_b. Do testu wchodzą protokoły z co najmniej 5 takimi komórkami (z 12 protokołów).
  Protokół R 0.75 to protokół kalibracji, ale komórki są inne (kalibracja: 7 komórek z `GC_yo_BeforeAfterGZN`) — w tabeli oznaczony.
- **Miary:** R_b, R_w, separacja R_in − R_b; opisowo częstotliwość, odsetek komórek niemych, biny 20 i 50 ms, FS (model wobec 20 FS z protokołów VariablePatterns).
- **H-V1 (kolejność):** korelacja Spearmana między medianą R_b modelu i danych po protokołach ≥ 0.7.
- **H-V2 (poziom R_b):** |model − dane| (mediany R_b) ≤ 0.10 w co najmniej 2/3 protokołów. **H-V3 (poziom R_w):** to samo dla R_w.
- **H-V4 (kierunek separacji):** w każdym protokole z R_in ≥ 0.5 znak mediany (R_in − R_b) w modelu taki sam jak w danych.
- **Werdykt:** „model odtwarza zależność od wejścia”, jeśli przechodzą V1, V2 i V4; „częściowo”, jeśli V1 i V4 przechodzą, a V2 albo V3 nie; „nie odtwarza”, jeśli V1 albo V4 nie przechodzi.
  Konsekwencja dla artykułu (zapisana z góry): przy „nie odtwarza” sekcja o skrawku ogranicza się do punktu kalibracji i przewidywania.
- **Ograniczenie znane z góry:** komórki VariablePatterns (preparat `GCandFS_yo_P10Hz_1`) strzelają 6–10 Hz, około 2–3 razy częściej niż komórki kalibracyjne; model może
  nie trafić częstotliwości. Raportujemy to opisowo; kryteria nie dotyczą częstotliwości. HMC nie są porównywane (`run_protocol` nie zwraca impulsów MC).

### P3a — reżim skrawka, separacja przestrzenna przy wyrównanym ODSETKU AKTYWNYCH (`e1_regime_map/run_matched_slice_spatial.py --match af`)

- Jak E1xs2 (model v4, W_PP_FS × 1/p_active, wzorce p_active 0.25, 4 wzorce × 2 powtórzenia, salwy Poissona 10 Hz, 2 s), ale bisekcja po K_GC trafia w **odsetek aktywnych GC**
  (częstotliwość > 0.5 Hz, średnia po wzorcach 0 i 1), a nie w średnią częstotliwość.
- Osie: R_in ∈ {0.5, 0.75, 0.9} × docelowy odsetek aktywnych ∈ {0.20, 0.30, 0.45} × W_FS_GC ∈ {0, 1, 2, 4, 8} × sieci 0–4 = 225 punktów. Trafienie: |odsetek − cel| ≤ 15% celu.
  Zakres celów wybrany z odsetków osiąganych w E1xs2 (0.16–0.72).
- **Kryterium identyczne jak w E1x / E1xs2** (`prereg_test`: 18 testów, Bonferroni, potwierdzenie z tym samym znakiem w sąsiednim R_in; równoważność ±0.10 na pełnym zakresie W).
  Warunki ważności: średnia częstotliwość FS ≥ 5 Hz w punktach W > 0; co najmniej 80% punktów trafionych.
- Opisowo: średnia częstotliwość GC przy wyrównanym odsetku (spodziewana zmiana z W — odwrotność problemu E1xs2).

### P3b — wyrównane jednocześnie odsetek aktywnych i częstotliwość (drugorzędne, `--match af_rate`)

- Dwa pokrętła: K_GC (bisekcja po odsetku aktywnych) wewnątrz bisekcji po amplitudzie salwy W_volley ∈ [5, 60] mV (cel: częstotliwość).
- Jeden cel: odsetek 0.30 i częstotliwość 3 Hz (para osiągalna w E1xs2 przy W 0–2); R_in ∈ {0.5, 0.75, 0.9} × W_FS_GC ∈ {0, 1, 2, 4, 8} × sieci 0–4 = 75 punktów;
  trafienie: oba cele w ±15%.
- Ten sam test (6 komórek, Bonferroni po 6). Jeśli trafionych < 60% punktów — raportujemy jako niewykonalne, bez werdyktu.

### Wynik P1 (2026-12-09, po obu poprawkach odczytu) — werdykt wg kryterium: **CZĘŚCIOWO**

`results/p1_summary.md`, `results/p1_summary.json`. 10 protokołów w teście (≥ 5 komórek), 110 komórek, model: 3 sieci.

| hipoteza | wynik | próg |
|---|---|---|
| H-V1 kolejność R_b (Spearman) | **ρ = 0.79** (p = 0.006) — przechodzi | ≥ 0.7 |
| H-V2 poziom R_b | 6/10 protokołów w ±0.10 — **nie przechodzi** (o jeden protokół) | ≥ 2/3 |
| H-V3 poziom R_w | 3/10 — **nie przechodzi** | ≥ 2/3 |
| H-V4 kierunek separacji | **9/9** — przechodzi | wszystkie |

Co z tego wynika:
- **Model odtwarza jakościowo, nie ilościowo:** kolejność protokołów i to, że GC separują (R_b < R_in) przy każdym wejściu — tak; poziomy — nie.
- **Główna rozbieżność to rzetelność R_w:** w modelu prawie stała między protokołami (0.33–0.49), w danych 0.29–0.58. Stąd R_b za niskie dla identycznych pociągów (R_in = 1: dane 0.59, model 0.34)
  i za wysokie dla VariablePatterns o dużym nakładaniu (R_in 0.84–0.88: dane 0.26–0.27, model 0.31–0.40). Źródłem zmienności w modelu jest tylko zawodność włókien PP (p_rel 0.6), dobrana na jednym protokole.
- **Częstotliwość GC:** model 3–4 Hz przy każdym protokole; dane 3–9 Hz, najwyżej w VariablePatterns (inny preparat, `GCandFS_yo_P10Hz_1`; salwy ~14.5 Hz).
- **FS** (tylko VariablePatterns, n = 20): dane 17.7 Hz, model 14.5 Hz — każda FS modelu odpala dokładnie raz na salwę (R_w = 1.00 wobec 0.69–0.88 w danych).
- **Cel FS w kalibracji v2–v4 (8.4 Hz) był błędny** (to były nagrania GC przypisane do FS przez błąd nazw plików). W protokole kalibracyjnym (10 Hz, R_in 0.75) FS nie nagrywano, więc częstotliwość FS
  w punkcie kalibracji **nie jest ograniczona danymi**. Do sprawdzenia w P2: czy najlepszy punkt v4 zmienia się po usunięciu członu FS ze straty.
- Konsekwencja dla artykułu: sekcja o skrawku zostaje, ale twierdzenia ograniczamy do kierunków i kolejności; rozbieżność R_w raportujemy jako ograniczenie modelu (źródło zmienności między powtórzeniami).

### Wynik P3a i P3b (2026-12-10) — werdykt wg kryterium: **brak zależności, nierozstrzygające** (oba)

`e1_regime_map/results/matched_slice_spatial_fs_af_summary.json`, `..._af_rate_summary.json`.

**P3a (wyrównany odsetek aktywnych):** ważny — FS 9.8 Hz, 225/225 punktów trafionych. Żaden z 18 testów nieistotny (najmniejsze p = 0.077). Zmiany dec i disc na pełnym zakresie W 0 → 8:
od −0.01 do +0.03, znaki mieszane. Równoważność ±0.10 w 16/18 komórkach; dwie komórki przy R_in 0.5 i odsetku 0.30 mają przedziały do ±0.12 — dlatego formalnie „nierozstrzygające”, a nie „brak efektu potwierdzony”.
- **Porównanie z E1xs2 (wyrównana częstotliwość):** tam silniejsze hamowanie fazowe obniżało dec i disc we wszystkich 18 komórkach (−0.01…−0.10), ale podnosiło odsetek aktywnych.
  Przy wyrównanym odsetku efekt znika. Spadek w E1xs2 był więc skutkiem zmiany odsetka aktywnych, nie hamowania — to samo co w reżimie z ciągłym tłem (E1′).
- Lustrzany efekt: przy stałym odsetku silniejsze hamowanie fazowe obniża średnią częstotliwość (odsetek 0.45: 5.75 → 3.18 Hz; 0.30: 2.88 → 1.85 Hz).
- Model skrawka nadal nie separuje przestrzennie: dec < 0 we wszystkich komórkach (−0.01 … −0.20), powtarzalność r_rep 0.98–1.00.

**P3b (odsetek 0.30 i częstotliwość 3 Hz jednocześnie):** 59/75 trafionych (79% ≥ 60% — ważny). Żaden z 6 testów nieistotny; opisowo dec rośnie z W przy R_in 0.5 i 0.75
(+0.065, +0.079; p = 0.31, 0.053), przy 0.9 bez zmian. Przy W = 8 trafione tylko 6/15 punktów (potrzebna salwa ~55 mV). Wniosek jak w P3a.

**Dla artykułu:** zawężenie z E1xs2 („nierozstrzygające, zakłócone odsetkiem aktywnych”) zastępuje: przy wyrównanym odsetku hamowanie fazowe nie zmienia separacji przestrzennej w reżimie skrawka.
Wkład nr 1 artykułu („to, co trzymamy stałe, decyduje”) dostaje drugi, niezależny przykład w reżimie skrawka.

---

## P2 — identyfikowalność wniosku o bloku tonicznym (kryteria zapisane 2026-12-10, PRZED uruchomieniem siatki)

Zarzut recenzji: „więcej stopni swobody niż celów”. Pytanie: czy dane (7 par komórek przed/po gabazynie) **wymagają**, żeby gabazyna obniżała też hamowanie toniczne, czy da się to zastąpić silniejszym blokiem fazowym (Stell i Mody 2002: 200 nM → −71% fazowego, toniczne bez zmian).

**Część A (bez nowych symulacji, zrobiona przed zapisaniem tej sekcji — ujawniam wynik):** strata kalibracji bez członu FS (cel 8.4 Hz był błędny). Najlepszy punkt v4 **bez zmian**
(τ 8 ms, K_sd 2.5, blok toniczny 0.3, W_FS_GC 2; strata 0.025 zamiast 0.043), więc przewidywanie dla gabazyny stoi. Najlepszy punkt v4 z blokiem tonicznym 0: strata 0.190, ×FR 1.12.
W siatce v3 bez członu FS punkty różniące się W_GC_FS i W_FS_FS mają prawie równą stratę (0.214–0.229) — te dwa parametry nie są ograniczone danymi GC (opisowo).

**Część B (`grid_p2.py`):** siatka wokół punktu v4 (τ 8 ms, salwa 20 mV, PP→FS 0.5, GC→FS ≈ 0, FS→FS 1; sieć 0, 10 powtórzeń, protokół kalibracyjny):
blok toniczny ∈ {0, 0.1, 0.2, 0.3, 0.4, 0.5} × blok fazowy ∈ {0.3, 0.71} × W_FS_GC ∈ {2, 4, 8, 12} × K_sd ∈ {2.5, 5} = 96 punktów. Strata jak w v4, **bez członu FS**.
- **Profil:** dla każdego bloku tonicznego najmniejsza strata po pozostałych osiach.
- **Bootstrap po komórkach:** 2000 losowań 7 par ze zwracaniem → cele (mediany FR, R_w, R_b przed i po, mediana ilorazów parami) → najlepszy punkt siatki dla każdego losowania.
- **H-T1 (blok toniczny zidentyfikowany):** w ≥ 95% losowań najlepszy punkt ma blok toniczny > 0.
- **H-T2 (alternatywa „tylko fazowy” wykluczona):** przy bloku tonicznym 0 żaden punkt (także blok fazowy 0.71 przy W_FS_GC do 12) nie daje mediany ×FR ≥ 1.43 (dolny kwartyl ilorazów w danych).
- Konsekwencja zapisana z góry: jeśli H-T1 albo H-T2 nie przejdzie, artykuł mówi „dane nie rozstrzygają między blokiem tonicznym a silniejszym fazowym”, a przewidywanie podajemy dla obu wariantów.
- Ograniczenie: jedna sieć (ziarno 0), jak w kalibracji; zmienność między sieciami nie jest w bootstrapie.

### Wynik P2 (2026-12-10) — **H-T1 i H-T2 nie przechodzą: dane nie rozstrzygają między blokiem tonicznym a silniejszym blokiem fazowym**

`results/p2_summary.json`, `results/logs/p2_analyze.log`. 96 punktów, strata bez członu FS.

| blok toniczny | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 |
|---|---|---|---|---|---|---|
| najmniejsza strata (profil) | 0.051 | 0.028 | **0.021** | 0.023 | 0.023 | 0.023 |
| udział w bootstrapie (najlepszy punkt) | 11% | 22% | 11% | 31% | 19% | 6% |

- **H-T1 nie przechodzi:** blok toniczny > 0 w 89% losowań (próg 95%). Profil jest płaski od 0.2 do 0.5; tylko 0 jest wyraźnie gorsze (strata 0.051 wobec 0.021), ale nie w 95% losowań.
- **H-T2 nie przechodzi:** przy bloku tonicznym 0 i bloku fazowym 71% model daje ×1.59 (W_FS_GC 2, K_sd 2.5; strata 0.055) — tyle co dane (×1.6); przy W_FS_GC 12 nawet ×2.38.
  Wcześniejsze zdanie „tylko fazowy daje najwyżej ×1.41” było prawdziwe **tylko przy założeniu, że gabazyna blokuje 30% fazowego** (jak w siatkach v1–v4).
- Najlepszy punkt całej siatki: blok fazowy 0.71 + toniczny 0.2 (K_sd 5): ×1.57, strata 0.021 (wariant A z v4: 0.023–0.025).
- **Zgodnie z konsekwencją zapisaną z góry:** artykuł mówi, że dane z 7 par nie rozstrzygają między (A) blokiem fazowym 30% + tonicznym 30% a (B) blokiem fazowym 71% bez tonicznego;
  rozstrzygnąłby pomiar prądu tonicznego albo stopnia bloku IPSC przy 100 nM. Przewidywanie dla wariantu B: `predict_gabazine_phasic.py` → `results/prediction_gabazine_phasic71.json`
  (liczone 2026-12-10, nadal przed jakimkolwiek kontaktem z danymi Oli i Kingi; wariant A zarejestrowany 2026-10-27 bez zmian).

---

## P4 — miary informacyjne (kryteria zapisane 2026-12-18, PRZED symulacjami)

Zarzut recenzji: „wyniki opierają się na jednej rodzinie miar (korelacji)”. Pytanie: czy „separacja przez szum” (E1x) znika w miarach informacyjnych Birda, Cuntza i Jedlicki (2024)?

**Implementacja własna** (`p4_info.py`), wg definicji z artykułu, a nie oryginalny toolbox w Matlabie. Różnice, do podania w Methods: kod tylko „przestrzenny” (słowo = 5 pociągów w jednym przedziale);
informacja w bit/s, maksimum po przedziałach {10, 20, 50, 100 ms} i opóźnieniach {0, 5, 10, 15 ms}; odjęte obciążenie (5 losowych przesunięć cyklicznych); redundancja **ze znakiem** R_X − R_Y
(w trybie dokładnym toolboxa `RR_function.m` zwraca wartość bezwzględną, więc wzrost redundancji wygląda jak jej spadek). Sprawdzone na danych o znanej odpowiedzi (`--selftest`): wyjście niezależne I ≈ 0, przerzedzanie obniża I monotonicznie.
*Niesprawdzone podejrzenie (tylko z czytania kodu, nieuruchomione):* estymator Kozachenki–Leonenki w `estimate_MI.m` mnoży wektor n×1 przez 1×n, co w Matlabie ≥ R2016b daje macierz n×n. Nie używamy go i nic o nim nie twierdzimy w artykule.

- **Model:** te same wyrównane punkty co w E1x (K_GC z `matched_slice`, R_in 0.75), częstotliwość {1.5, 3, 6} Hz × W_FS_GC {0, 8} × sieci 0–4 = 30 warunków.
  Wejście: 5 skorelowanych pociągów 10 Hz po 60 s (30 niezależnych odcinków po 2 s), 5 powtórzeń; 20 losowych GC (> 0.2 Hz) na warunek; mediana po komórkach.
- **H-B1 (separacja przez szum):** przy 1.5 Hz, W 0 → 8: indeks R_in − R_b rośnie w ≥ 4/5 sieci, a I maleje w ≥ 4/5 sieci.
- **H-B2:** przy 6 Hz I rośnie w ≥ 4/5 sieci (zgodnie z R_w w E1x).
- **H-B3 (kontrola z tasowaniem czasów impulsów):** w każdym warunku indeks R_in − R_b wyższy niż dla prawdziwej odpowiedzi, a I < 10% prawdziwej.
- Opisowo: Y_M = rzadkość · I, Y_R = (R_X − R_Y) · I, 3 Hz, czy Y_M i Y_R same nagradzają ciszę.
- Konsekwencja: jeśli H-B1 nie przejdzie, „separację przez szum” ograniczamy w artykule do miar korelacyjnych.

**Poprawka P4 (2026-12-18, po obejrzeniu sieci 0 i części 1, PRZED nowymi przebiegami).** Wartości K_GC wzięte z E1x nie wyrównują częstotliwości na nowym bodźcu (5 pociągów × 60 s): przy celu 1.5 Hz wyszło
0.99 / 1.70 Hz (W 0 / 8, sieć 0) i 1.04 / 1.66 Hz (sieć 1). Porównanie mierzyłoby aktywność, więc te przebiegi (`results/p4/`) są **nieważne**. Widziałem ich wyniki: I przy W = 8 wyższe przy 1.5 Hz (7.3 → 14.3 bit/s),
co przy wyższej częstotliwości nic nie mówi o hamowaniu. Zmiana: bisekcja K_GC na tym samym bodźcu (±4%), wyniki w `results/p4b/`. Warunek ważności: częstotliwości W 0 i W 8 różnią się ≤ 10% (pary niespełniające odpadają z liczenia;
przy < 4 ważnych sieciach test nierozstrzygający). **Hipotezy H-B1–H-B3 i progi bez zmian.**

---

## P5 (skala) i P6 (drugi model neuronu) — kryteria zapisane 2026-12-18, PRZED uruchomieniem

Pytanie: czy trzy wyniki metodologiczne zależą od małej sieci (200 GC) albo od neuronu Izhikevicha? Skrypt `e1_regime_map/run_p5_p6.py`.
- **Warianty:** `ref` (200 GC, Izhikevich), `n2000` (2000 GC / 200 FS / 100 HMC, stała liczba wejść na neuron), `lif` (200 GC, neuron LIF: τ_m 3 ms wg adnotacji Madara, spoczynek −70, próg −50, reset −65 mV, bez adaptacji; synapsy i reszta obwodu bez zmian).
  Przed zapisaniem kryteriów widziałem tylko częstotliwości z jednego sweepu na wariant (2.9 / 3.1 / 4.0 Hz).
- **Tło ciągłe (jak E1′):** R_in 0.75, odsetek aktywnych {5, 10, 20%} × W_FS_GC {0, 1, 2, 3, 5} × sieci 0–4; **skrawek (jak E1x):** częstotliwość {1.5, 6} Hz × W {0, 8} × sieci 0–4 (`n2000`: 0–2).
- **H-S1:** przy każdym odsetku aktywnych dec nie zależy od W (p ≥ 0.05/3) i 95% CI zmiany 0 → 5 mieści się w ±0.10.
- **H-S2:** null-e obejmują obwód: |r_out permutacyjny| < 0.05 i r_out permutacyjny < DG < k-WTA przy każdym odsetku.
- **H-S3 (separacja przez szum):** przy 1.5 Hz, W 0 → 8, indeks R_in − R_b rośnie, a R_w maleje we wszystkich ważnych sieciach (co najmniej 3).
- Liczą się tylko punkty wyrównane (odsetek ±0.02, częstotliwość ±15%). Wynik uznajemy za odporny, jeśli hipoteza przechodzi w `n2000` i w `lif`; jeśli nie — artykuł podaje, w którym wariancie zawodzi.
- „Realistyczne proporcje” z planu ograniczone: proporcje populacji zostają jak w sieci 200 GC. Zmiana proporcji przy stałej liczbie wejść nie zmieniłaby napędu pojedynczej komórki; opisujemy to jako ograniczenie.

### Wynik P4b (2026-12-19) — **H-B1 i H-B2 nie przechodzą, H-B3 przechodzi**

`results/p4b_summary.json`; 30/30 warunków, wszystkie pary wyrównane (≤ 10%). Zmiana przy W_FS_GC 0 → 8 (średnia po 5 sieciach; w ilu rośnie):

| częstotliwość | R_in − R_b | R_w | R_w − R_b | I [bit/s] | Y_R |
|---|---|---|---|---|---|
| 1.5 Hz | +0.032 (4/5) | −0.079 (1/5) | −0.038 (0/5) | 15.2 → 15.5 (2/5) | 439 → 432 (2/5) |
| 3 Hz | −0.026 (1/5) | +0.035 (4/5) | 0.00 (3/5) | 35.4 → 27.1 (**0/5**) | 815 → 644 (0/5) |
| 6 Hz | −0.069 (0/5) | +0.135 (5/5) | +0.050 (5/5) | 56.4 → 51.2 (**0/5**) | 831 → 651 (0/5) |

- **H-B1 nie przechodzi:** przy 1.5 Hz informacja nie maleje. **H-B2 nie przechodzi:** przy 6 Hz informacja **maleje** w 5/5 sieci, choć rzetelność R_w i R_w − R_b rosną. Miary korelacyjne i informacyjna wskazują tam w przeciwne strony (opisowo).
- **H-B3 przechodzi:** po przetasowaniu czasów impulsów indeks R_in − R_b jest wyższy w 30/30 warunków, a informacja spada do < 0.2%. To czysty przykład, że indeks nagradza zniszczenie kodu.
- **Rozjazd z E1x:** tam przy 1.5 Hz R_w spadało z 0.79 do 0.24, tu z 0.28 do 0.20. Prawdopodobna przyczyna (niesprawdzona): mój bodziec powstał w oknach 10 ms i nie ma impulsów bliższych niż ok. 12 ms, a protokoły Madara mają dublety co 2–4 ms.

### Wynik P5 i P6 (2026-12-19)

`e1_regime_map/results/p5_p6_summary.json`.

| | 200 GC, Izhikevich | **2000 GC** | 200 GC, LIF |
|---|---|---|---|
| zmiana dec, W 0 → 5, odsetek 5% | +0.00 [−0.05, 0.05] | **−0.10 [−0.14, −0.07]** | +0.01 [−0.03, 0.05] |
| odsetek 10% | +0.00 [−0.09, 0.09] | **−0.18 [−0.21, −0.16]** | −0.03 [−0.10, 0.03] |
| odsetek 20% | −0.02 [−0.18, 0.13] | **−0.15 [−0.18, −0.11]** | −0.02 [−0.15, 0.12] |
| H-S1 (brak efektu, ±0.10) | nie przechodzi (20%: za szeroki przedział) | **nie przechodzi: efekt istotny** | nie przechodzi (20%: za szeroki przedział) |
| H-S2 (null-e obejmują obwód) | tak | tak | tak |
| H-S3 (przez szum, 1.5 Hz) | tak (5/5) | tak (3/3) | tak (5/5) |

- **Odporne na skalę i model neuronu: null-e (S2) i „separacja przez szum” na protokole Madara (S3).**
- **Nieodporne: „przy wyrównanym odsetku aktywnych hamowanie fazowe nie zmienia separacji”.** W sieci 2000 GC hamowanie fazowe **obniża** separację (p < 10⁻⁵, zależność od dawki, odsetek aktywnych wyrównany do 0.002). Efekt −0.18 leży poza przedziałem dla sieci 200 GC, więc to nie tylko większa czułość.
  Zdanie z E1′ trzeba zmienić na: hamowanie fazowe **nie poprawia** separacji, a w większej sieci ją pogarsza.
- Przy 6 Hz LIF nie odtwarza kierunku zmian z sieci Izhikevicha (R_in − R_b +0.06 zamiast −0.17).

### P4c i P5b — testy przyczyn (kryteria zapisane 2026-12-19, PRZED uruchomieniem, PO wynikach P4b i P5)

**P4c** (`p4_info.py --poisson`): jak P4b, ale pociągi Poissona w czasie ciągłym (bez najmniejszego odstępu). Hipotezy H-B1–H-B3 i progi bez zmian, dodatkowo **H-B4:** przy 1.5 Hz spadek R_w (W 0 → 8) jest większy niż w P4b w ≥ 4/5 sieci.
W artykule podajemy **oba** bodźce; P4c nie zastępuje P4b.

**P5b** (`run_p5_p6.py --variant n2000dense | n2000fixin`): skąd efekt skali? Hipoteza: w sieci 200 GC każda komórka dostaje synapsy od połowy FS, więc hamowanie jest niemal wspólne; w sieci 2000 GC od 5% FS, więc jedne GC są
trwale słabiej hamowane i odpowiadają na każdy wzorzec. `dense`: 10× więcej synaps FS→GC o 10× mniejszej wadze (hamowanie prawie jednakowe); `fixin`: dokładnie 10 synaps na GC. Reszta jak w P5 (tło ciągłe).
- **H-M1:** w `dense` zmiana dec (W 0 → 5) przy odsetku 10% jest mniejsza niż połowa efektu z P5 (> −0.092). `fixin` opisowo (czy wystarczy różna liczba synaps).

### P3c — P3a i E1xs2 w sieci 2000 GC (kryteria zapisane 2026-12-19, PRZED uruchomieniem, po wyniku P5)

P5 pokazało, że przy 2000 GC hamowanie fazowe obniża separację w reżimie z ciągłym tłem, czego sieć 200 GC nie pokazywała. Wynik P3a („przy wyrównanym odsetku efekt znika”) policzono tylko dla 200 GC, więc go powtarzamy.
- `run_matched_slice_spatial.py --fs-scale --n-gc 2000`, dwa wyrównania: odsetek aktywnych (`--match af`, jak P3a) i częstotliwość (`--match rate`, jak E1xs2). Pełna siatka po 225 punktów, sieci 0–4; liczba wejść na neuron stała.
- **Kryterium bez zmian** (`prereg_test`: 18 testów, Bonferroni, potwierdzenie w sąsiednim R_in, równoważność ±0.10); warunki ważności jak w P3a (FS ≥ 5 Hz, ≥ 80% trafionych).
- Konsekwencja zapisana z góry: jeśli przy wyrównanym odsetku wyjdzie ZALEŻNOŚĆ, zdanie z P3a w artykule ograniczamy do sieci 200 GC i podajemy wynik dla 2000 GC jako główny. Jeśli kierunek będzie taki sam przy obu wyrównaniach,
  teza „to, co trzymamy stałe, decyduje” nie ma oparcia w reżimie skrawka w dużej sieci i tak to napiszemy.

### Wynik P5b (2026-12-19) — **H-M1 przechodzi: efekt skali bierze się z nierównego hamowania komórek**

Zmiana dec przy W 0 → 5, wyrównany odsetek aktywnych, tło ciągłe:

| odsetek | 200 GC | 2000 GC | 2000, dokładnie 10 synaps na GC (`fixin`) | 2000, hamowanie prawie jednakowe (`dense`) |
|---|---|---|---|---|
| 5% | +0.00 | −0.10 | −0.03 | −0.01 [−0.04, 0.03] |
| 10% | +0.00 | **−0.18** | −0.06 | **−0.02 [−0.06, 0.01]** |
| 20% | −0.02 | −0.15 | −0.02 | +0.00 [−0.02, 0.02] |

Gdy każda GC dostaje prawie takie samo hamowanie, efekt znika; wyrównanie samej liczby synaps usuwa około dwóch trzecich lub więcej. Mechanizm: rzadkie, stałe, losowe połączenia FS→GC zostawiają pewne komórki trwale słabiej hamowane, te odpowiadają na wiele wzorców i upodabniają odpowiedzi.
**To wynik pozytywny, którego wcześniej nie było:** nieustrukturyzowane hamowanie fazowe nie tylko nie separuje, ale przez swoją nierówność może separację pogarszać. (Trwałości odpowiedzi tych samych komórek nie mierzyliśmy bezpośrednio.)

### Wynik P3c (2026-12-19) — **ZALEŻNOŚĆ przy obu wyrównaniach**; 225/225 trafionych, FS 10.6 Hz

| wyrównujemy (2000 GC) | zależności wg kryterium | zmiana dec, W 0 → 8 |
|---|---|---|
| częstotliwość | **12/18** (dec w 9/9 komórek) | −0.01 … −0.15 |
| odsetek aktywnych | **2/18** (dec, odsetek 0.20, R_in 0.5 i 0.75) | −0.05 i −0.03; przy odsetku 0.30 i 0.45: −0.02 … 0.00 |

**Wg konsekwencji zapisanej z góry:** (1) zdanie z P3a ograniczamy do 200 GC, wynik dla 2000 GC podajemy jako główny; (2) kierunek jest przy obu wyrównaniach ten sam (ujemny), więc w reżimie skrawka w dużej sieci wybór wyrównania **nie odwraca** wniosku o hamowaniu,
tylko zmienia wielkość efektu (przy wyrównanej częstotliwości większość spadku pochodzi ze zmiany odsetka aktywnych). Teza „to, co trzymamy stałe, decyduje” w mocnej postaci nie ma tu oparcia.

### P4c (2026-12-19) — wynik wstępny: sieć 2 padła z przyczyn technicznych, powtarzana

Ciągły bodziec Poissona przywraca efekt z E1x przy 1.5 Hz (R_in − R_b +0.14 w 4/4 sieci, R_w −0.21), ale informacja przy tym **nie spada** (rośnie w 3/4; jedna para niewyrównana o 12%) — H-B1 nie przejdzie także tutaj. Przy 3 Hz indeks rośnie, a R_w i informacja maleją w 4/4 sieci.
Uwaga z oceny repozytorium o liczbie tasowań sprawdzona: 5 wobec 30 tasowań zmienia I o 0.01 bit/s (rozrzut 0.04), więc zostaje 5. Do Methods: słowa są binarne (nie liczą wielokrotnych impulsów w przedziale).

*Techniczne (P4c):* sieć 2 padała, bo dwa impulsy bodźca wypadały w tym samym kroku 0.1 ms; takie impulsy są teraz łączone. Sieci 0, 1, 3, 4 nie mają takich par, więc ich bodziec i wyniki się nie zmieniły.

### Wynik P4c (2026-12-20, 5 sieci) — **H-B1, H-B2 nie przechodzą; H-B3, H-B4 przechodzą**

Bodziec Poissona w czasie ciągłym, W 0 → 8 (średnia po sieciach; w ilu rośnie). Jedna para (1.5 Hz, sieć 0) ma częstotliwości różne o 11%, więc odpada; zostają 4 ważne sieci.

| częstotliwość | R_in − R_b | R_w | I [bit/s] |
|---|---|---|---|
| 1.5 Hz | 0.38 → 0.53 (5/5) | 0.60 → 0.35 (0/5) | 9.1 → 15.5 (4/5) |
| 3 Hz | 0.41 → 0.51 (5/5) | 0.51 → 0.36 (0/5) | 26.1 → 17.7 (**0/5**) |
| 6 Hz | 0.25 → 0.19 (0/5) | 0.70 → 0.85 (5/5) | 45.0 → 43.1 (1/5) |

- Efekt E1x („separacja rośnie, bo odpowiedzi są niepowtarzalne”) wraca na bodźcu z krótkimi odstępami (H-B4: spadek R_w większy niż w P4b w ≥ 4/5 sieci).
- **Przy 3 Hz informacja potwierdza „separację przez szum”** (indeks rośnie 5/5, R_w i I maleją 5/5); przy 1.5 Hz **nie**: informacja rośnie, choć powtarzalność spada. Opisowo: przy 3 Hz spadek I w 5/5 sieci na obu bodźcach.
- Do artykułu: miary korelacyjne i informacyjne potrafią wskazywać przeciwne kierunki, i to zależnie od aktywności; żadna nie wystarcza sama.
