# E3 — wyniki szczegółowe (wszystkie tabele liczb)

*Przeniesione 2026-10-31 z README.md bez zmian treści (sek. 12–12k). Kryteria, do których odnoszą się werdykty: prereg.md. Objaśnienia wykresów: results.md. Szczegóły implementacji i zmian po E3.0: archiwum_plan.md sek. 11.*

## 12. Wyniki — przebieg główny (sieci 0–4; 2026-10-13)

Figury podsumowujące: `figures/` (w repo). Figury robocze: `results/figures/` (poza repo).
Liczby: `results/summary.json`.

### E3.1 — H-E3a: **przechodzi** (4/4 kombinacje)

Dokładność ma maksimum w punkcie wewnętrznym siatki f w 5/5 sieciach dla każdej
kombinacji, a dekorelacja `dec` maleje z f monotonicznie (Spearman = −1.0 w każdej
sieci). Średnie po 5 sieciach (Izhikevich):

| f | R-STDP | delta | sufit (logist.) | losowa projekcja, R-STDP | dec |
|---|---|---|---|---|---|
| 1% | 0.640 | 0.630 | 0.701 | 0.680 | 0.295 |
| 5% | 0.858 | 0.853 | 0.895 | 0.888 | 0.273 |
| 10% | **0.886** | 0.897 | 0.926 | 0.911 | 0.258 |
| 20% | 0.858 | **0.909** | 0.936 | 0.898 | 0.241 |
| 30% | 0.804 | 0.907 | 0.938 | 0.850 | 0.230 |
| 50% | 0.728 | 0.888 | 0.931 | 0.782 | 0.217 |
| piksele | 0.816 | 0.865 | 0.924 | — | — |

Maksimum: R-STDP przy f ≈ 10–20%, delta przy 17–25% (LIF podobnie, R-STDP
0.909–0.914, delta 0.923–0.926). **Najrzadszy kod ma najwyższą dekorelację
i najgorszą dokładność** — funkcjonalny odpowiednik wyniku E1. Uwaga: kod DG
nie jest lepszy od losowej projekcji o tym samym f (przy R-STDP nawet nieco gorszy),
zgodnie z wynikiem 1A (STATUS sek. 3.7).

### E3.2 — H-E3b: **obalona** (w przeciwnym kierunku niż E1′)

Przy wyrównanym f hamowanie fazowe **obniża** dokładność; nachylenia istotne po
korekcie Bonferroniego w 6 z 8 testów. Średnie po 5 sieciach (R-STDP / delta):

| | W_FS_GC = 0 | 1 | 2 | 3 | 5 |
|---|---|---|---|---|---|
| izh, f = 5% | 0.858 / 0.853 | 0.868 / 0.884 | 0.867 / 0.882 | 0.865 / 0.878 | 0.857 / 0.869 |
| izh, f = 20% | 0.858 / 0.909 | 0.797 / 0.891 | 0.764 / 0.879 | 0.773 / 0.870 | 0.734 / 0.855 |
| lif, f = 5% | 0.883 / 0.853 | 0.872 / 0.895 | 0.730 / 0.869 | 0.694 / 0.853 | 0.657 / 0.838 |
| lif, f = 20% | 0.878 / 0.924 | 0.625 / 0.875 | 0.626 / 0.845 | 0.597 / 0.831 | 0.517 / 0.811 |

Wyjątek: słabe hamowanie fazowe (W = 1) przy f = 5% lekko pomaga czytnikowi delta.
W E1′ hamowanie fazowe nie zmieniało *separacji*; tutaj szkodzi *użyteczności* kodu.
Mechanizmu nie badaliśmy (kandydaci: zwrotne hamowanie ucina impulsy najsilniej
pobudzonych neuronów albo dodaje zmienność czasową, której czytnik liczący impulsy
nie wykorzystuje).

### E3.3 — H-E3c: **obalona** (w przeciwnym kierunku), H-E3d: **obalona**

Średnie po 10 przebiegach (5 sieci × 2 kolejności). BWT = zapominanie (bliżej 0 = lepiej).

| warunek | izh × R-STDP: ACC / BWT | lif × R-STDP | izh × delta | lif × delta |
|---|---|---|---|---|
| fixed_dense | 0.285 / −0.469 | 0.266 / −0.641 | 0.207 / −0.975 | 0.215 / −0.967 |
| fixed_sparse | 0.426 / −0.426 | 0.406 / −0.507 | 0.247 / −0.908 | 0.292 / −0.851 |
| **mod_novelty** | 0.270 / −0.688 | 0.283 / −0.715 | 0.206 / −0.975 | 0.215 / −0.964 |
| **fixed_matched** | 0.355 / −0.418 | 0.352 / −0.512 | 0.222 / −0.953 | 0.254 / −0.917 |
| 3f_lr | 0.281 / −0.638 | 0.267 / −0.665 | 0.205 / −0.977 | 0.220 / −0.961 |
| 3f_both | 0.212 / −0.823 | 0.249 / −0.791 | 0.198 / −0.986 | 0.200 / −0.981 |
| mod_novelty_inv | **0.389 / −0.279** | **0.412 / −0.389** | **0.283 / −0.865** | **0.344 / −0.768** |
| oracle_boundary | 0.290 / −0.486 | 0.294 / −0.640 | 0.210 / −0.972 | 0.224 / −0.956 |
| kwta_fly (FlyModel) | **0.653 / −0.057** | (ten sam) | — | — |

- **H-E3c:** `mod_novelty` zapomina **więcej** niż `fixed_matched` we wszystkich 4
  kombinacjach (różnica BWT −0.02 … −0.27, 0/10 dodatnich, p = 0.002). Rzadszy kod
  przy nowości szkodzi.
- **H-E3d:** `mod_novelty` vs `3f_lr` — brak istotnej różnicy (p = 0.13–0.56).
- **Regulator działa zgodnie z założeniem:** na granicy zadania n rośnie
  (np. 0.01 → 0.90) i f spada z 10% do ~3.6%; nie jest to więc wynik źle
  działającej pętli.
- **Eksploracyjnie:** `mod_novelty_inv` (nowość → gęstszy kod) zapomina mniej niż
  `fixed_matched` we wszystkich 4 kombinacjach (+0.09 … +0.15, 8–10/10 dodatnich) i
  mniej niż `fixed_sparse`. Ale `fixed_matched` był dopasowany do średniego f
  `mod_novelty`, nie `mod_novelty_inv` (dla lif × R-STDP: 5.4% vs 7.0%), więc część
  efektu może wynikać z rzadkości. Stąd test potwierdzający z własną kontrolą (sek. 6a).
- **Nakładanie neuronów używanych przez kolejne zadania** (neurony aktywne w ≥ 1%
  obrazów zadania) jest wysokie we wszystkich warunkach (0.6–1.0) i nie tłumaczy
  przewagi `mod_novelty_inv` (izh × R-STDP: 0.84 vs 0.85 dla `fixed_matched`).
- **Reguła delta zapomina prawie całkowicie** w każdym warunku (BWT ≈ −0.9): przy
  wspólnym czytniku 10-klasowym aktywnie obniża wyjścia klas nieobecnych w zadaniu.
- **FlyModel jest daleko najlepszy** (ACC 0.65, BWT −0.06). Jego reguła tylko
  wzmacnia wagi klasy docelowej i z konstrukcji niczego nie osłabia; nasze czytniki
  (R-STDP z R − R̄, delta) osłabiają wagi innych klas. Sposób uczenia czytnika waży
  tu więcej niż poziom rzadkości.

### 12a. Test potwierdzający H-E3e (sieci 5–9, kryterium z sek. 6a) — **nie przeszedł**

BWT(`mod_novelty_inv`) − BWT(`fixed_matched_inv`), 10 przebiegów na kombinację:

| kombinacja | sieci 0–4 (eksploracyjnie) | **sieci 5–9 (potwierdzenie)** |
|---|---|---|
| izh × R-STDP | +0.139, 8/10, p = 0.010 | **+0.066, 7/10, p = 0.275 — nie spełnia** |
| lif × R-STDP | +0.172, 9/10, p = 0.014 | **+0.108, 9/10, p = 0.010 — spełnia** |
| izh × delta (poza werdyktem) | +0.088, 10/10, p = 0.002 | +0.086, 10/10, p = 0.002 |
| lif × delta (poza werdyktem) | +0.166, 10/10, p = 0.002 | +0.162, 10/10, p = 0.002 |

**Werdykt według zapisanego kryterium: H-E3e niepotwierdzona** — wymagało spełnienia
w obu kombinacjach z R-STDP, a przy Izhikevichu efekt ma ten sam znak, ale jest
mniejszy i zmienny (SD różnicy 0.17); `mod_novelty_inv` jest tam praktycznie równy
`fixed_sparse` (BWT −0.424 vs −0.427). Kierunek jest jednak spójny we wszystkich 8
porównaniach (efekt dodatni), a przy czytniku delta i przy LIF + R-STDP efekt jest
duży i powtarzalny. Uczciwy opis: **„nowość → gęstszy kod” zmniejsza zapominanie
względem stałego f o tej samej średniej w większości konfiguracji, ale nie we
wszystkich; przy Izhikevichu z R-STDP nie odróżnia się od stałego rzadkiego kodu.**

**H-E3c powtarza się na nowych sieciach:** `mod_novelty` zapomina więcej niż
`fixed_matched` we wszystkich 4 kombinacjach (0–2/10 dodatnich, p ≤ 0.027).
FlyModel: ACC 0.662, BWT −0.063 (jak w przebiegu głównym).

### 12b. E3.4 — kod × reguła czytnika (eksploracyjnie, f = 5%, 20 przebiegów na neuron)

ACC / BWT, średnie po 10 sieciach × 2 kolejnościach (izh; lif w nawiasie, gdy inny):

| kod \ reguła | FlyModel (tylko klasa docelowa) | R-STDP (R − R̄) | delta |
|---|---|---|---|
| k-WTA (FlyModel) | **0.658 / −0.060** | 0.379 / −0.574 (lif 0.312 / −0.649) | 0.204 / −0.984 |
| DG, impulsy | 0.203 / −0.008 (lif 0.224 / −0.011) | 0.381 / −0.450 (lif 0.355 / −0.541) | 0.244 / −0.911 (lif 0.292 / −0.841) |

- **Zapominanie wyznacza reguła, nie kod.** Przy obu kodach reguła FlyModelu
  zapomina o 0.44–0.59 mniej niż R-STDP i o 0.83–0.92 mniej niż delta (20/20
  przebiegów, p < 0.001). Reguły, które osłabiają wagi innych klas, zapominają
  niezależnie od kodu.
- **Reguła FlyModelu na kodzie DG prawie się nie uczy** (ACC 0.20; BWT ≈ 0 tylko
  dlatego, że nie ma czego zapominać — dokładność na bieżącym zadaniu 0.0–0.57).
  Przyczyna (sprawdzone na izh, sieć 0): nawet po normalizacji wejścia liczba
  aktywnych neuronów DG na obraz waha się od 18 do 242 (5.–95. percentyl, mediana 88),
  podczas gdy k-WTA ma zawsze 100. Reguła „dodaj kod do wag klasy” robi z wag sumę
  kodów, a iloczyn skalarny faworyzuje klasy o „szerokich” kodach. Po normalizacji
  kodu per obraz (‖c‖ = 1): ACC 0.502, BWT −0.059 (dokładność na bieżących
  zadaniach 0.22–0.91) — blisko braku zapominania FlyModelu, ale niższa dokładność.
- To ten sam problem co w E3.0, tylko słabszy: **hamowanie toniczne (globalny próg)
  nie wyrównuje aktywności między wzorcami**, a k-WTA — czyli hamowanie zależne od
  aktywności — tak. Reguła FlyModelu tego wymaga; R-STDP z normalizacją wejścia
  (ĉ = c/‖c‖, sek. 11) jest na to odporna (DG ≈ k-WTA: 0.38 vs 0.38).

**Normalizacja kodu DG per obraz na wszystkich 40 przebiegach** (`dg5n`, dodane
2026-10-22; ACC / BWT):

| reguła FlyModelu | k-WTA | DG (globalny próg) | DG znormalizowany (‖c‖ = 1) |
|---|---|---|---|
| Izhikevich | 0.658 / −0.060 | 0.203 / −0.008 | 0.498 / −0.055 |
| LIF | 0.658 / −0.060 | 0.224 / −0.011 | 0.551 / −0.061 |

Normalizacja odzyskuje większość dokładności i przywraca zapominanie FlyModelu, ale
k-WTA jest nadal lepszy o 0.11–0.16 (20/20, p < 0.001): normalizacja wyrównuje skalę
kodu, a k-WTA także *liczbę* aktywnych neuronów. Dla R-STDP `dg5n` ≡ `dg5` (0.380 vs
0.381) — zgodnie z oczekiwaniem, bo ta reguła już normalizuje wejście (test poprawności).

**Wniosek dla kierunku pracy:** jeśli celem jest uczenie bez zapominania, ważniejsze
od sterowania rzadkością są (1) reguła czytnika, która nie osłabia innych klas,
oraz (2) normalizacja aktywności per wzorzec (k-WTA albo hamowanie zwrotne
zależne od aktywności), a nie tylko globalny próg.

### 12c. E3.5 — wyniki (2026-10-23)

**Werdykt wg sek. 6b: kryterium 1 NIE przeszło** (Δ(+1) < 0 w 24/36 komórkach, **12 istotnie
dodatnich**), kryterium 2 (rgate) — wszystkie 12/12 komórek istotnie dodatnie. 12 komórek
przeciwnych to dokładnie **wszystkie** komórki z czytnikiem `rgate`, w każdej z 6 architektur
(N = 500, 1000, 2000, 5000; fan-in 10, 30, 100) i przy obu neuronach: Δ(+1) od +0.021 do +0.047
(6/6 albo 10/10 dodatnich). Przy R-STDP i delta Δ(+1) jest ujemne we wszystkich 24 komórkach
(od −0.015 do −0.272). **Kierunek efektu „nowość → rzadziej” wyznacza reguła uczenia czytnika,
nie rozmiar warstwy DG ani fan-in.** Δ(−1) („nowość → gęściej”) dodatnie przy R-STDP/delta,
bliskie zera przy rgate. Figura: `figures/fig7_e35_dose_response.png`.

Architektura domyślna, szczegółowo (Δ(g) = BWT(mod g) − BWT(stałe f o tej samej średniej), 10 przebiegów na komórkę:

| neuron × czytnik | ACC (g = 0) | Δ(−1) | Δ(+0.5) | **Δ(+1)** |
|---|---|---|---|---|
| izh × R-STDP | 0.381 | +0.088 (9/10) | −0.118 (2/10) | **−0.263 (0/10, p = 0.002)** |
| izh × delta | 0.229 | +0.088 (10/10) | −0.019 (0/10) | **−0.021 (0/10, p = 0.002)** |
| izh × **rgate** | 0.766 | +0.007 (10/10) | +0.022 (10/10) | **+0.047 (10/10, p = 0.002)** |
| lif × R-STDP | 0.371 | +0.174 (9/10) | −0.146 (0/10) | **−0.249 (0/10, p = 0.002)** |
| lif × delta | 0.263 | +0.165 (10/10) | −0.039 (0/10) | **−0.047 (0/10, p = 0.002)** |
| lif × **rgate** | 0.743 | −0.005 (0/10) | +0.008 (10/10) | **+0.023 (10/10, p = 0.002)** |

**Przy czytniku bez osłabiania (`rgate`) „nowość → rzadziej” zmniejsza zapominanie**
(10/10 w obu neuronach) — kierunek H-E3c. Według kryterium z sek. 6b obalenie H-E3c
**nie jest więc ogólne**: zależy od reguły, którą uczy się sieć. Efekt jest mały, bo
`rgate` i tak prawie nie zapomina (BWT −0.08 → −0.03 przy izh), i ma koszt: przy
Izhikevichu końcowa dokładność spada (ACC 0.731 vs 0.766, 0/10), przy LIF bez zmian
(0.752 vs 0.750). To kompromis stabilność–czułość, ten sam, który dla hamowania w DG
opisują Pérez-Montoyo i in. 2026. Zastrzeżenia: η `rgate` wyszło na brzegu siatki
strojenia (0.01), a f_gęsty dla izh × rgate = 50% (też brzeg).

### 12d. E3.6 — zadanie separacji wzorców z `dg_core` (2026-10-24)

**Werdykt wg sek. 6c: kryterium NIE przeszło** — Δ(+1) < 0 tylko w 3/9 komórkach, 5 istotnie
dodatnich. 6 przebiegów na komórkę (sieci 0–2 × 2 kolejności), Wilcoxon (min. p = 0.031):

| R_in \ czytnik | R-STDP | delta | rgate |
|---|---|---|---|
| 0.5 (ACC przy g = 0: 0.44 / 0.47 / 0.88) | **+0.076 (6/6)** | **+0.343 (6/6)** | **+0.037 (6/6)** |
| 0.75 (0.23 / 0.24 / 0.40) | −0.095 (3/6) | +0.035 (2/6) | **+0.035 (6/6)** |
| 0.9 (0.15 / 0.16 / 0.18) | −0.022 (2/6) | −0.042 (2/6) | **+0.030 (6/6)** |

- **Przy czytniku `rgate` „nowość → rzadziej” zmniejsza zapominanie przy każdym podobieństwie
  wzorców** — jak na MNIST (E3.5).
- Przy małym podobieństwie (R_in = 0.5) pomaga także przy R-STDP i delta.
- Przy dużym podobieństwie (0.75, 0.9) i czytnikach R-STDP/delta efekt Δ(+1) jest nieistotny,
  a wyraźnie pomaga kierunek odwrotny (Δ(−1) = +0.08 … +0.18, 5–6/6) — jak w E3.3.
- Zastrzeżenia: przy R_in = 0.9 dokładności są blisko losowych (0.15–0.18 przy 10 klasach),
  więc te komórki mało rozstrzygają; E3.6 liczone na STAREJ kalibracji `dg_core` (sek. 6c).

### 12e. E3.6x — zadanie separacji wzorców na modelu skalibrowanym do skrawka (2026-10-25)

**Werdykt wg sek. 6e: kryterium NIE przeszło** (Δ(+1) < 0 w 6/9 komórkach, 2 istotnie dodatnie).
Δ(+1) („nowość → rzadziej” vs stałe f o tej samej średniej), w nawiasie stara kalibracja (E3.6):

| R_in \ czytnik | R-STDP | delta | rgate |
|---|---|---|---|
| 0.5 | **+0.127 (6/6)** (+0.076) | −0.333 (0/6) (**+0.343**) | **+0.023 (6/6)** (+0.037) |
| 0.75 | −0.032 (4/6, n.i.) (−0.095) | −0.617 (0/6) (+0.035) | +0.012 (5/6, n.i.) (+0.035) |
| 0.9 | −0.133 (0/6) (−0.022) | −0.483 (0/6) (−0.042) | −0.015 (0/6, n.i.) (+0.030) |

- **Zgodny kierunek z E3.6 w 6/9 komórkach.** Zmiana znaku: delta przy R_in 0.5 i 0.75 (w modelu
  ex vivo reguła delta zapomina dużo silniej przy modulacji — efekty ±0.3–0.6) oraz rgate przy
  R_in 0.9 (tam dokładność ≈ poziom losowy, 0.16, więc komórka nie rozstrzyga).
- **Nowy wzór: kierunek zależy od podobieństwa wzorców.** Przy mało podobnych wzorcach
  (R_in 0.5) „nowość → rzadziej” pomaga dla R-STDP i rgate; przy bardzo podobnych (0.9)
  szkodzi dla R-STDP i delta, a pomaga „nowość → gęściej” (Δ(−1) = +0.08 … +0.60). To zgadza
  się z Pérez-Montoyo i in. 2026: słabsze hamowanie przy kodowaniu podobnych doświadczeń
  poprawia ich późniejsze rozróżnianie.
- Przy rgate efekty są małe w liczbach bezwzględnych (≤ 0.03), jak na MNIST.
- Zastrzeżenia: przy R_in 0.75–0.9 dokładności są niskie (0.15–0.30); najniższe poziomy f
  w praktyce 4–6% (sek. 6e); kalibracja ex vivo nie odtwarza efektu gabazyny (×1.25 vs ×1.6).

### 12f. E3.8 — test mechanizmu (2026-10-27)

**Werdykt wg sek. 6f: mechanizm „rozcieńczania” NIE jest poparty** (H-M1 odwrotnie, H-M4 nie
przeszło); rola osłabiania wag jest jednak widoczna. 10 przebiegów na neuron:

| kryterium | Izhikevich | LIF | wynik |
|---|---|---|---|
| **H-M1** szkoda w oknach nowości: „gęściej” < stałe f (ta sama ocena) | R-STDP +0.016 (n.i.), delta **+0.153 (10/10)** | R-STDP +0.016 (n.i.), delta **+0.152 (10/10)** | ❌ **odwrotnie**: przy „nowość → gęściej” *więcej* zmian trafia w wagi starych klas, a mimo to zapominanie jest mniejsze |
| **H-M2** bez normalizacji przewaga „gęściej” maleje | R-STDP −0.105 (n.i.), delta **−0.055 (0/10, p = 0.002)** | R-STDP −0.064 (n.i.), delta **−0.107 (0/10, p = 0.002)** | ✅ dla delty, ❌ dla R-STDP |
| **H-M3** „gęściej” lepsze od stałego f ocenianego na tym samym poziomie | R-STDP +0.050 (9/10, p = 0.084), delta **+0.054 (10/10)** | R-STDP +0.132 (7/10, p = 0.027), delta **+0.089 (10/10)** | ✅ dla delty, ⚠️ R-STDP (kierunek zgodny, kryterium niespełnione) |
| **H-M4** znak Δ(+1) zmienia się z udziałem osłabiania λ | λ = 0: **+0.047 (10/10)**; λ = 0.25: **−0.032 (0/10)**; λ ≥ 0.5: ≈ 0 | λ = 0: **+0.023 (10/10)**; λ = 0.25: **−0.006 (1/10)**; λ ≥ 0.75: +0.011 | ❌ wg kryterium (przy λ = 1 nie ujemne), ale znak odwraca się już przy λ = 0.25 |

Co z tego wynika:
- **Osłabianie odwraca kierunek — i to już niewielkie.** Wystarczy λ = 0.25 (przy pomyłce wagi
  maleją o ćwierć tego, o ile rosną przy trafieniu), by „nowość → rzadziej” z pomocnego stało się
  szkodliwe (10/10 → 0/10 i 1/10). Przy λ ≥ 0.5 reguła przestaje się uczyć (ACC przy stałym f:
  0.21 → 0.19 dla Izhikevicha), więc różnice znikają — dlatego kryterium przy λ = 1 nie przeszło.
- **Przewaga „nowość → gęściej” przy osłabianiu nie jest artefaktem poziomu oceny** (H-M3:
  przetrwała kontrolę dla delty, kierunek zgodny dla R-STDP), ale **nie wynika z rozcieńczania
  szkody** (H-M1 odwrotnie). Nowa hipoteza do sprawdzenia: przy regułach z osłabianiem
  zapominanie w scenariuszu class-incremental to głównie *przewaga nowych klas* (ich wyjścia
  wygrywają na obrazach starych klas), a nie zniszczenie starych wag; gęsty kod przy nauce nowych
  klas rozkłada ich wagi na wiele neuronów, więc przy ocenie na rzadkim kodzie nowe klasy mają
  słabsze wyjścia i mniej „przejmują” stare obrazy.
- Normalizacja per obraz ma znaczenie dla delty (bez niej przewaga „gęściej” maleje o połowę),
  nie dla R-STDP.

### 12g. E3.7 — sieć z warstwą ukrytą uczoną trójczynnikowo (2026-10-27)

**Werdykt wg sek. 6g: H-L1 nie przeszło — test nierozstrzygający.** 10 przebiegów na komórkę:

| wariant × neuron | ACC (stałe f) | BWT (stałe f) | Δ(+1) | Δ(−1) |
|---|---|---|---|---|
| agrel (z osłabianiem) × Izhikevich | 0.185 | −0.947 | +0.004 (5/10, n.i.) | +0.007 (8/10) |
| agrel × LIF | 0.175 | −0.957 | +0.006 (5/10, n.i.) | +0.018 (10/10) |
| agrel_pos (bez osłabiania) × Izhikevich | 0.162 | −0.919 | −0.016 (1/10, p = 0.004) | +0.032 (10/10) |
| agrel_pos × LIF | 0.167 | −0.922 | −0.020 (0/10, p = 0.002) | +0.044 (10/10) |

- **Obie wersje zapominają prawie całkowicie** (ACC ≈ 0.17, czyli „pamięta tylko ostatnie
  zadanie”), więc pytanie o kierunek modulacji jest tu słabo postawione.
- **Wariant „bez osłabiania” nie jest w praktyce bez osłabiania.** Skalowanie synaptyczne
  normalizuje wagi każdej jednostki ukrytej, a te jednostki są wspólne dla wszystkich klas:
  wzmocnienie wejść dla nowej klasy obniża (po normalizacji) wejścia używane przez stare klasy —
  to osłabianie heterosynaptyczne. W czytniku `rgate` tego nie było, bo każda kolumna wag
  należy do jednej klasy. Zgodnie z tym w obu wariantach zachowanie przypomina reguły
  z osłabianiem (Δ(−1) > 0, Δ(+1) ≤ 0).
- **Następny krok dla tej osi:** warstwa ukryta bez normalizacji wspólnej dla klas (np. ograniczenie
  wag zamiast normalizacji, albo pule jednostek przypisane wyjściom), żeby rzeczywiście mieć
  wariant bez osłabiania.

### 12h. E3.9 — przewaga nowych klas czy zniszczenie starych wag? (2026-10-29)

**Werdykt wg sek. 6h: mechanizm „przewagi nowych klas” poparty dla delty, dla R-STDP częściowo**
(H-R1, H-R2, H-R4 ✅ wszędzie; H-R3 ✅ dla delty, ❌ dla R-STDP). 10 przebiegów na komórkę,
obrazy testowe cyfr 0–7 po nauce wszystkich zadań, stałe f (`matched_mod`):

| czytnik × neuron | dokładność 10-klasowa | w obrębie zadania | po wyrównaniu wyjść | błędy → nowsze klasy | błędy → ostatnie zadanie |
|---|---|---|---|---|---|
| R-STDP × Izhikevich | 0.36 | **0.91** | 0.73 | 0.96 | 0.55 |
| R-STDP × LIF | 0.32 | **0.92** | 0.76 | 0.99 | 0.92 |
| delta × Izhikevich | 0.04 | **0.85** | 0.53 | 1.00 | 0.99 |
| delta × LIF | 0.08 | **0.83** | 0.54 | 1.00 | 0.99 |
| rgate × Izhikevich | 0.79 | 0.96 | 0.79 | 0.52 | 0.34 |
| rgate × LIF | 0.78 | 0.95 | 0.77 | 0.51 | 0.30 |

H-R3 („nowość → gęściej” vs stałe f o tej samej średniej i tej samej ocenie): część błędów
wskazujących ostatnie zadanie mniejsza o 0.025 (Izh.) i 0.070 (LIF) dla delty, 10/10, p = 0.002,
przy niezmienionej dokładności w obrębie zadania (−0.002, −0.008) ✅. Dla R-STDP różnica jest
większa (−0.26, −0.21), ale niespójna (5/10, 7/10; p = 0.16), a dokładność w obrębie zadania
spada o 0.04–0.05 (próg 0.03) ❌.

Co z tego wynika:
- **Przy regułach z osłabianiem stara wiedza w większości przetrwa.** Gdy wybór ogranicza się do
  2 klas właściwego zadania, czytnik nadal rozpoznaje 83–92% starych obrazów; prawie wszystkie
  błędy to obrazy „przejęte” przez klasy nowszych zadań (dla delty — niemal wyłącznie ostatniego).
  Zwykła dokładność (0.04–0.36) mierzy więc głównie przechylenie wyjść, nie utratę wiedzy.
- **Samo wyrównanie skali wyjść odzyskuje 0.36–0.49 dokładności** (H-R4); korekta „z wyrocznią”
  korzysta z danych starych klas, więc to miara ukrytej wiedzy, nie metoda.
- **„Nowość → gęściej” pomaga, bo zmniejsza przejmowanie, nie dlatego, że chroni wiedzę** —
  dla delty wiedza w obrębie zadania jest ta sama, mniej obrazów wygrywa ostatnia klasa.
  „Nowość → rzadziej” robi odwrotnie: R-STDP 96–97% błędów → ostatnie zadanie.
- **rgate nie ma tego wzorca:** błędy rozkładają się po równo na klasy starsze i nowsze, a korekta
  nic nie daje — to zapominanie innego rodzaju (mniejsze i bez przechylenia). Tu „nowość →
  rzadziej” zmniejsza część błędów → ostatnie zadanie (0.34 → 0.11 u Izh.).
- W sumie: przy regułach z osłabianiem wybór kierunku modulacji to w praktyce sterowanie
  przechyleniem między starymi a nowymi wyjściami. To łączy E3 z literaturą o korekcji
  przechylenia w class-incremental (Wu i in. 2019 BiC, Hou i in. 2019) — gęsty kod przy nowości
  działa jak biologiczny odpowiednik takiej korekty.

### 12i. E3.7b — warstwa ukryta bez osłabiania heterosynaptycznego (2026-10-29)

**Werdykt wg sek. 6i: H-L1b nierozstrzygające** — rozstrzygające są tylko 2 z 6 komórek (wymagano
≥ 4). 10 przebiegów na komórkę:

| wariant × neuron | ACC (stałe f) | BWT (stałe f) | Δ(+1) | Δ(−1) | rozstrzyga? |
|---|---|---|---|---|---|
| `pos_pool` (pule na klasę, tylko nagroda) × Izh. | **0.71** | −0.07 | **+0.022 (10/10, p = 0.002)** | −0.019 (1/10) | ✅ tak, zgodne z przewidywaniem |
| `pos_pool` × LIF | **0.73** | −0.07 | **+0.020 (10/10, p = 0.002)** | −0.017 (0/10) | ✅ tak, zgodne |
| `pos_bound` (wspólne, ograniczone, tylko nagroda) × Izh. | 0.18 | −0.73 | +0.184 (10/10) | +0.001 | ❌ nie (ACC ≤ 0.25) |
| `pos_bound` × LIF | 0.19 | −0.71 | +0.189 (10/10) | +0.014 | ❌ nie |
| `agrel_bound` (wspólne, ograniczone, z osłabianiem) × Izh. | 0.12 | −0.64 | +0.051 (8/10, n.i.) | −0.015 | ❌ nie |
| `agrel_bound` × LIF | 0.12 | −0.71 | −0.040 (4/10, n.i.) | +0.114 (8/10) | ❌ nie |

- **Gdy jednostki ukryte należą do jednej klasy, zasada przenosi się na warstwę ukrytą**:
  `pos_pool` uczy się dobrze (ACC 0.71–0.73, mało zapomina, jak `rgate`), a „nowość → rzadziej”
  pomaga w 20/20 przebiegach, „nowość → gęściej” szkodzi — ten sam wzorzec co `rgate` (E3.5).
- **Wspólna warstwa ukryta bez normalizacji nadal zapomina prawie całkowicie** (`pos_bound`,
  BWT ≈ −0.72) mimo braku jakiegokolwiek osłabiania. Interferencja nie wymaga więc osłabiania:
  wzmacnianie wejść jednostek wspólnych dla klas zmienia też to, co czytają stare klasy.
  W tym wariancie „nowość → rzadziej” pomaga mocno (+0.18, 10/10), ale przy ACC 0.18 to raczej
  „mniej katastrofalnie” niż ochrona.
- **`agrel_bound` się nie uczy** (ACC 0.12, czyli poniżej „pamięta tylko ostatnie zadanie”) —
  osłabianie bez normalizacji destabilizuje sieć; nic z tego nie wnioskujemy.
- Wniosek ostrożny: zasada „bez osłabiania → rzadziej przy nowości” obowiązuje też dla sieci
  z warstwą ukrytą, *o ile* jej reprezentacje nie są wspólne dla klas. Uczciwy test wspólnej warstwy
  wymaga reguły, która w ogóle uczy się bez katastrofy (np. modulacja plastyczności warstwy ukrytej
  nowością zamiast samej rzadkości).

---


### 12j. E3.9h — rozbicie błędów dla warstwy ukrytej (2026-10-29)

**Werdykt wg sek. 6j: zniszczenie reprezentacji** w 3 z 4 komórek wspólnej warstwy (`agrel_pos`
× LIF — mieszane, `acc_within` 0.67, tuż powyżej progu 0.65). 10 przebiegów, warunek `fixed`:

| wariant × neuron | acc 10 klas | w obrębie zadania | po wyrównaniu | błędy → nowsze | → ostatnie | werdykt |
|---|---|---|---|---|---|---|
| `pos_bound` × Izh. | 0.08 | 0.61 | 0.15 | 0.97 | 0.59 | zniszczenie |
| `pos_bound` × LIF | 0.09 | 0.62 | 0.16 | 0.97 | 0.56 | zniszczenie |
| `agrel_pos` × Izh. | 0.00 | 0.62 | 0.23 | 1.00 | 1.00 | zniszczenie |
| `agrel_pos` × LIF | 0.00 | 0.67 | 0.25 | 1.00 | 1.00 | mieszane |
| `pos_pool` × Izh. | 0.75 | 0.90 | 0.74 | 0.47 | 0.29 | mieszane (mało zapomina) |
| `pos_pool` × LIF | 0.77 | 0.94 | 0.76 | 0.47 | 0.28 | mieszane (mało zapomina) |

- Wspólna warstwa ukryta **niszczy** wiedzę o starych klasach (w obrębie zadania 0.61–0.67 vs
  0.83–0.92 dla czytników liniowych w E3.9), a wyrównanie wyjść prawie nic nie odzyskuje
  (+0.07–0.25). Mechanizm zapominania jest więc inny niż w czytniku liniowym: nie tylko przechylenie
  wyjść, ale przepisanie reprezentacji ukrytej.
- „Nowość → rzadziej” w `pos_bound` (Δ BWT +0.18 w E3.7b) działa głównie przez **mniej przejmowania**
  (błędy → ostatnie zadanie −0.39, 10/10, p = 0.002), a wiedzę chroni słabo (`acc_within` +0.025;
  Izh. 9/10, p = 0.02; LIF 6/10, n.i.). W `pos_pool` to samo w mniejszej skali (−0.10…−0.11, 10/10;
  `acc_within` +0.018).
- `pos_pool` (i rgate w E3.9): błędy rozłożone równo na klasy starsze i nowsze — brak przechylenia.

### 12k. Fig. 1 do f = 90% (2026-10-29, opisowo, sek. 6k)

| f | DG + R-STDP (Izh. / LIF) | DG + delta | sufit (logistyczna) | los. projekcja + R-STDP | dekorelacja | K (Izh. / LIF) |
|---|---|---|---|---|---|---|
| 50% | 0.73 / 0.78 | 0.89 / 0.91 | 0.93 / 0.95 | 0.78 / 0.76 | 0.22 / 0.21 | 8.3 / −0.9 |
| 70% | 0.76 / 0.67 | 0.86 / 0.87 | 0.92 / 0.93 | 0.72 / 0.75 | 0.21 / 0.20 | 6.7 / −2.2 |
| 90% | 0.55 / 0.55 | 0.84 / 0.85 | 0.90 / 0.91 | 0.59 / 0.57 | 0.20 / 0.19 | 4.5 / −4.0 |

Po maksimum dokładność dalej spada; dla R-STDP gwałtownie i z dużym rozrzutem między sieciami
(przy 90%: 0.38–0.68), przy czym losowa projekcja spada tak samo — to własność czytnika przy gęstym
kodzie. Dekorelacja maleje monotonicznie do końca. Przy LIF i f = 90% próg G_crit = 4 + K ≈ 0
(neurony na granicy strzelania bez wejścia).

### 12l. E3.10 — sterowanie rzadkością a korekta przechylenia WA (2026-11-02)

**Werdykt wg sek. 6l: „sterowanie dodaje coś ponad WA” (H-W2 w 4/4 komórkach) — ale z dwoma
zastrzeżeniami, które zmieniają interpretację.** 10 przebiegów na komórkę, BWT (ACC w nawiasie):

| komórka | stałe f | gęściej | stałe f + WA | gęściej + WA | H-W1: WA pomaga | H-W2: gęściej ponad WA | ponad WA, kontrola oceny |
|---|---|---|---|---|---|---|---|
| izh × R-STDP | −0.42 (0.36) | −0.34 (0.36) | **−0.84** (0.26) | −0.36 (0.34) | ❌ −0.41 (0/10) | +0.47 (10/10) | +0.42 (10/10) |
| lif × R-STDP | −0.56 (0.36) | −0.39 (0.41) | **−0.80** (0.31) | −0.67 (0.32) | ❌ −0.24 (0/10) | +0.13 (10/10) | +0.08 (7/10, n.i.) |
| izh × delta | −0.95 (0.22) | −0.87 (0.28) | −0.87 (0.29) | −0.82 (0.32) | ✅ +0.09 (10/10) | +0.05 (10/10) | **−0.01 (0/10)** |
| lif × delta | −0.93 (0.24) | −0.77 (0.34) | −0.86 (0.30) | −0.76 (0.37) | ✅ +0.08 (10/10) | +0.10 (10/10) | **−0.01 (0/10)** |

- **Przy R-STDP WA szkodzi** (zapominanie rośnie o 0.24–0.41) — test poprawności H-W1 nie przeszedł,
  więc dla R-STDP porównanie „ponad WA” odbywa się względem zepsutej korekty i nie rozstrzyga.
  Prawdopodobna przyczyna (niesprawdzona): wagi R-STDP mają oba znaki, więc norma kolumny nie mierzy
  przewagi wyjścia i wyrównanie norm wzmacnia nowe klasy zamiast je osłabiać.
- **Przy delcie WA działa** (+0.08…+0.09), a „nowość → gęściej” dodaje jeszcze +0.05…+0.10 — ale
  **względem stałego f ocenianego na tym samym poziomie przewaga znika** (−0.01, 0/10). Bez WA ta
  kontrola przewagi nie usuwała (E3.8: +0.05, +0.09). Po korekcie przechylenia z dynamicznego
  sterowania zostaje więc tylko efekt poziomu, na którym ocenia się sieć (rzadki kod przy teście).
- Wniosek dla Q-ML1: przy delcie standardowa korekta przechylenia + wybór poziomu oceny zastępują
  „nowość → gęściej”; przy R-STDP potrzebna inna korekta (np. przesunięcie wyjść jak w BiC) —
  dopiero wtedy pytanie będzie rozstrzygnięte.

### 12m. E3.11 — potwierdzenie na sieciach 5–9 (2026-11-02)

**E3.5 (architektura domyślna): 5/6 — według kryterium NIE potwierdzone** (wymagano 6/6):

| neuron × czytnik | Δ(+1) sieci 5–9 | wynik | Δ(−1) sieci 5–9 |
|---|---|---|---|
| izh × R-STDP | −0.164 (0/10, p = 0.002) | ✅ | +0.123 (8/10) |
| izh × delta | −0.021 (0/10, p = 0.002) | ✅ | +0.086 (10/10) |
| izh × rgate | **+0.046 (10/10, p = 0.002)** | ✅ | +0.007 |
| lif × R-STDP | −0.124 (3/10, p = 0.064) | ❌ kierunek zgodny, za słabo | +0.102 (8/10) |
| lif × delta | −0.050 (0/10, p = 0.002) | ✅ | +0.163 (10/10) |
| lif × rgate | **+0.022 (10/10, p = 0.002)** | ✅ | −0.005 |

Kluczowe odwrócenie kierunku przy rgate powtarza się 20/20 na nowych sieciach (z prawie identycznymi
wartościami jak na sieciach 0–4: +0.047 / +0.023).

**E3.9: potwierdzone** — ten sam wzór co na sieciach 0–4: H-R1 i H-R2 przechodzą dla R-STDP i delty
u obu neuronów (w obrębie zadania 0.82–0.92, 98–100% błędów → nowsze klasy), H-R3 przechodzi dla
delty (10/10), dla R-STDP znowu nie (7/10, p = 0.055 i 0.19; kierunek zgodny).

### 12n. E3.12/E3.13 — mapa warunków, wyniki częściowe N = 1000–5000 (2026-11-03; N = 10 000 i 20 000 w toku)

24 komórki, 10 przebiegów na komórkę, Split-MNIST, sieci 0–4 (eksploracja, prereg.md sek. 6n).
**Kandydaci wg reguły:** tylko E3.12 × R-STDP × „nowość → gęściej” przy N = 2000 i 5000.

| E3.12: nowość steruje k w k-WTA | stałe f: ACC / BWT | Δ(+1) rzadziej | Δ(−1) gęściej | ΔACC gęściej | Δ(−1) kontrola oceny |
|---|---|---|---|---|---|
| R-STDP, N = 1000 | 0.25 / −0.58 | −0.25 (0/10) | +0.20 (8/10) | +0.08 | +0.13 |
| **R-STDP, N = 2000** | 0.27 / −0.48 | −0.41 (0/10) | **+0.26 (10/10)** | +0.08 | +0.18 |
| **R-STDP, N = 5000** | 0.21 / −0.49 | −0.31 (1/10) | **+0.30 (9/10)** | +0.10 | +0.24 |
| rgate, N = 1000–5000 | 0.75–0.78 / −0.07 | **+0.016…+0.019 (10/10)**, ΔACC −0.004…−0.006 — poniżej progu 0.02 | −0.001…−0.007 | | |
| fly, N = 1000–5000 | 0.70–0.72 / −0.07 | +0.06…+0.07, ale ΔACC **−0.40** | −0.31 | −0.09 | |
| delta, N = 1000–5000 | 0.20 / −0.99 | ≈ 0 | +0.003…+0.016 | | |

**E3.13 (rekrutacja rzadko używanych neuronów): 0 kandydatów.** rgate: rec względem fixed −0.005…−0.006 (0/10),
ACC −0.01; R-STDP: −0.04…−0.19, niespójnie; fly: +0.01…+0.02 przy ΔACC −0.06; delta ≈ 0.

Uwagi: (1) R-STDP z „gęściej” ma duży efekt, ale końcowa ACC ≈ 0.35 wobec 0.77 dla rgate. (2) Spadek ACC przy fly to
najpewniej cecha reguły: sumuje surowe kody bez normalizacji, więc klasy uczone przy innym k mają inną skalę — do sprawdzenia.
(3) Rozmiar warstwy N w tym zakresie nie zmienia kierunku żadnego efektu.

**Uzupełnienie 2026-11-04 (N = 10 000 i 20 000; N = 20 000 × kwta niekompletne dla rgate i fly):** nowy kandydat
k-WTA × R-STDP × „gęściej” przy N = 10 000 (+0.31, 9/10, ACC +0.14); przy N = 20 000 efekt słabszy i poniżej reguły
(+0.13, 8/10, p = 0.11). rgate × „rzadziej” bez zmian: +0.016 (10/10), ΔACC −0.009. Rekrutacja: nadal 0 kandydatów.
Razem 3 kandydatów na 40 komórek.

### 12o. E3.14 — sieci głębokie (2026-11-04; sieci 0–4, eksploracja, prereg.md sek. 6o)

**Przewidywanie z E3.5 zgodne przy CE maskowanej; przy pełnej CE nierozstrzygalne.** Kandydaci: `masked` × D1 × H {2000, 5000} × „rzadziej”.

| komórka | stałe f: ACC / BWT | w obrębie zadania | Δ(+1) rzadziej (ΔACC) | Δ(−1) gęściej |
|---|---|---|---|---|
| ce, wszystkie 9 | 0.20 / −0.99 | 0.59–0.95 | ≈ 0 (podłoga) | ≈ 0 |
| masked D1 H500 | 0.48 / −0.46 | 0.98 | +0.07 (8/10), +0.03 | −0.17 (0/10) |
| **masked D1 H2000** | 0.50 / −0.49 | 0.98 | **+0.10 (10/10), +0.03** | −0.12 (0/10) |
| **masked D1 H5000** | 0.54 / −0.45 | 0.98 | **+0.09 (10/10), +0.01** | −0.11 (0/10) |
| masked D2 H500 / H2000 / H5000 | 0.28 / 0.36 / 0.42 | 0.79–0.92 | +0.09 (8/10) / +0.13 (9/10, ΔACC −0.013) / +0.02 (6/10) | ≈ 0 |
| masked D3 | 0.15–0.16 | 0.65–0.71 | +0.02…+0.07, niespójnie | ≈ 0…+0.09 |

- Głębsze sieci z k-WTA 5% uczą się **gorzej** (ACC 0.50 → 0.36 → 0.16 przy H2000; bez k-WTA 0.49 → 0.42 → 0.22).
- Rekrutacja: 0 kandydatów (+0.03…+0.04 względem `fixed` przy D1, ale nie względem `rec_always`). EWC praktycznie nie pomaga.
- Zastrzeżenia: lr = 0.3 we wszystkich komórkach, czyli brzeg siatki; λ w większości na dolnym brzegu (10); ACC nadal niższa niż rgate na k-WTA (0.77–0.79).

### 12p. E3.15 — potwierdzenie k-WTA na sieciach 5–9 (2026-11-04)

**R-STDP × „gęściej” (kandydaci z mapy): NIE potwierdzone** (wymagane oba zadania). MNIST: N = 5000 +0.28 (9/10) ✅; N = 2000 +0.23 (7/10) ❌;
N = 10 000 +0.17 (8/10, p = 0.064) ❌. Fashion-MNIST: wszystkie ❌ (+0.08, −0.05, +0.05; p ≥ 0.16).
**rgate × „rzadziej” (test spoza reguły): potwierdzone na MNIST 3/3** (+0.014…+0.018, 9–10/10, ΔACC −0.007…−0.009) **i Fashion-MNIST 3/3**
(+0.009…+0.013, ΔACC −0.009…−0.020; ACC 0.61–0.62). Efekt mały, odtwarzalny, z małym kosztem ACC.
**CIFAR-10: nieważne** (ACC 0.11–0.15, η z MNIST za małe) — powtórka wg sek. 6q w toku.

### 12q. Potwierdzenie CE maskowanej, powtórka CIFAR-10 i rozbicie BWT (2026-11-05; prereg.md sek. 6q; rozbicie post hoc)

**Rozbicie BWT.** BWT zależy też od tego, ile sieć nauczyła się na początku. Dlatego liczymy osobno: `nauka` (dokładność tuż po zadaniu), `stare na końcu` (zadania 1–4 po nauce wszystkich),
`ostatnie` (zadanie 5). Różnice względem stałego f o tej samej średniej, 10 przebiegów, sieci 5–9:

| warunek | BWT | nauka | stare na końcu | ostatnie | ACC |
|---|---|---|---|---|---|
| masked D1 H2000, MNIST, rzadziej | +0.108 | −0.065 | **+0.062 (9/10)** | −0.141 | +0.021 |
| masked D1 H5000, MNIST | +0.103 | −0.071 | **+0.049 (10/10)** | −0.140 | +0.011 |
| masked D1 H2000, Fashion | +0.129 | −0.053 | **+0.115 (10/10)** | −0.210 | +0.050 |
| masked D1 H5000, Fashion | +0.093 | −0.057 | **+0.074 (10/10)** | −0.209 | +0.017 |
| masked D1 H2000, CIFAR-10 | +0.035 | −0.056 | −0.008 (6/10) | −0.111 | −0.029 |
| masked D1 H5000, CIFAR-10 | +0.042 | −0.107 | −0.040 (1/10) | −0.208 | −0.074 |

- **Wg kryterium BWT (sek. 6q) CE maskowana × D1 × „rzadziej” przechodzi na wszystkich 3 zadaniach, ale na CIFAR-10 to tylko słabsze uczenie**: stare zadania nie są lepsze, a ACC spada.
  D2 H2000 (test spoza reguły) nie przeszło na żadnym zadaniu.
- Na MNIST i Fashion-MNIST zysk jest prawdziwy, ale opłacony ostatnim zadaniem: sterowanie przesuwa równowagę między starymi a nowymi klasami; netto ACC +0.01…+0.05.
- Przy `masked` „gęściej” stale ma BWT gorsze (0/10); na CIFAR-10 daje za to ACC +0.04…+0.05 (nauka +0.15…+0.24).
- Odniesienia: bez k-WTA (`relu`) ACC 0.48–0.51 / 0.31–0.34 / 0.65–0.66 (MNIST / Fashion / CIFAR-10) — na CIFAR-10 k-WTA sam kosztuje. EWC prawie bez zysku.

**k-WTA × rgate, ponownie na nowej mierze:** MNIST N = 2000: stare na końcu +0.008; Fashion N = 2000: **−0.023**; zysk w BWT to tam głównie słabsza nauka.
**CIFAR-10 z nowym η (rgate ACC 0.62–0.69):** formalnie „potwierdzone” obydwa kierunki (+0.09…+0.11), ale nauka −0.26…−0.33, ACC −0.17…−0.25 — artefakt, nie efekt.
**R-STDP na CIFAR-10:** ACC 0.12–0.13 < 0.25 → nieważne wg warunku z sek. 6q.

**E3.5 na nowej mierze (spiking DG, N = 2000, sieci 0–4 i 5–9):** zasada kierunku **zostaje**:
rgate × „rzadziej” stare na końcu +0.014…+0.024 (10/10 w obu zestawach; ACC −0.035 Izh., ≈ 0 LIF); delta × „gęściej” **+0.076…+0.135 (10/10; ACC +0.06…+0.10)**; delta × „rzadziej” −0.02…−0.05 (0/10);
R-STDP × „rzadziej” −0.03…−0.15, R-STDP × „gęściej” +0.05…+0.10 (niespójnie). Wnioski z BWT w sek. 12c trzeba czytać razem z tą tabelą: wielkości efektów były zawyżone, kierunek nie.

### 12r. E3.16 — korekta wyjść WA a sterowanie rzadkością przy CE maskowanej (2026-11-05; sieci 10–14, prereg.md sek. 6r)

**Werdykt: MNIST i CIFAR-10 — korekta wystarcza; Fashion-MNIST — nie rozstrzyga** (H-S1 nie przeszło przy H2000). H-S2 i H-S3 nie przeszły w żadnej komórce.
Średnie: stare zadania na końcu / ACC (H2000; H5000):

| warunek | MNIST | Fashion-MNIST | CIFAR-10 |
|---|---|---|---|
| stałe f | 0.41 / 0.49; 0.44 / 0.52 | 0.24 / 0.29; 0.24 / 0.30 | 0.57 / 0.53; 0.61 / 0.59 |
| „rzadziej” | 0.48 / 0.52; 0.49 / 0.53 | 0.31 / 0.30; 0.32 / 0.32 | 0.54 / 0.49; 0.57 / 0.51 |
| stałe f + WA | **0.49 / 0.56; 0.55 / 0.60** | 0.25 / 0.29; 0.28 / 0.32 | 0.60 / 0.57; 0.63 / 0.63 |
| „rzadziej” + WA | 0.54 / 0.57; 0.57 / 0.58 | 0.28 / 0.26; 0.30 / 0.26 | 0.58 / 0.55; 0.59 / 0.55 |
| bez k-WTA + WA | 0.52 / 0.57; 0.54 / 0.59 | **0.34 / 0.38; 0.37 / 0.42** | **0.66 / 0.68; 0.67 / 0.69** |

- Efekt „rzadziej” na starych zadaniach na MNIST powtarza się na nowych sieciach (0.41 → 0.48), także z WA (+0.02…+0.05), ale ACC tego nie niesie: ostatnie zadanie traci więcej.
- Sama korekta daje wyższą ACC niż sterowanie na MNIST (H-S3: −0.03…−0.07) i CIFAR-10 (−0.08…−0.11), a na Fashion-MNIST nie ma różnicy. Opisowo najlepsza na Fashion-MNIST i CIFAR-10 jest sieć bez k-WTA z WA.
- Wniosek: przy CE maskowanej sterowanie rzadkością nie wnosi korzyści w ACC ponad standardową korektę wyjść.

### 12s. E3.17 — scenariusze, przełączanie podsieci, kontrole poziomu oceny (2026-11-05; prereg.md sek. 6s; eksploracja, sieci 0–4)

**Kontrola oceny, CE maskowana (sieci 10–14): „rzadziej” trzyma się na MNIST i Fashion-MNIST** — stare na końcu +0.05…+0.07 (9–10/10), ACC +0.03 względem `matched_mod_evalrest`; na CIFAR-10 bez efektu (+0.01…+0.02, n.i.).

**Kontrola oceny, E3.6x: WYCOFANIE.** Po ocenie kontroli na tym samym poziomie znikają efekty w BWT, w starych zadaniach i w ACC (6 przebiegów; np. R_in 0.5 × rgate: stare +0.40 → +0.01, ACC +0.34 → −0.01;
R_in 0.5 × delta: BWT −0.33 → +0.05). **Nie ma dowodu na to, że kierunek zależy od podobieństwa wzorców (sek. 12e), ani na zgodność z Pérez-Montoyo i in. 2026.** Wcześniejszy wzór był w dużej mierze efektem poziomu oceny.

**Mapa E3.17** (stare na końcu / ACC; H2000; kandydaci wg reguły: `parity` × D1 × `ctx_n` i `split_ce` × D2 × `inv`):

| komórka | stałe f | bez k-WTA | EWC | `ctx_n` | `ctx_rand` | `ctx_o` | `xdg` |
|---|---|---|---|---|---|---|---|
| **parity D1** | 0.52 / 0.61 | 0.53 / 0.62 | 0.56 / 0.64 | **0.74 / 0.75** | 0.64 / 0.69 | 0.73 / 0.75 | 0.93 / 0.94 |
| parity D2 | 0.52 / 0.61 | 0.53 / 0.62 | 0.53 / 0.62 | **0.81 / 0.77** | 0.73 / 0.74 | 0.81 / 0.80 | 0.97 / 0.97 |
| parity D3 | 0.52 / 0.61 | 0.53 / 0.62 | 0.53 / 0.62 | 0.70 / 0.69 | 0.67 / 0.69 | 0.75 / 0.71 | 0.93 / 0.94 |
| split_masked D2 | 0.27 / 0.36 | 0.33 / 0.42 | 0.29 / 0.35 | 0.31 / 0.35 | 0.44 / 0.41 | 0.61 / 0.55 | 0.97 / 0.97 |
| permuted D1–D3 | 0.88–0.91 | 0.77–0.91 | 0.90–0.92 | 0.59–0.87, gorzej | 0.78–0.88 | 0.80–0.89 | 0.92–0.93 |
| split_ce D2 | 0.85 / 0.87 | 0.95 / 0.96 | 0.85 / 0.87 | 0.80 / 0.84 | 0.82 / 0.85 | 0.87 / 0.88 | 0.98 / 0.98 |

- **Parzystość:** przełączanie podsieci nowością, bez etykiet zadań: ACC +0.14 względem stałego kodu, +0.06 względem przełączeń losowych, tyle co przełączenia na znanych granicach. EWC +0.03.
- Wykrywanie granic nieprecyzyjne: 24% przełączeń przy granicach, limit 10 kontekstów wyczerpany ok. 38 000 obrazów. Luka do `xdg` (0.75 → 0.94) to głównie brak numeru zadania przy teście.
- `split_ce` D2 × `inv`: +0.09…+0.10 (9/10) względem obu kontroli, ale `relu` 0.95 > `inv` 0.88. Trop post hoc z D3 się nie powtórzył (+0.02…+0.04, n.i.).
- `permuted`: zapominania prawie nie ma przy tej skali (0.90), więc sterowanie nie ma czego ratować. Rekrutacja: 0 kandydatów.

### 12t. E3.18 — kontrola oceny E3.5 i potwierdzenie kandydatów (2026-11-06; prereg.md sek. 6t)

**Kontrola oceny E3.5 (sieci 0–9, 20 przebiegów): zasada kierunku STOI wg kryterium**, ale jako kompromis. Stare zadania na końcu względem `matched_evalrest`:

| reguła × kierunek | Izhikevich | LIF | ACC (Izh. / LIF) | wynik |
|---|---|---|---|---|
| rgate × rzadziej | +0.014 (20/20) | +0.014 (20/20) | −0.033 / −0.005 | ✅, ale ACC spada: ostatnie zadanie −0.22 / −0.08 |
| delta × gęściej | +0.051 (20/20) | +0.063 (20/20) | +0.040 / +0.048 | ✅ |
| delta × rzadziej | −0.006 (0/20) | −0.009 (1/20) | −0.005 / −0.007 | ✅ |
| R-STDP × rzadziej | −0.083 (5/20) | −0.036 (8/20, n.i.) | −0.037 / −0.006 | ❌ za niespójnie (wymagane 16/20) |
| R-STDP × gęściej | +0.042 (10/20, n.i.) | +0.058 (15/20) | +0.003 / +0.033 | ❌ |

**Potwierdzenie (sieci 5–9):**

| ACC | stały kod | EWC | losowe | **`ctx_n`** | znane granice | `xdg` | wynik |
|---|---|---|---|---|---|---|---|
| parity D1, MNIST | 0.62 | 0.64 | 0.68 | **0.75** | 0.74 | 0.93 | ✅ |
| parity D2, MNIST | 0.62 | 0.62 | 0.73 | **0.77** | 0.79 | 0.96 | ✅ (spoza reguły) |
| parity D1, Fashion | 0.77 | 0.84 | 0.80 | **0.86** | 0.79 | 0.89 | ✅ |
| parity D2, Fashion | 0.76 | 0.84 | 0.82 | **0.87** | 0.82 | 0.94 | ✅ (spoza reguły) |
| parity D1, CIFAR-10 | 0.84 | 0.86 | 0.87 | **0.88** | 0.89 | 0.94 | ❌ nie bije losowych (+0.012, n.i.) |
| parity D2, CIFAR-10 | 0.83 | 0.85 | 0.88 | 0.87 | 0.88 | 0.94 | ❌ (−0.007) |

Wymóg „na każdym zadaniu” (sek. 6t) nie jest więc spełniony: 2 z 3 zadań. Na CIFAR-10 zysk daje samo użycie podsieci, a moment przełączenia nie ma znaczenia. Względem EWC to obserwacja opisowa. `split_ce` D2 × `inv`: ❌ obalone (MNIST +0.07, Fashion −0.10, CIFAR-10 +0.01).

### 12u. E3.19 — mapa wariantów podsieci (2026-11-06; prereg.md sek. 6u; sieci 0–4)

Wybór wg reguły: tylko `frac10` × `parity` × D1 (ACC 0.784 wobec 0.753; +0.031, 9/10). ACC wg komórek (`base` / losowe / znane granice): parity D1 0.75 / 0.69 / 0.75; parity D2 0.77 / 0.74 / 0.80; split_masked D1 0.49 / 0.51 / 0.55; split_masked D2 0.35 / 0.41 / 0.55.
- **W class-IL (split_masked) nowość nie bije przełączeń losowych, a znane granice dają dużo więcej:** detektor jest tu słabym ogniwem.
- `max20`, `ens`, `frac50` gorsze od `base` przy parzystości; `loss` nie lepszy. Limit 20 szkodzi, czyli więcej podsieci nie znaczy lepiej.
- `inf`: ACC na poziomie stałego kodu, ale z **błędu projektu** (nowa podsieć nigdy nie wygrywa wyboru). Poprawka: E3.20.

### 12v. E3.19c — potwierdzenie `frac10` na nowych sieciach 15–19 (2026-11-06; prereg.md sek. 6v), parzystość D1

| ACC / stare na końcu | stały kod | EWC | losowe (10%) | `ctx_n` 10% | `ctx_n` 25% | wynik 10% | wynik 25% |
|---|---|---|---|---|---|---|---|
| MNIST | 0.62 / 0.53 | 0.64 / 0.56 | 0.74 / 0.72 | **0.79 / 0.82** | 0.75 / 0.73 | ✅ | ✅ |
| Fashion-MNIST | 0.77 / 0.71 | 0.84 / 0.80 | 0.83 / 0.80 | **0.89 / 0.87** | 0.87 / 0.84 | ✅ | ❌ (EWC 7/10) |
| CIFAR-10 | 0.84 / 0.80 | 0.85 / 0.82 | 0.85 / 0.83 | 0.86 / 0.85 | **0.87 / 0.86** | ❌ | ✅ |

Na trzech zestawach nowych sieci (5–9, 15–19) `ctx_n` powtarza przewagę na MNIST i Fashion-MNIST. Najlepszy udział jednostek zależy od zbioru; dobór 10% lub 25% pod zbiór byłby wyborem po fakcie. **E3.20 (`inf_hold`, parzystość): wszystkie warianty gorsze od `base` (−0.06…−0.10): detektor odrzucony**, reszta `split_masked` w toku.

### 12w. E3.21 — porównanie z replay (2026-11-06; prereg.md sek. 6w), parzystość D1, sieci 15–19

**H-R1 i H-R2 nie przeszły w żadnej komórce (0/10 przebiegów na korzyść `ctx_n` względem ER w ACC).** ACC:

| | stały kod | EWC | `ctx_n` 10% / 25% | ER 200 | ER 1000 | ER 1000 + k-WTA | `ctx_n` + ER 10% / 25% |
|---|---|---|---|---|---|---|---|
| MNIST | 0.62 | 0.64 | 0.79 / 0.75 | 0.88 | **0.93** | 0.94 | 0.84 / 0.86 |
| Fashion-MNIST | 0.77 | 0.84 | 0.89 / 0.87 | 0.95 | **0.96** | 0.96 | 0.93 / 0.92 |
| CIFAR-10 | 0.84 | 0.85 | 0.86 / 0.87 | 0.90 | **0.91** | 0.91 | 0.87 / 0.88 |

Już 200 przykładów (20 na klasę) bije `ctx_n`, a dodanie podsieci do replay **szkodzi** (−0.03…−0.09). `ctx_n` ma tylko jedną przewagę: nie przechowuje żadnych przykładów. Układ zgadza się z literaturą (ER 93.8% u van de Vena).

**Sprostowanie do sek. 12v:** `inf_hold` jest gorszy od `base` tylko w parzystości. W `split_masked` przechodzi regułę wyboru (`hold_gap6000`: D1 0.54 wobec 0.49, D2 0.47 wobec 0.35; `hold` także). Potwierdzenie: E3.22 (prereg.md sek. 6x).

### 12x. E3.22 — `inf_hold` w class-IL, sieci 15–19 (2026-11-07; prereg.md sek. 6x)

**Potwierdzone tylko MNIST × D2** (ACC 0.47 wobec stałego 0.34, losowych 0.32, EWC 0.33). Pozostałe 5 komórek nie. ER 1000 bije `inf_hold` wszędzie o 0.26–0.49 ACC
(MNIST 0.91–0.92, Fashion-MNIST 0.76–0.78, CIFAR-10 0.76–0.81). Wątek podsieci w class-IL zamknięty.

## 13. Program E4 (ECAI)

### 13a. E4.0 — środowisko Split-CIFAR-100 i metody odniesienia (2026-11-08; prereg.md sek. 7.0)

`cl_bench.py`, cechy ResNet-18 (ImageNet), MLP 512 → 1000 → 100, sieci 0–4, hiperparametry strojone na sieci 99 (`results/e40/hparams.json`).
**Test poprawności: 5/5 warunków spełnionych dla T10 i T20.** Średnia ± SD z 5 sieci, ACC po ostatnim zadaniu:

| metoda | T10 ACC | T10 old_final | T10 learn | T20 ACC | T20 old_final |
|---|---|---|---|---|---|
| joint (górna granica) | 0.688 ± 0.003 | — | — | 0.688 ± 0.003 | — |
| BiC | **0.558 ± 0.006** | 0.525 | 0.857 | **0.538 ± 0.004** | 0.519 |
| DER++ | 0.551 ± 0.002 | 0.513 | 0.899 | 0.524 ± 0.010 | 0.503 |
| ER (bufor 2000) | 0.535 ± 0.002 | 0.496 | 0.887 | 0.514 ± 0.002 | 0.493 |
| **CE maskowana (bez bufora)** | 0.519 ± 0.006 | 0.516 | 0.676 | 0.454 ± 0.002 | 0.448 |
| ER + WA | 0.299 ± 0.004 | 0.230 | 0.910 | 0.288 ± 0.005 | 0.254 |
| SI | 0.206 ± 0.002 | 0.131 | 0.895 | 0.208 ± 0.002 | 0.171 |
| EWC | 0.190 ± 0.002 | 0.111 | 0.902 | 0.178 ± 0.003 | 0.139 |
| WA | 0.148 ± 0.003 | 0.063 | 0.918 | 0.101 ± 0.002 | 0.057 |
| LwF | 0.144 ± 0.001 | 0.060 | 0.902 | 0.097 ± 0.001 | 0.053 |
| fine-tuning | 0.119 ± 0.002 | 0.030 | 0.918 | 0.072 ± 0.001 | 0.026 |

Wnioski:
- Kolejność metod zgadza się z literaturą class-IL (BiC ≥ DER++ ≥ ER ≫ SI, EWC, LwF ≈ fine-tuning; van de Ven i in. 2022).
- **CE maskowana bez bufora jest blisko ER przy T10** (0.519 wobec 0.535; lepsze `old_final`, gorsze `learn`). To ważne dla E4.1, bo jeden z badanych czytników nie potrzebuje bufora. Przy T20 przewaga ER rośnie do 0.06.
- **ER + WA wypada znacznie gorzej niż ER** (0.30 wobec 0.53). Ostatnie zadanie zostaje na 0.92, a starsze spadają do ok. 0.2. Wyrównanie biasów nic nie zmienia (test na sieci 0: 0.302 wobec 0.296).
  - Hipoteza (niesprawdzona): przy replay wagi starych klas mają mniejszą normę niż nowych albo sama norma nie oddaje przechylenia, bo zmienia się też warstwa ukryta.
  - WA bez replay daje tylko +0.03 nad fine-tuningiem. W oryginale (Zhao i in. 2020) WA idzie w parze z destylacją, której tu nie ma.
  - Raportujemy ER + WA jako wariant uproszczony. BiC jest tu metodą korekty wyjść.

### 13b. E4.1: zasada kierunku na Split-CIFAR-100 (2026-11-09; prereg.md sek. 7.1)

20 przebiegów na komórkę (sieci 0–9 × kolejności klas 0, 1), T10 i T20. Wszystkie 4 czytniki przeszły warunek użyteczności. Pełne liczby: `results/e41/summary_e41.json`.

**Werdykt wg prereg: zasada kierunku NIE stoi (T10 i T20).**
- Przechodzi tylko `masked` × g = +1: Δ`old_final` +0.010 (T10, 18/20), +0.019 (T20, 19/20).
- Przy T20 przechodzi też `seen` × g = +1, ale efekt jest pomijalny (−0.002).
- Nie przechodzi żaden czytnik z osłabianiem przy g = −1, a rgate nie reaguje na sterowanie wcale (|Δ| ≤ 0.004).

Δ`old_final` sterowania względem obu kontroli, T10 (w nawiasie liczba przebiegów z Δ > 0 na 20):

| czytnik | osłabianie | g = −1 | g = −0.5 | g = +0.5 | g = +1 |
|---|---|---|---|---|---|
| delta, wzgl. `evalrest` | tak | −0.019 (0) | −0.014 (0) | +0.022 (20) | +0.047 (20) |
| delta, wzgl. `matched` | tak | **+0.023 (20)** | +0.008 (18) | −0.001 (8) | +0.003 (13) |
| masked, wzgl. `evalrest` | nie | −0.018 (0) | −0.012 (1) | +0.010 (20) | +0.010 (18) |
| masked, wzgl. `matched` | nie | −0.012 (1) | −0.006 (4) | −0.003 (4) | −0.018 (0) |
| rgate (obie kontrole) | nie | ≈ 0 | ≈ 0 | ≈ 0 | ≈ 0 |
| seen (obie kontrole) | tak | ≤ 0.01 | ≤ 0.01 | ≤ 0.01 | ≤ 0.01 |

Przy `seen` stare klasy są zapomniane prawie całkowicie (`old_final` 0.05), więc nie ma czego chronić.

**Najważniejsza obserwacja: dwie kontrole dają przeciwne wnioski.**
- **Względem `evalrest`** (ta sama średnia f, ocena przy f_spocz) znak Δ idzie za znakiem g dla obu reguł, delta i masked. Efekt nie zależy więc od reguły.
  - Prawdopodobne wyjaśnienie: sieć sterowana uczy się dużą część czasu przy f_spocz, a `evalrest` ocenia sieć uczoną przy stałym f̄ na innym poziomie.
  - To byłby efekt dopasowania poziomu uczenia do poziomu testu, a nie efekt nowości.
- **Względem `matched`** (ocena przy f̄) pojawia się zależność od reguły:
  - delta (z osłabianiem) zyskuje przy g = −1: +0.023, 20/20; T20: **+0.046, 20/20**. Zgadza się to z przewidywaniem „gęściej przy nowości”.
  - masked (bez osłabiania) traci przy każdej dawce.
  - Ale porównanie z `matched` to dokładnie ta kontrola, która w E3.6x okazała się zakłócona poziomem oceny.

**Wniosek:** żadna z dwóch kontrol nie oddziela efektu *momentu* zmiany rzadkości (zsynchronizowanego z nowością) od efektu *rozkładu* poziomów f w uczeniu i poziomu testu. Rozstrzyga to kontrola z przetasowanym w czasie przebiegiem f: ten sam rozkład, ta sama ocena, brak związku z nowością. Patrz propozycja E4.1b.

**Koszt i porównanie z E4.0 (T10, ACC):**

| model | ACC | uwagi |
|---|---|---|
| deep k-WTA, `masked` | 0.478 | ReLU bez k-WTA: 0.546 |
| rgate | 0.42 | bez bufora |
| delta | 0.26 | |
| ER (E4.0) | 0.535 | |
| BiC (E4.0) | 0.558 | |

Zyski ze sterowania (≤ 0.05) nie zbliżają żadnego czytnika do metod z buforem.

### 13c. E4.1b: czy liczy się moment sterowania? (2026-11-09; prereg.md sek. 7.2)

`old_final`, sterowanie względem kontroli przesuniętej o pół zadania (`shift`), 20 przebiegów na komórkę. W nawiasie liczba przebiegów z Δ > 0 na 20.
Pełne liczby: `results/e41b/summary_e41b.json`.

| czytnik | osłabianie | g = −1 (gęściej przy nowości), T10 | g = +1 (rzadziej przy nowości), T10 | g = −1, T20 | g = +1, T20 |
|---|---|---|---|---|---|
| rgate | nie | +0.003 (13), n.s. | **+0.014 (17)** | +0.004 (11), n.s. | **+0.009 (16)** |
| masked | nie | −0.006 (3) | +0.001 (11), n.s. | −0.007 (3) | **+0.013 (20)** |
| delta | tak | **−0.066 (0)** | **+0.065 (20)** | **−0.031 (0)** | **+0.035 (20)** |
| seen | tak | +0.003 (20) | +0.003 (19) | +0.005 (20) | +0.001 (13), n.s. |

Kontrola permutowana (`shuf`) daje te same znaki, tylko słabsze dla delty (±0.035 przy T10).

**Werdykt wg prereg: „zasada stoi” formalnie TAK (T10 i T20), pełna replikacja NIE.**
- Formalnie przechodzą `rgate` × g = +1 i `seen` × g = −1, przy T20 także `masked` × g = +1.
- Nie przechodzą przewidywania dla delty, z wyraźnym efektem w przeciwną stronę.

**Interpretacja: werdykt formalny nie oddaje danych. W treści zasada kierunku się nie potwierdza.**
1. **Moment sterowania ma znaczenie.** Test przechodzi w 7/8 komórek przy T10 i w 6/8 przy T20, a w E4.1 tego nie dało się rozstrzygnąć.
2. **„Rzadziej przy nowości” pomaga wszystkim czytnikom albo jest neutralne**, niezależnie od reguły:
   - T10: rgate +0.014, masked +0.001, delta +0.065, seen +0.003;
   - przy T20 znak jest ten sam.
3. **Delta, czytnik z osłabianiem z największymi efektami, idzie przeciw zasadzie.**
   - Rzadziej przy nowości: +0.065 `old_final` i +0.058 ACC, 20/20. To największy efekt sterowania w całym programie E3/E4.
   - Gęściej przy nowości: −0.066, 0/20.
4. **„Zaliczenie” `seen` × g = −1 nie jest efektem kierunku.**
   - Przy T10 `seen` zyskuje na obu dawkach (+0.003 przy g = −1 i przy g = +1); przy T20 tylko g = −1 przechodzi (+0.005, przy g = +1 n.s.).
   - Efekt jest rzędu 0.003 przy `old_final` 0.05, czyli przy prawie całkowitym zapomnieniu.
5. **Rozbicie E4.1:** obie stare kontrole odbiegają od kontroli przesuniętej w zależności od reguły i dawki, delta: `matched − shift` = −0.089 / +0.062.
   - E4.1 mierzyło więc głównie wpływ rozkładu f na uczenie, a nie moment sterowania.
   - To czwarta pułapka: sam wybór kontroli odwracał wniosek (dla delty względem `matched`: „gęściej pomaga”; względem `shift`: „rzadziej pomaga”).

**Konsekwencja dla E3:** zasadę kierunku dla delty z Split-MNIST (E3.5 / E3.18) ustaliliśmy względem `matched` i `evalrest`, nigdy względem kontroli momentu. Nie wiemy, czy była prawdziwa. Rozstrzyga to kontrola `shift` w ustawieniu E3.18 (propozycja E4.1c).

### 13d. E4.1c: kontrola momentu na Split-MNIST, ustawienie E3.18 (2026-11-09; prereg.md sek. 7.3)

Kody impulsowe izh i lif, N = 2000, sieci 0–9 × kolejności 0, 1 (20 przebiegów na komórkę). `mod` odtwarza E3.18 dokładnie (max |ΔACC| = 0).
Pełne liczby: `results/e41c/summary_e41c.json`.

Δ`old_final` sterowania (`mod`) względem kontroli, izh / lif. W nawiasie liczba przebiegów z Δ > 0 na 20.

| reguła × dawka | wzgl. `shift` (moment) | wzgl. `matched_evalrest` (kontrola z E3.18) |
|---|---|---|
| rgate × rzadziej (g = +1) | **−0.004 (0) / −0.005 (1)** | +0.014 (20) / +0.014 (20) |
| delta × gęściej (g = −1) | **−0.018 (0) / −0.047 (0)** | +0.051 (20) / +0.064 (20) |
| delta × rzadziej (g = +1) | +0.002 (16) / +0.004 (16) | −0.006 / −0.009 |
| R-STDP × rzadziej (g = +1) | −0.153 (2) / −0.133 (0) | −0.083 / −0.036 |
| R-STDP × gęściej (g = −1) | +0.034 (12) / +0.037 (14), n.s. | +0.042 / +0.058 |

**Werdykt wg prereg: zasada kierunku przy kontroli momentu NIE stoi na Split-MNIST.**
- Z przewidywań przechodzi tylko R-STDP × g = +1 (szkodzi).
- Oba filary E3.18 odwracają znak względem `shift`:
  - rgate × rzadziej: zysk względem kontroli z E3.18, strata względem `shift`;
  - delta × gęściej: zysk +0.05 do +0.06 względem kontroli z E3.18, strata −0.02 do −0.05 względem `shift`.
- Pytanie dodatkowe: delta × rzadziej daje `mod` > `shift` dla obu neuronów (16/20, p < 0.01), jak na CIFAR-100, ale efekt jest bardzo mały (+0.002…+0.004).

**Interpretacja.** Efekty z E3.5 i E3.18 są prawdziwe względem stałego f, ale **nie wynikają z synchronizacji z nowością**:
- Ten sam przebieg f przesunięty o pół zadania daje tyle samo albo więcej.
- Działa więc *zmienność* poziomu f w trakcie uczenia, w tym okresy gęstsze dla delty, a nie moment zmiany f.
- Kontrola permutowana (`shuf`, f zmienia się co krok) zachowuje się jeszcze inaczej, np. rgate: `mod` > `shuf` +0.014, 20/20. Szybka losowa zmiana f to inny zabieg niż wolna zmiana.

**Wniosek łączny z E4.1b:**
- Sterowanie zsynchronizowane z nowością nie daje spójnego zysku ponad ten sam przebieg f bez synchronizacji:
  - **Split-MNIST:** przeważnie strata albo zero;
  - **Split-CIFAR-100:** zysk dla delty i rgate × rzadziej.
- **Zasada kierunku z E3 („kierunek zależy od reguły”) zostaje wycofana jako efekt nowości.** Opisywała, jak rozkład poziomów f w uczeniu działa na różne reguły, a nie wpływ sygnału nowości.
- To czwarta i najpoważniejsza pułapka: kontrole tej samej średniej i tego samego poziomu oceny nie kontrolują *zmienności* f w czasie.

## 14. Pilotaże eksploracyjne pod nową tezę (2026-11-12; bez prereg — przesłanki do planu, nie wyniki)

Skrypty: `pilots/pilot_e50{a,b,c,d}_*.py`. Plan, który z nich wynika: [article/PLAN_PUBLIKACJI.md](../../article/PLAN_PUBLIKACJI.md) sek. 3.

**14a. Która miara kodu idzie za dokładnością** (MNIST, kody DG z E3.1, sieci 0–4, 2000 obrazów testowych):
- Dekorelacja wzorców jest idealnie przeciwna dyskryminowalności (podobieństwo wewnątrz klasy minus między klasami): Spearman −1.00.
- Dyskryminowalność idzie za dokładnością czytnika delta i regresji logistycznej (0.85–0.94), ale rośnie aż do f = 50%; dokładność jest najwyższa przy 17–30% (strata przy wyborze tą miarą: 0.5–2.3 pp).
- Efektywna wymiarowość kodu (participation ratio) ma maksimum przy 17–30% dla neuronów Izhikevicha (strata 0.1–0.2 pp), dla LIF przy 40–50% (strata 0.4–1.4 pp).
- Dla R-STDP żadna miara nie działa (Spearman 0.07–0.33).

**14b. Metody analityczne i prototypowe na cechach CIFAR-100** (ResNet-18, dokładność końcowa class-IL; wynik nie zależy od kolejności zadań):

| metoda | ACC |
|---|---|
| losowa ekspansja 10 000 + ReLU + ridge (typu RanPAC) | 0.702 (5000: 0.691; 2000: 0.657) |
| rzadka ekspansja 10 000 + top-k + ridge (typu Fly-CL) | 0.604 / 0.653 / 0.658 / 0.647 dla k = 100 / 500 / 1000 / 3000 |
| SLDA | 0.637–0.639 |
| ridge na cechach | 0.622 |
| NCM | 0.556 (euklides), 0.558 (kosinus) |
| rzadki kod binarny + prototypy (typu FlyModel), kosinus | 0.551 / 0.564 / 0.563 / 0.559 dla k = 100 / 500 / 1000 / 3000 |

Dla porównania E4.0: BiC 0.558, ER 0.535, CE maskowana 0.519, joint (MLP) 0.688. λ w ridge wybrane na 5000 obrazach walidacyjnych.

**14c. Dekorelacja uczona lokalnie** (Split-CIFAR-100, 10 zadań, kolejność E4.0, jedno przejście, batch 32, ziarno 0):
warstwa y = (I + L)⁻¹x, reguła ΔL = η(yyᵀ − I), prototypy = średnie klas, test kosinusowy.

| dekorelator | ACC końcowa |
|---|---|
| brak (NCM) | 0.558 |
| dokładne wybielanie kowariancją wewnątrzklasową z całych danych | 0.649 |
| dokładne wybielanie tylko z zadania 1 | 0.626 |
| lokalny, uczony cały czas, η = 0.001 / 0.003 / 0.01 | 0.639 / 0.620 / 0.585 |
| lokalny, zamrożony po zadaniu 1, η = 0.001 / 0.003 / 0.01 | 0.600 / 0.611 / 0.591 |

Prototypy akumulowane w przestrzeni wyjściowej w trakcie uczenia (narażone na dryf): 0.633 / 0.623 / 0.603.
Średnia |korelacja| między kanałami: 0.083 na wejściu, 0.013 po dekorelacji (η = 0.001).
**Zastrzeżenia:** jedno ziarno; η porównane na zbiorze testowym; wersja częstotliwościowa z odwróceniem macierzy dla stanu ustalonego.

## 15. Program „dekorelacja, nie rozrzedzenie”

### 15a. E5.0 — metody analityczne i prototypowe na cechach CIFAR-100 (2026-11-12; prereg.md sek. 8.0)

Dokładność końcowa class-IL, bez bufora; λ i kurczenie wybrane na walidacji; ± SD po 5 ziarnach projekcji. `results/e50/cifar100f.json`.

| metoda | ACC |
|---|---|
| losowa ekspansja 10 000 + ReLU + ridge (typu RanPAC) | 0.706 ± 0.002 |
| rzadka ekspansja 10 000 + top-1000 + ridge (typu Fly-CL) | 0.660 ± 0.002 |
| SLDA | 0.639 |
| ridge na cechach | 0.622 |
| rzadki kod binarny (top-500 z 10 000) + prototypy (typu FlyModel) | 0.565 ± 0.002 |
| NCM | 0.558 |

Dla porównania E4.0 (MLP, 5 sieci): joint 0.688, BiC 0.558, ER 0.535, CE maskowana 0.519.

### 15b. E5.1 — lokalna dekorelacja i reguły trójczynnikowe, T10 (2026-11-12; prereg.md sek. 8.1)

20 przebiegów (ziarna 0–9 × kolejności klas 0, 1), η dekorelacji = 0.001 (walidacja, ziarno 99). `results/e51/summary_e51.json`.

**Część A — bramka G1: PRZESZŁA.**

| warunek | ACC | `old_final` |
|---|---|---|
| `exact_all` (dokładne wybielanie, górna granica) | 0.649 | 0.649 |
| **`local` (hamowanie boczne, reguła anty-hebbowska, uczone cały czas)** | **0.631** | 0.639 |
| `exact_task1` | 0.624 | — |
| `local_task1` (zamrożone po zadaniu 1) | 0.601 | — |
| `global` (hamowanie nieustrukturyzowane) | 0.571 | — |
| `diag` (tylko normalizacja wariancji) | 0.559 | — |
| `none` (NCM) | 0.558 | 0.555 |

- **H-D1 przeszła:** `local` − `none` = +0.073 (20/20, p < 0.001).
- **H-D2 przeszła:** `local` jest 0.019 poniżej dokładnego wybielania (próg 0.02).
- **H-D3 przeszła:** `local` − `global` = +0.060, `local` − `diag` = +0.072 (oba 20/20). Liczy się struktura hamowania, nie jego obecność.
- **H-D4 przeszła:** uczenie dekorelatora przez cały strumień daje +0.030 nad zamrożeniem po zadaniu 1 (20/20).
- Dryf jest mały: prototypy przepuszczone przez końcowy dekorelator dają tylko +0.006. Średnia |korelacja| kanałów: 0.083 → 0.013.

**Część B — nowość bramkująca plastyczność hamowania: NIE przeszła (H-G1, H-G2).**

| warunek | ACC |
|---|---|
| `gate_anti` (plastyczność, gdy wejście znajome) | 0.636 |
| `local` (stałe η) | 0.631 |
| `gate_const` (stałe η o średniej z `gate`) | 0.630 |
| `gate_shift` (przebieg `gate` przesunięty o pół zadania) | 0.621 |
| `gate` (plastyczność przy nowości) | 0.618 |

`gate` jest gorsze od każdej kontroli (0/20 przebiegów na korzyść). Nowość jako trzeci czynnik znowu nie pomaga, tym razem na synapsach hamujących.

**Część C — czytniki trójczynnikowe na kodzie zdekorelowanym:**

| czytnik | cechy surowe | kod zdekorelowany | różnica | H-R1 (próg +0.03, ≥ 16/20) |
|---|---|---|---|---|
| rgate | 0.360 | 0.368 | +0.008 (14/20) | nie |
| R-STDP | 0.242 | 0.271 | +0.029 (19/20) | nie (tuż pod progiem wielkości) |
| delta (opisowo) | 0.471 | 0.584 | **+0.112 (20/20)** | — |

Dekorelacja wyraźnie pomaga regule delta, mało regułom z samą nagrodą. Czytniki z nagrodą zostają daleko za prototypami (0.63).
η czytników strojone z rozszerzaniem siatki (poprawka w prereg).

**T20 (20 zadań po 5 klas, opisowo; te same hiperparametry):** obraz ten sam. `local` 0.629 wobec `none` 0.558 i `exact_all` 0.649; `global` 0.570, `diag` 0.558;
`local_task1` 0.591. Bramkowanie: `gate` 0.618 < `gate_const` 0.629. Czytniki: rgate 0.360 → 0.360, R-STDP 0.253 → 0.271, delta 0.471 → 0.583.

### 15c. Pilot eksploracyjny: „ucz bez hamowania, odtwarzaj z hamowaniem” (2026-11-12; bez prereg; `pilots/pilot_e52_encode_recall.py`)

Dwie reguły hebbowskie liczone na pobudzeniu przed hamowaniem x: ΔL = xxᵀ/λ (synapsy hamujące między jednostkami), ΔS = xtᵀ (czytnik).
Odtwarzanie: y = stan ustalony sieci z hamowaniem zwrotnym (y = x − Ly), wynik = Sᵀy.
- **To jest dokładnie regresja grzbietowa na wszystkich dotychczasowych danych:** na cechach 0.6220 w obu przypadkach, największa różnica wyników 3·10⁻¹⁴.
  Wynik nie zależy od kolejności zadań; nie ma bufora ani jawnego odwracania macierzy przez uczącego się.
- **Przełącznik trybu jest konieczny:** gdy czytnik uczy się na odpowiedzi z włączonym hamowaniem, ACC spada do 0.08. Bez hamowania w ogóle: 0.45.
- Dynamika sieci dochodzi do wyniku: 100 kroków Eulera 0.606, 1000 kroków 0.622.
- Proste przybliżenie niskiego rzędu (k głównych składowych jako interneurony) **nie działa** na cechach przy małym λ: tylko pełny rząd daje 0.622.

### 15d. E5.2 — „ucz bez hamowania, odtwarzaj z hamowaniem”: potwierdzenie i ablacja przełącznika (2026-11-13; prereg.md sek. 8.2)

20 przebiegów na zbiór (ziarna 0–9 × kolejności klas 0, 1); λ strojone osobno dla każdego wariantu na ziarnie 99. `results/e52/summary_e52.json`.
Warianty: pierwsza litera = sygnał dla reguły hamowania, druga = sygnał dla czytnika (x przed hamowaniem, y po). `xx` to wariant proponowany.

| zbiór, N | `xx` | `ridge` | `xy` | `yx` | `yy` | `none` | przewaga `xx` nad najlepszym wariantem |
|---|---|---|---|---|---|---|---|
| CIFAR-100, 0 | 0.622 | 0.622 | 0.540 | 0.528 | 0.540 | 0.452 | **+0.082** |
| CIFAR-100, 2000 | 0.658 | 0.658 | 0.608 | 0.522 | 0.545 | 0.338 | **+0.050** |
| CIFAR-100, 5000 | 0.688 | 0.688 | — | — | — | 0.345 | — |
| CIFAR-100, 10 000 | **0.704** | 0.704 | — | — | — | 0.346 | — |
| CIFAR-10, 0 | 0.859 | 0.859 | 0.822 | 0.804 | 0.815 | 0.767 | +0.036 |
| CIFAR-10, 2000 | 0.869 | 0.869 | 0.827 | 0.799 | 0.802 | 0.729 | +0.043 |
| MNIST, 0 | 0.863 | 0.865 | 0.803 | 0.787 | 0.836 | 0.730 | +0.028 |
| MNIST, 2000 | 0.944 | 0.944 | 0.869 | 0.750 | 0.872 | 0.474 | **+0.072** |
| Fashion-MNIST, 0 | 0.808 | 0.808 | 0.746 | 0.684 | 0.747 | 0.584 | **+0.061** |
| Fashion-MNIST, 2000 | 0.860 | 0.860 | 0.786 | 0.717 | 0.765 | 0.354 | **+0.074** |

- **H-E1 (równoważność) — przeszła na CIFAR-100, CIFAR-10 i Fashion-MNIST:** różnica `xx` − `ridge` i różnica między kolejnościami klas ≤ 3·10⁻¹⁶ w każdym przebiegu i dla każdego N.
  **Nie przeszła na MNIST przy N = 0** (różnica do 0.0022; próg 0.001). Prawdopodobna przyczyna, niesprawdzona: źle uwarunkowane cechy (piksele prawie stałe po standaryzacji).
- **H-E2 (poziom) — przeszła:** CIFAR-100 przy N = 10 000: 0.704 (próg 0.67). To więcej niż SLDA (0.639), joint MLP (0.688) i każda metoda z buforem z E4.0 (BiC 0.558).
- **H-E3 (przełącznik trybu) — przeszła na CIFAR-100 i Fashion-MNIST, nie przeszła na CIFAR-10 i częściowo na MNIST.**
  `xx` jest lepsze od każdego wariantu bez przełącznika w 20/20 przebiegów w każdej komórce, ale przewaga wynosi 0.03–0.08 i w 3 z 6 komórek dodatkowych jest poniżej progu 0.05.
  Warianty bez przełącznika ratują się, wybierając w strojeniu bardzo słabe hamowanie (λ = 10⁴–10⁵ dla `xy`), czyli praktycznie je wyłączając.

**Werdykt wg prereg: teza w zapisanej postaci NIE przechodzi** (wymagane H-E3 na 2 z 3 zbiorów dodatkowych; przeszło na 1).
Na zbiorze głównym przechodzą wszystkie trzy hipotezy. Uczciwy opis: przełącznik trybu daje spójny zysk 3–8 pp nad najlepszym wariantem bez niego (w każdej komórce 20/20),
a nie różnicę „działa / nie działa” z pilota (tam warianty używały λ dobranego pod `xx`).

### 15e. E5.4 — odtwarzanie w sieci impulsowej (2026-11-13; prereg.md sek. 8.3)

CIFAR-100, pełny zbiór testowy, 10 ziaren. Strojenie na walidacji (N = 2000, T = 300): λ = 10, kwant q = 0.1, prawdopodobieństwo impulsu p = 0.05.
`results/e54/summary_e54.json`. Pilot wykonalności: `pilots/pilot_e54_spiking_feasibility.py`.

| N | odejmowanie średniej | dokładne | impulsowa, T = 100 / 300 / 1000 | częstotliwościowa (Euler), T = 100 / 300 / 1000 | impulsy na obraz przy T = 1000 |
|---|---|---|---|---|---|
| 0 | tak (bez znaczenia: cechy już standaryzowane) | 0.622 | 0.590 / 0.614 / **0.622** | 0.611 / 0.620 / 0.623 | 8 400 (ok. 16 na jednostkę) |
| 2000 | tak | 0.658 | 0.627 / 0.647 / **0.652** | 0.640 / 0.654 / 0.658 | 77 700 (ok. 39 na jednostkę) |
| 2000 | nie | 0.658 | 0.155 / 0.233 / 0.314 | 0.583 / 0.616 / 0.640 | 99 400 |
| 10 000 (opisowo, 2 ziarna) | tak | 0.706 | 0.341 / 0.401 / 0.438 | 0.656 / 0.680 / 0.699 | 481 000 |

- **H-S1 (zbieżność) przeszła:** przy T = 1000 sieć impulsowa jest 0.001 (N = 0) i 0.006 (N = 2000) poniżej wyniku dokładnego (próg 0.01).
- **H-S2 (krótki czas) przeszła:** przy T = 300 strata 0.009 i 0.012 (próg 0.03), a ACC 0.614 i 0.647 (próg 0.608).
- **H-S3 (próg homeostatyczny) przeszła:** N = 2000: z odejmowaniem średniej 0.652, bez 0.314; różnica +0.339 w 10/10 ziaren.
- **Ograniczenie:** przy N = 10 000 z parametrami strojonymi dla N = 2000 sieć impulsowa nie dochodzi do wyniku (0.44 wobec 0.706), choć dynamika częstotliwościowa dochodzi (0.699).
  Prawdopodobna przyczyna, niesprawdzona: przy pięciokrotnie większej liczbie neuronów to samo p daje zbyt wiele jednoczesnych impulsów.

### 15f. E5.4b — skala sieci impulsowej (2026-11-13; prereg.md sek. 8.4)

CIFAR-100, pełny zbiór testowy, ziarna 0–4. Prawdopodobieństwo impulsu p = c/ρ; strojenie tylko przy N = 2000: λ = 10, q = 0.1, c = 2. `results/e54b/summary_e54b.json`.

| N | ρ | p | dokładne | impulsowa, T = 300 / 1000 / 3000 | impulsy na jednostkę i obraz, T = 300 / 1000 / 3000 |
|---|---|---|---|---|---|
| 2000 | 94 | 0.021 | 0.658 | 0.636 / 0.655 / **0.658** | 4.8 / 12.6 / 27.0 |
| 5000 | 231 | 0.0087 | 0.687 | 0.649 / 0.676 / **0.685** | 2.0 / 5.9 / 14.2 |
| 10 000 | 467 | 0.0043 | 0.704 | 0.655 / 0.686 / **0.701** | 1.0 / 3.0 / 7.8 |

- **H-S4 przeszła:** przy T = 3000 strata do wyniku dokładnego wynosi 0.0004, 0.002 i 0.003 (próg 0.01), z parametrami strojonymi tylko przy N = 2000.
- **H-S5 przeszła:** N = 10 000: 0.701 (próg 0.69).
- ρ rośnie liniowo z N (ok. 0.047·N), więc p maleje jak 1/N; liczba impulsów na jednostkę maleje z N.

### 15g. E5.2b — inne zbiory i sieci cech (2026-11-13; prereg.md sek. 8.5)

Wariant `xx`, 10 zadań, ziarna projekcji 0–4 (N = 10 000). `results/e52b/summary_e52b.json`.

| zbiór × sieć cech | klasy / przykłady uczące | NCM | `xx`, N = 0 | `xx`, N = 10 000 | zysk nad NCM | max \|`xx` − `ridge`\| |
|---|---|---|---|---|---|---|
| CIFAR-100 × ResNet-50 | 100 / 50 000 | 0.591 | 0.711 | **0.738** | +0.148 | 1·10⁻¹⁶ |
| CIFAR-100 × ViT-B/16 | 100 / 50 000 | 0.706 | 0.768 | **0.816** | +0.110 | 1·10⁻¹⁶ |
| CUB-200 × ResNet-50 | 200 / 5 994 | 0.606 | 0.676 | 0.658 | +0.053 | 1.0·10⁻³ |
| CUB-200 × ViT-B/16 | 200 / 5 994 | 0.574 | 0.699 | **0.739** | +0.165 | 8·10⁻⁴ |
| ImageNet-R × ResNet-50 | 200 / 23 994 | 0.426 | 0.540 | **0.553** | +0.128 | 2.0·10⁻³ |
| ImageNet-R × ViT-B/16 | 200 / 23 994 | 0.505 | 0.580 | **0.607** | +0.102 | 1.7·10⁻³ |

- **H-L2 przeszła:** zysk nad prototypami ≥ 0.05 na każdej z 6 par (najmniejszy +0.053).
- **H-L1 nie przeszła w zapisanej postaci:** na CIFAR-100 zgodność co do 10⁻¹⁶, ale na ImageNet-R różnica dokładności sięga 0.002, a na CUB-200 × ResNet-50 jest na granicy (próg 0.001).
  Prawdopodobna przyczyna, niesprawdzona: N większe od liczby przykładów przy małym λ, czyli źle uwarunkowany układ i różne rozstrzygnięcia remisów.
- **H-L3 nie przeszła:** CIFAR-100 × ResNet-50, N = 10 000: Ā = 0.725 (przedział z literatury 0.827 ± 0.04).
  **Przyczyna sprawdzona po fakcie** (`pilots/check_e52b_abar.py`, eksploracyjnie): λ = 0.01 wybrane na całym zbiorze jest za małe we wczesnych zadaniach.
  Po zadaniu 2 liczba przykładów (10 000) równa się N i dokładność spada do 0.17 (podwójny spadek); końcowa ACC tego nie widzi.
  Przy λ = 100–1000 końcowa ACC jest ta sama (0.735–0.737), a Ā = 0.806–0.812, czyli w przedziale z literatury.
- **Wniosek praktyczny:** λ trzeba wybierać tak, żeby działało na każdym etapie strumienia (≥ 100 przy N = 10 000), a nie po dokładności końcowej. Dotyczy to też E5.2 i E5.4, gdzie strojenie wybrało λ = 0.01–10; ich dokładności końcowe się nie zmieniają.

### 15h. E5.2c — λ wybierane po średniej dokładności po zadaniach (2026-11-13; prereg.md sek. 8.6) i E5.2d — dane zdarzeniowe (sek. 8.7)

Wariant `xx`, 10 zadań, ziarna 0–4. ACC = dokładność końcowa, Ā = średnia po zadaniach. `results/e52c/summary_e52c.json`.

| cechy | N | λ | ACC | ACC w E5.2 / E5.2b | Ā | NCM: ACC / Ā |
|---|---|---|---|---|---|---|
| CIFAR-100 × ResNet-18 | 0 | 100 | 0.622 | 0.622 | 0.735 | 0.558 / 0.658 |
| CIFAR-100 × ResNet-18 | 2000 | 100 | 0.658 | 0.658 | 0.756 | |
| CIFAR-100 × ResNet-18 | 5000 | 1000 | 0.684 | 0.688 | 0.779 | |
| CIFAR-100 × ResNet-18 | 10 000 | 1000 | **0.704** | 0.704 | **0.792** | |
| CIFAR-100 × ResNet-50 | 10 000 | 1000 | **0.736** | 0.738 | **0.813** | 0.591 / 0.690 |
| CIFAR-100 × ViT-B/16 | 10 000 | 1000 | **0.816** | 0.816 | **0.876** | 0.706 / 0.785 |
| CUB-200 × ResNet-50 | 10 000 | 1000 | **0.673** | 0.658 | **0.752** | 0.606 / 0.692 |
| CUB-200 × ViT-B/16 | 10 000 | 1000 | **0.739** | 0.739 | **0.799** | 0.574 / 0.671 |
| ImageNet-R × ResNet-50 | 10 000 | 1000 | **0.555** | 0.553 | **0.643** | 0.426 / 0.512 |
| ImageNet-R × ViT-B/16 | 10 000 | 1000 | **0.608** | 0.607 | **0.684** | 0.505 / 0.578 |
| **SHD (dane zdarzeniowe)** | 0 | 1000 | 0.694 | — | 0.836 | 0.579 / 0.728 |
| **SHD (dane zdarzeniowe)** | 10 000 | 1000 | **0.837** | — | **0.900** | |

- **H-C2 przeszła:** CIFAR-100 × ResNet-50, N = 10 000: Ā = 0.813 (przedział z literatury 0.827 ± 0.04).
- **H-C3 przeszła:** nigdzie nie ma załamania; najniższa dokładność po którymkolwiek zadaniu to dokładność końcowa (największe odstępstwo 0.0005).
- **H-C1 przeszła na 15 z 16 komórek.** Wyjątek: CUB-200 × ResNet-50 przy N = 10 000, gdzie ACC wzrosła o 0.015 (0.658 → 0.673; próg ±0.01). Poprzednie λ = 100 było tam za małe także dla dokładności końcowej.
- **Dane zdarzeniowe (H-V1, H-V2 przeszły):** na SHD obwód z ekspansją daje 0.837 wobec 0.579 dla prototypów (+0.26), bez załamania po zadaniach.

### 15i. E5.3 — hamowanie przez interneurony i lokalna reguła strzelania (2026-11-13; prereg.md sek. 8.8)

CIFAR-100 (ResNet-18), pełny zbiór testowy, ziarna 0–4, λ z E5.2c. `results/e53/summary_e53.json`.

**Część A — interneurony** (k głównych składowych + jednakowe wzmocnienie własne; odtwarzanie dokładne):

| N | pełne hamowanie | k = N/20 | k = N/10 | k = N/5 | grupy lokalne G = 2 / 5 / 10 |
|---|---|---|---|---|---|
| 2000 | 0.658 | 0.575 | 0.623 | 0.654 | 0.641 / 0.611 / 0.583 |
| 10 000 | 0.704 | 0.668 | **0.700** | 0.705 | 0.692 / 0.668 / 0.646 |

- **H-I1 nie przeszła w zapisanej postaci** (wymagana strata ≤ 0.02 przy k = N/10 dla obu N): przy N = 10 000 strata wynosi 0.004, ale przy N = 2000 aż 0.035.
  Potrzebny odsetek interneuronów maleje z rozmiarem warstwy: przy N = 2000 wystarcza 20% (strata 0.004), przy N = 10 000 wystarcza 10% (1000 interneuronów, 5 razy mniej synaps).

**Część B — lokalna reguła strzelania** (p_i = c/r_i, c = 4 strojone przy N = 2000):

| N | dokładne | impulsowa, T = 300 / 1000 / 3000 | impulsy na jednostkę i obraz (T = 3000) |
|---|---|---|---|
| 2000 | 0.658 | 0.642 / 0.656 / 0.656 | 46 |
| 5000 | 0.684 | 0.650 / 0.676 / 0.682 | 21 |
| 10 000 | 0.704 | 0.655 / 0.685 / 0.700 | 12 |

- **H-I2 przeszła:** strata do wyniku dokładnego 0.001, 0.002 i 0.005 (próg 0.01). Sieć impulsowa nie potrzebuje żadnej wielkości globalnej.

### 15j. E5.2e — ablacja przełącznika trybu przy λ wybieranym po Ā (2026-11-14; prereg.md sek. 8.9)

20 przebiegów na zbiór. `results/e52e/summary_e52e.json`. Przewaga = ACC(`xx`) − ACC najlepszego wariantu bez przełącznika; w nawiasie przewaga w Ā.

| zbiór, N | `xx` | `xy` | `yx` | `yy` | przewaga | kryterium (≥ 0.05) |
|---|---|---|---|---|---|---|
| CIFAR-100, 0 | 0.622 | 0.540 | 0.528 | 0.540 | +0.082 (+0.065) | tak |
| CIFAR-100, 2000 | 0.658 | 0.608 | 0.522 | 0.545 | +0.050 (+0.042) | tak |
| CIFAR-10, 0 | 0.859 | 0.822 | 0.805 | 0.815 | +0.036 (+0.023) | nie |
| CIFAR-10, 2000 | 0.869 | 0.827 | 0.799 | 0.802 | +0.043 (+0.033) | nie |
| MNIST, 0 | 0.864 | 0.802 | 0.791 | 0.837 | +0.027 (+0.024) | nie |
| MNIST, 2000 | 0.944 | 0.870 | 0.756 | 0.872 | +0.071 (+0.052) | tak |
| Fashion-MNIST, 0 | 0.808 | 0.746 | 0.684 | 0.748 | +0.060 (+0.040) | tak |
| Fashion-MNIST, 2000 | 0.860 | 0.786 | 0.707 | 0.767 | +0.074 (+0.048) | tak |

**Werdykt wg prereg: jak w E5.2 — nie przechodzi** (CIFAR-100 tak; ze zbiorów dodatkowych tylko Fashion-MNIST). Obraz identyczny z E5.2: `xx` lepsze w 20/20 przebiegów w każdej komórce,
przewaga 0.03–0.08. Sposób wyboru λ nie zmienia wniosku: przełącznik trybu pomaga spójnie, ale umiarkowanie; wariant `xy` zawsze wybiera największe λ (prawie wyłączone hamowanie).

### 15k. E5.5 — impulsy poza CIFAR-100 i kodowanie na impulsach (2026-11-14; prereg.md sek. 8.10)

N = 10 000, 5 ziaren, λ z E5.2c. `results/e55/summary_e55.json`.

**Część A — odtwarzanie siecią impulsową, parametry (c = 4, q = 0.1) strojone tylko na CIFAR-100 × ResNet-18 przy N = 2000:**

| zbiór | dokładne | impulsowa, T = 300 / 1000 / 3000 | strata przy T = 3000 (średnia; największa) | impulsy na jednostkę (T = 3000) |
|---|---|---|---|---|
| SHD (zdarzeniowy) | 0.840 | 0.771 / 0.814 / 0.837 | 0.004; 0.006 | 13 |
| CIFAR-100 × ViT-B/16 | 0.816 | 0.785 / 0.806 / 0.815 | 0.001; 0.003 | 14 |
| CUB-200 × ViT-B/16 | 0.739 | 0.667 / 0.713 / 0.733 | 0.006; 0.007 | 16 |

- **H-T1 przeszła** (próg 0.01 na każdym zbiorze). Reguła strzelania przenosi się na inne dane, inne cechy i 200 klas bez strojenia.

**Część B — kodowanie z impulsów Poissona** (reguły hebbowskie liczone z liczby impulsów; n̄ = średnia liczba impulsów na jednostkę i przykład; odtwarzanie dokładne; w nawiasie: także pobudzenie testowe z impulsów):

| zbiór | analogowe | n̄ = 0.3 | 1 | 3 | 10 | 30 |
|---|---|---|---|---|---|---|
| SHD | 0.840 | 0.794 (0.667) | 0.818 (0.787) | 0.834 (0.817) | 0.837 (0.837) | 0.841 (0.840) |
| CIFAR-100 × ResNet-18 | 0.704 | 0.660 (0.601) | 0.680 (0.653) | 0.692 (0.680) | 0.699 (0.697) | 0.702 (0.701) |

- **H-P1 przeszła:** przy n̄ = 10 strata 0.003 (SHD) i 0.005 (CIFAR-100); próg 0.02. Już przy 1 impulsie na jednostkę strata wynosi 0.02.
- Ograniczenie: kodowanie i odtwarzanie impulsowe były testowane osobno, nie w jednym przebiegu od początku do końca; λ nie było strojone ponownie pod szum Poissona.

### 15l. E5.2f — cechy ViT-B/16 uczonego na ImageNet-21k (2026-11-14; prereg.md sek. 8.11)

Procedura E5.2c; obwód N = 10 000, 5 ziaren. `results/e52c/summary_e52f.json`. ACC / Ā.

| zbiór | prototypy | obwód, bez ekspansji | obwód, N = 10 000 | literatura (Ā) |
|---|---|---|---|---|
| CIFAR-100 | 0.862 / 0.906 | 0.881 / 0.926 | **0.900 / 0.936** | RanPAC 0.942, Fly-CL 0.939 |
| CUB-200 | 0.865 / 0.896 | 0.866 / 0.895 | **0.885 / 0.907** | RanPAC 0.927, Fly-CL 0.938 |
| ImageNet-R | 0.563 / 0.635 | 0.655 / 0.739 | **0.691 / 0.755** | (nie zapisano liczby odniesienia w prereg) |

- **H-F1 przeszła** (0.936 ≥ 0.90), **H-F2 przeszła** (0.907 ≥ 0.87).
- Luka do literatury: 0.006 na CIFAR-100, 0.02–0.03 na CUB-200. Przyczyny nie sprawdzaliśmy (tamte metody mają dodatkowe kroki — patrz prereg).
- Na CUB-200 z tymi cechami zysk nad prototypami jest mały (+0.011 w Ā, +0.020 w ACC): same cechy są już prawie wystarczające. Kryterium „≥ 0.05 nad prototypami” z E5.2b tu by nie przeszło — nie było dla tego zbioru cech rejestrowane.

### 15m. Pilot i E5.6 — interneurony bez składowych głównych; zbieżność dynamiki (2026-11-14; prereg.md sek. 8.12)

**Pilot** (`pilots/pilot_e56_interneurons_bound.py`, walidacja, jedno ziarno — eksploracyjny): liczby w `results/logs/pilot_e56.log`; streszczone w prereg 8.12.

**Zbieżność dynamiki odtwarzania (pilot, N = 2000, λ = 100):** krok y ← y + ω(x − (I+L)y), ω = 2/(λ_max + λ_min); ograniczenie ‖y_k − y*‖/‖y*‖ ≤ ((κ−1)/(κ+1))^k, κ = 1108.

| k | błąd względny | ograniczenie | ACC (dokładne 0.6395) |
|---|---|---|---|
| 10 | 0.96 | 0.98 | 0.556 |
| 100 | 0.71 | 0.84 | 0.615 |
| 300 | 0.41 | 0.58 | 0.634 |
| 1000 | 0.076 | 0.16 | 0.638 |
| 3000 | 1.2e-3 | 4.4e-3 | 0.6395 |

Ograniczenie zachodzi wszędzie. Dokładność zbiega znacznie szybciej niż stan: przy błędzie stanu 41% strata ACC to 0.006.

**E5.6 (potwierdzający; test, 5 ziaren; `results/e56/summary_e56.json`).** Końcowa ACC:

| N, k | pełne hamowanie | składowe główne | `gauss` (losowe) | `power` (dwa przejścia) | `power1` (pierwsze zadanie) |
|---|---|---|---|---|---|
| 2000, 200 (10%) | 0.658 | 0.623 | 0.589 | 0.600 | 0.579 |
| 2000, 400 (20%) | 0.658 | 0.654 | 0.625 | 0.640 | 0.626 |
| 10 000, 1000 (10%) | 0.704 | 0.700 | 0.675 | 0.689 | 0.673 |
| 10 000, 2000 (20%) | 0.704 | 0.705 | 0.691 | 0.701 | 0.692 |

- **H-N1 przeszła:** `power1`, N = 10 000, k = 2000: strata 0.0125 (próg 0.015; największa w ziarnie 0.0155).
- **H-N2 nie przeszła:** `power1` nie jest lepsze od wag losowych (różnica −0.011 przy N = 2000, 0/5 ziaren; −0.002 przy 10 000, 1/5 ziaren).
- Wniosek: uczenie wag wejściowych interneuronów tylko na pierwszym zadaniu nic nie daje — wystarczają wagi losowe, a kosztują 0.013 przy 10 000 jednostek i 20% interneuronów (0.03 przy 2000).
  Wagi uczone hebbowsko na wszystkich danych (`power`) zmniejszają stratę do 0.004, ale wymagają drugiego przejścia przez dane, więc nie są zgodne z uczeniem w jednym przejściu.
  Składowe główne pozostają najlepsze (0.000–0.004 przy 10 000). Lokalna reguła, która dochodzi do składowych głównych w jednym przejściu, pozostaje otwarta.

### 15n. E5.7 — impulsy od początku do końca; ograniczenie błędu na ziarnach testowych (2026-11-14; prereg.md sek. 8.13)

`results/e57/summary_e57.json`. 5 ziaren.

**Część A — uczenie z impulsów Poissona (n̄ = 10) + odtwarzanie siecią impulsową, N = 10 000, bez strojenia:**

| zbiór | analogowe, dokładne | uczenie z impulsów, odtwarzanie dokładne (test z impulsów / analogowy) | całość impulsowa, test z impulsów, T = 1000 / 3000 | całość impulsowa, test analogowy, T = 1000 / 3000 | impulsy odtwarzania na jednostkę (T = 3000) |
|---|---|---|---|---|---|
| CIFAR-100 × ResNet-18 | 0.704 | 0.696 / 0.700 | 0.682 / **0.694** | 0.684 / 0.698 | 13 |
| SHD | 0.840 | 0.835 / 0.840 | 0.809 / **0.830** | 0.815 / 0.833 | 14 |

- **H-Z1 przeszła:** strata wariantu głównego 0.010 na obu zbiorach (największa w ziarnie 0.012 i 0.015; próg 0.02). Straty z obu etapów się sumują, nie wzmacniają.

**Część B — ograniczenie ‖y_k − y*‖/‖y*‖ ≤ ((κ−1)/(κ+1))^k, CIFAR-100, 2000 obrazów testowych:**

| N (κ) | k | błąd (partia; największy po obrazie) | ograniczenie | ACC (dokładna) | największa strata ACC w ziarnie |
|---|---|---|---|---|---|
| 2000 (κ ≈ 1090) | 100 | 0.71; 0.74 | 0.83 | 0.636 (0.656) | 0.027 |
| | 300 | 0.40; 0.44 | 0.58 | 0.650 | 0.010 |
| | 1000 | 0.074; 0.091 | 0.16 | 0.656 | 0.002 |
| | 3000 | 0.0011; 0.0017 | 0.0042 | 0.656 | 0.000 |
| 10 000 (κ ≈ 5970) | 100 | 0.94; 0.94 | 0.97 | 0.652 (0.705) | 0.059 |
| | 300 | 0.83; 0.84 | 0.90 | 0.678 | 0.029 |
| | 1000 | 0.57; 0.59 | 0.72 | 0.694 | 0.013 |
| | 3000 | 0.23; 0.24 | 0.37 | 0.700 | 0.007 |

- **H-B1 przeszła:** 0 naruszeń w 50 komórkach (oba rodzaje normy). **H-B2 przeszła:** N = 2000, k = 1000: strata ACC ≤ 0.002 w każdym ziarnie (próg 0.01).
- Opisowo: przy 10 000 jednostek κ jest ok. 5,5 raza większe i stan po 3000 krokach ma jeszcze 23% błędu, ale dokładność traci tylko 0.005. Ograniczenie jest więc poprawne, lecz dla dokładności bardzo zachowawcze:
  składowe o małych wartościach własnych, które zbiegają najwolniej, mało wnoszą do wyniku klasyfikacji (tej interpretacji nie sprawdzaliśmy osobno).

### 15o. E5.2g — uzupełnienie tabeli 1 do 10 ziaren (2026-11-15; prereg.md, dopisek do sek. 8.6; opisowe)

`results/e52c/cifar100f_seeds5_9.json` + ziarna 0–4 z E5.2c. CIFAR-100 × ResNet-18, λ = 1000 (wybrane po Ā w E5.2c).

| N | ACC, 10 ziaren (odch. std; zakres) | Ā | ACC, ziarna 0–4 |
|---|---|---|---|
| 5000 | 0.685 (0.0015; 0.683–0.688) | 0.779 | 0.684 |
| 10 000 | 0.703 (0.0019; 0.700–0.706) | 0.792 | 0.704 |

W artykule: tabela 1 i streszczenie podają 0.703 (10 ziaren); porównania „impulsowa wobec dokładnej” zostają przy 0.704, bo liczono je na ziarnach 0–4.

### 16. Seria E6 — piloty do artykułu ECAI (2026-12-18; eksploracyjne, walidacja, bez prereg)

**Pilot E6.1 — λ jako wzmocnienie przy odtwarzaniu** (`pilots/pilot_e61_gain.py`, `results/pilot_e61/`; 11 zestawów cech × N ∈ {0, 2000}, 10 etapów). Średnia (najgorsza) strata Ā wobec λ strojonego na zestawie:
jedno λ = 316 dla wszystkich **0.0013 (0.0087)**; dof/n = 0.17 0.0023 (0.0123), z innych zbiorów 0.0026; GCV 0.0037 (0.0102); tr(C)/(Nλ) 0.0051; dof/N 0.0080; moc |y|²/|x|² 0.0124. Wyrocznia (najlepsze λ na każdym etapie): zysk tylko 0.0029.
**Wniosek: reguła homeostatyczna nic nie daje** — stałe λ jest lepsze od każdej z nich, a dobór λ na etapach ma mały pułap. Pomysł na wynik główny odpada. Zostaje użyteczna obserwacja: cechy standaryzowane → jedno λ bez strojenia na zbiór.

**Pilot E6.2 — LIF** (`pilots/pilot_e62_lif.py`; cifar100f, jedno ziarno, T = 3000, średnia z drugiej połowy okna; a = przeciek na krok):

| | dokładne | a = 0 | 1e-4 | 1e-3 | 1e-2 | a = 1e-3 i opóźnienie 1 / 2 / 5 kroków |
|---|---|---|---|---|---|---|
| N = 2000 | 0.640 | 0.640 | 0.638 | 0.635 | 0.599 | 0.634 / 0.627 / 0.618 |
| N = 10 000 | 0.684 | 0.675 | 0.670 | 0.658 | 0.607 | 0.661 / 0.656 / 0.637 |

Błąd wag L (N = 2000, a = 1e-3), dokładne rozwiązanie na zaburzonej macierzy → sieć impulsowa: szum 5% **0.042 → 0.622**; 10% 0.029 → 0.557; 20% 0.015 → 0.423; 8 bitów 0.629 → 0.639; 6 bitów **0.010 → 0.533**; 4 bity 0.016 → 0.301.
Nie wiadomo jeszcze, czy odporność daje próg i impulsy, czy samo przerwanie dynamiki, przeciek albo brak dodatkowej regularyzacji — kontrole w `pilots/pilot_e63_robust.py` (w kolejce).

To samo przy N = 10 000 (dokładne bez zaburzeń 0.684; sieć impulsowa a = 1e-3: 0.658): szum 20% 0.013 → **0.629**; 8 bitów 0.019 → **0.660**; 6 bitów 0.006 → **0.652**; 4 bity 0.033 → 0.543. Odporność jest większa niż przy N = 2000.

**Pilot E6.1 przy N = 10 000 (33 zestawy razem):** jedno λ = 562 traci średnio 0.0024 (najgorzej 0.0108); z λ = 316 ImageNet-R × IN-21k traci 0.020. Reguły homeostatyczne nadal gorsze (najlepsza 0.0037). RanPAC (Tabela A5) pokazał już, że stałe λ prawie wystarcza — nie jest to nowa obserwacja.

**Pilot kontrolny E6.3 (`pilots/pilot_e63_robust.py`) — odporność NIE jest zasługą impulsów.** Walidacja, jedno ziarno, ta sama zaburzona macierz. N = 2000 (bez zaburzeń 0.640):

| zaburzenie L | dokładne | dokładne + najlepsza przekątna | liniowa, 300 kroków | liniowa, 3000 | LIF (a = 1e-3), 3000 | zapisana odwrotność (RLS) | gotowy klasyfikator W |
|---|---|---|---|---|---|---|---|
| szum 5% | 0.042 | 0.615 | **0.621** | 0.321 | 0.622 | 0.601 | 0.639 |
| szum 10% | 0.029 | 0.601 | **0.611** | 0.015 | 0.557 | 0.440 | 0.639 |
| 8 bitów | 0.629 | 0.636 | 0.632 | 0.633 | 0.639 | 0.440 | 0.640 |
| 6 bitów | 0.009 | 0.611 | **0.625** | 0.026 | 0.533 | 0.298 | 0.641 |

Wyjaśnienie: błąd wag daje ujemne wartości własne; dokładne rozwiązanie i długa dynamika liniowa się rozbiegają, a krótka dynamika do nich nie dochodzi (przerwanie = regularyzacja). Impulsy są odporniejsze niż dynamika liniowa **przy tej samej długości** (3000), ale nie lepsze od przerwania po 300 krokach.
**Wniosek: kandydat E6.6 odpada jako wynik główny.** Zostaje węższe zdanie: stan obwodu (suma C) znosi błąd zapisu lepiej niż zapisana odwrotność typu RLS/ACIL — do potwierdzenia jako H-L3 (prereg 8.14).

### 17. E6.2 — neurony LIF przy kodowaniu i odtwarzaniu; błąd zapisu (2026-12-19; prereg.md sek. 8.14; zbiór testowy, 5 ziaren, N = 10 000)

`results/e62/summary_e62.json`.

| | dokładne, analogowe | odtwarzanie LIF (przeciek, opóźnienie 1 krok) | kodowanie LIF, odtwarzanie dokładne | **całość LIF** | impulsy na jednostkę (odtwarzanie) |
|---|---|---|---|---|---|
| CIFAR-100 × ResNet-18 | 0.704 | 0.682 | 0.687 | **0.666** | 15 |
| SHD | 0.841 | 0.811 | 0.821 | **0.800** | 18 |

| błąd zapisu | dokładne | + przekątna 100 | liniowa, 300 kroków | LIF | zapisana odwrotność (RLS) | gotowy klasyfikator W |
|---|---|---|---|---|---|---|
| CIFAR-100, szum 10% | 0.017 | 0.630 | 0.672 | 0.671 | 0.239 | 0.703 |
| CIFAR-100, 8 bitów | 0.019 | 0.631 | 0.673 | 0.681 | 0.233 | 0.704 |
| SHD, szum 10% | 0.066 | 0.734 | 0.811 | 0.808 | 0.383 | 0.839 |
| SHD, 8 bitów | 0.062 | 0.734 | 0.812 | 0.807 | 0.209 | 0.841 |

Wszystkie trzy hipotezy przechodzą (H-L1 na SHD ledwo: 0.0297 przy progu 0.03). Do artykułu: obwód działa z neuronami LIF w obu trybach kosztem ok. 0.04; stan potrzebny do dalszego uczenia (suma C) znosi zapis 8-bitowy przy odtwarzaniu w skończonym czasie,
a zapisana odwrotność nie. Zastrzeżenia: gotowy klasyfikator W znosi błąd najlepiej (ale nie pozwala uczyć się dalej); sama dynamika liniowa jest równie odporna co impulsy; kodowanie LIF liczone wzorem dla stałego prądu, bez szumu.

**Korekta do sek. 17 (2026-12-19, E6.2b w toku, SHD ziarna 0–3 z 5):** przewaga przy **8 bitach była artefaktem nierównej kwantyzacji**. Gdy przekątna odwrotności R jest zapisana osobno, tak jak w A, RLS przy 8 bitach ma na SHD ok. 0.83, a obwód (300 kroków) ok. 0.80. Liczb 0.67 / 0.23 i 0.81 / 0.21 **nie wolno użyć w artykule**.
Wynik dla szumu mnożnego 10% tej wady nie ma. Druga kontrola wypada dobrze: kwant liczony lokalnie (8 · 0.1 · std(x_i)/A_ii, bez dokładnego rozwiązania) daje na walidacji 0.663 wobec 0.661, a na SHD nie gorzej niż poprzedni. Pełny wynik po zakończeniu przebiegów.

### 18. E6.7 — przyspieszone odtwarzanie (2026-12-19; prereg.md sek. 8.17; zbiory testowe, N = 10 000, 5 ziaren) — **nowy główny wynik ECAI**

`results/e67/`, piloty `pilots/pilot_e67*.py`. ACC końcowa; „stopniowane” = impulsy z wartością, kwant 0.01·std(x_i)/A_ii, ok. 6–7 bitów. Bez strojenia na żadnym zbiorze.

| zbiór | dokładne | zwykła dynamika, 100 kroków | bezwładność, 30 / 100 kroków | **stopniowane, 30 / 100 kroków** | zdarzeń na jednostkę (100) |
|---|---|---|---|---|---|
| CIFAR-100 × ResNet-18 | 0.704 | 0.649 | 0.687 / 0.704 | 0.687 / **0.704** | 81 |
| CIFAR-100 × ViT IN-21k | 0.900 | 0.891 | 0.899 / 0.900 | 0.899 / **0.900** | 76 |
| CUB-200 × ViT IN-21k | 0.885 | 0.879 | 0.885 / 0.885 | 0.885 / **0.885** | 52 |
| ImageNet-R × ViT IN-21k | 0.693 | 0.680 | 0.692 / 0.693 | 0.692 / **0.693** | 70 |
| SHD | 0.841 | 0.784 | 0.819 / 0.841 | 0.818 / **0.841** | 66 |

- **H-A1 przechodzi** (5/5 zbiorów, strata ≤ 0.001). **H-A2 przechodzi** (0 naruszeń; μ₁ oszacowane z góry w każdym przebiegu, na ViT CIFAR-100 z zapasem tylko 0.1%). **H-A3 nie przechodzi:** na SHD po 30 krokach strata 0.021 przy progu 0.02; pozostałe cztery zbiory tak.
- Wcześniejsza wersja impulsowa (±1, 3000 kroków): CIFAR-100 0.694–0.701, LIF 0.682; SHD 0.837, LIF 0.811. Nowa jest dokładniejsza i 30 razy krótsza.
- **Ograniczenia do tekstu:** (1) impulsy ±1 z bezwładnością nie działają, wymagane są impulsy z wartością ok. 6 bitów (ma je Loihi 2); (2) zysk dotyczy **czasu**, nie liczby operacji: ok. 80 zdarzeń na jednostkę wobec 12 w wersji ±1; (3) szum wag 10% psuje wynik po ok. 100 krokach;
  (4) jednostka nie jest neuronem LIF, tylko sigma-delta z dwiema zmiennymi; (5) sama metoda (stacjonarna iteracja drugiego rzędu) jest klasyczna.
- **Twierdzenie (wersja z mniejszym pierwszym krokiem, prereg 8.18):** ‖z_k − y*‖ ≤ ρ^k(1 + k(1−ρ²)/(1+ρ²))‖y*‖, ρ = (√μ₁−1)/(√μ₁+1). Sprawdzone numerycznie na gęstej siatce widma (μ₁ = 10², 9.5·10³, 10⁵; 1000 kroków): iloraz błędu do ograniczenia ≤ 1 i równy 1 dla μ = 1, czyli ograniczenie jest dokładne.

### 19. E6.7h i E6.8 (2026-12-20; prereg.md sek. 8.18 i 8.16)

**E6.7h** (mniejszy pierwszy krok; wersja główna w artykule; `results/e67h/`): impulsy stopniowane T = 30 / 100: CIFAR-100 0.687 / 0.704, CIFAR-100 × ViT 0.899 / 0.900, CUB-200 0.885 / 0.885, ImageNet-R 0.691 / 0.693, SHD 0.818 / 0.842 (dokładne 0.704, 0.900, 0.885, 0.693, 0.841). Zdarzeń na jednostkę przy T = 100: 81, 76, 52, 70, 64.

**E6.8 — metody uczone lokalnie** (jedno przejście, bez bufora, te same cechy; 5 ziaren; krok strojony na każdym zbiorze; `results/e68/`). ACC końcowa, lepsze z N = 0 i N = 10 000:

| zbiór | prototypy | 5 prototypów | delta | delta, maska | softmax | softmax, maska | **obwód** | przewaga |
|---|---|---|---|---|---|---|---|---|
| CIFAR-100 × ResNet-18 | 0.561 | 0.547 | 0.452 | 0.590 | 0.451 | 0.588 | **0.704** | +0.114 |
| CIFAR-100 × ViT IN-21k | 0.862 | 0.838 | 0.836 | 0.870 | 0.837 | 0.871 | **0.900** | +0.029 |
| CUB-200 × ViT IN-21k | 0.865 | 0.855 | 0.800 | 0.819 | 0.813 | 0.843 | **0.885** | +0.020 |
| ImageNet-R × ViT IN-21k | 0.563 | 0.483 | 0.509 | 0.601 | 0.531 | 0.634 | **0.691** | +0.057 |
| SHD | 0.579 | 0.629 | 0.366 | 0.567 | 0.393 | 0.382 | **0.837** | +0.209 |

Najlepszą metodę lokalną wybieramy na zbiorze testowym, co działa na jej korzyść. **H-B1 nie przechodzi** (dwa zbiory z mocnymi cechami ViT poniżej 0.03); do artykułu: „najlepszy na każdym zbiorze, o 0.02–0.21”.

**Krzywe do rys. 2** (`run_e67_curves.py`, `results/e67c/`; opisowe; SHD 5 ziaren, CIFAR-100 2 z 5 w chwili zapisu). Dokładność po 30 / 50 / 100 krokach: CIFAR-100 — stopniowane 0.688 / 0.701 / 0.705, gradienty sprzężone 0.691 / 0.702 / 0.704, zwykła 0.615 / 0.630 / 0.648; SHD — 0.817 / 0.838 / 0.842, 0.827 / 0.840 / 0.840, 0.737 / 0.764 / 0.784.
Impulsy ±1: 0.700 i 0.837 po 3000 krokach. Przez pierwsze 5–10 kroków wersja stopniowana jest gorsza od zwykłej.

**Postać członu drugiego rzędu** (`analyze_momentum_forms.py`, 2026-12-20; rachunek bez danych, opisowy). Casco-Rodriguez i in. (arXiv 2611.29888) uważają pamięć własnego stanu za nierealną dla neuronu i proponują pochodną **wejść** opóźnioną o krok.
W naszym układzie liniowym, przy najlepszych parametrach i widmie [1, μ], liczba kroków na e-krotny spadek błędu: μ = 530: 11.5 (nasza) / 25.4 (ich); 2500: 25.0 / 56.6; 3700: 30.4 / 69.1; 4500: 33.5 / 76.3; 8800: 46.9 / 107.2; zwykłe hamowanie μ/2.
Skalowanie √μ zostaje, koszt 2.2–2.3×. To tempo asymptotyczne; dokładności na zbiorach z tą postacią nie liczyliśmy.

## 20. E6.9 — szum wag hamujących a przyspieszone odtwarzanie (2026-12-20; kryterium: prereg.md sek. 8.19)

Zbiór testowy, 5 ziaren, N = 10 000, impulsy stopniowane; szum mnożny niezależny dla każdej wagi. `results/e69/`, `python run_e69_noise.py --analyze`; tabela do artykułu: `article/make_ecai_noise_table.py`.

**H-N1 (szum 10%, μ₀ = 100, T = 50, strata ≤ 0.04 na każdym zbiorze): NIE PRZECHODZI.** Straty: CIFAR-100×ResNet 0.036, CUB 0.010, ImageNet-R 0.011, **SHD 0.042**
(CIFAR-100×ViT: w chwili zapisu 1 z 5 ziaren, 0.005; werdyktu nie zmienia, bo wystarczy jeden zbiór).

Opisowo, strata do rozwiązania dokładnego bez szumu, najgorszy zbiór:

| szum | μ₀ = 1, T = 30 | μ₀ = 1, T = 100 | μ₀ = 10, T = 50 | μ₀ = 100, T = 50 |
|---|---|---|---|---|
| 0 | 0.023 | < 0.001 | 0.016 | 0.042 |
| 2% | 0.023 | 0.007 | 0.015 | 0.042 |
| 5% | 0.024 | **0.13** | 0.018 | 0.042 |
| 10% | 0.024 | **załamanie** (4 z 5 zbiorów) | 0.020 | 0.042 |

- Ustawienie z artykułu (μ₀ = 1, 100 kroków) jest bezpieczne przy szumie 2%, a przy 5% już nie.
- Szum prawie nie szkodzi przez pierwsze 30 kroków. H-N1 przepadło głównie przez samo tłumienie: μ₀ = 100 traci na SHD tyle samo bez szumu (0.042).
- μ₀ = 10 i 50 kroków traci najwyżej 0.02 przy każdym szumie, ale to wybór po obejrzeniu wyników, więc tylko opisowo.
