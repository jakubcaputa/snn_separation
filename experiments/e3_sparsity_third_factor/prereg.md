# E3 — hipotezy i kryteria zapisane przed uruchomieniem

*Przeniesione 2026-10-31 z README.md bez zmian treści; numeracja sekcji (2, 6, 6a–6k) zachowana, bo odwołuje się do niej kod. Każda podsekcja ma datę zapisu — kryteria nie były zmieniane po uruchomieniu. Werdykty: README.md sek. 3, liczby: wyniki_szczegolowe.md.*

## 2. Hipotezy (falsyfikowalne)

| # | hipoteza | eksperyment | obalona, jeśli |
|---|---|---|---|
| **H-E3a** | dokładność czytnika ma maksimum przy pośrednim `f`, a dekorelacja rośnie monotonicznie do ciszy | E3.1 | dokładność monotoniczna w `f` (maksimum na brzegu siatki) |
| **H-E3b** | przy wyrównanym `f` hamowanie fazowe nie zmienia dokładności (funkcjonalna wersja E1′) | E3.2 | istotne nachylenie po korekcji |
| **H-E3c** ⭐ | `f` sterowane nowością daje mniejsze zapominanie niż stałe `f` równe jego średniej | E3.3 | brak istotnej różnicy `mod_novelty` vs `fixed_matched` |
| **H-E3d** | sterowanie rzadkością pomaga bardziej niż sterowanie tempem uczenia tym samym sygnałem | E3.3 | `3f_lr` ≥ `mod_novelty` |

H-E3c jest hipotezą nośną. H-E3d decyduje o pozycjonowaniu względem klasycznej
reguły trójczynnikowej. H-E3a ma wartość sama w sobie (łączy się z artykułem
metodologicznym — wariant (a) w STATUS sek. 4.1).

---

---

## 6. Statystyka — zapisać w kodzie przed uruchomieniem

Lekcja z E1‴: kryterium ustalone z góry, potwierdzenie na nowych ziarnach.

- **Kontrast główny (H-E3c):** `BWT(mod_novelty) − BWT(fixed_matched)`, parowany po
  ziarnach; test Wilcoxona, α = 0.05. Kryterium: istotny i ten sam znak w ≥ 8/10 ziaren.
- **H-E3d:** analogicznie `mod_novelty` vs `3f_lr`.
- **H-E3a:** maksimum dokładności w punkcie wewnętrznym siatki `f` w ≥ 4/5 ziaren.
- **H-E3b:** nachylenie dokładność(`W_FS_GC`), korekta Bonferroniego po poziomach `f`.
- **Potwierdzenie:** jeśli H-E3c przejdzie, powtórka na 10 **nowych** ziarnach
  z niezmienionymi hiperparametrami, zanim cokolwiek napiszemy.
- Hiperparametry (`η`, `T`, `τ_N`, `f_gęsty`, `f_rzadki`) stroimy na osobnych ziarnach
  i zamrażamy przed E3.3.

---

### 6a. Test potwierdzający H-E3e (zapisane 2026-10-13, PRZED uruchomieniem)

Przebieg główny (sieci 0–4) obalił H-E3c, a wariant odwrócony `mod_novelty_inv`
(nowość → gęstszy kod) zapominał mniej niż `fixed_matched` — ale był to warunek
dodatkowy, a `fixed_matched` dopasowano do średniego f **innego** warunku. Stąd:

- **H-E3e:** `mod_novelty_inv` zapomina mniej niż stałe f równe **jego własnemu**
  średniemu f (`fixed_matched_inv`).
- **Dane:** nowe sieci, ziarna 5–9 × kolejności 0, 1 (10 przebiegów na kombinację);
  hiperparametry bez zmian (`hparams.json` z 2026-10-12).
- **Kryterium (per kombinacja neuron × czytnik):** BWT(`mod_novelty_inv`) −
  BWT(`fixed_matched_inv`) > 0, Wilcoxon parowany p < 0.05, dodatni w ≥ 8/10.
- **Werdykt:** H-E3e potwierdzona, jeśli kryterium spełniają **obie kombinacje z
  czytnikiem R-STDP** (izh, lif) — to jest czytnik trójczynnikowy, o który chodzi
  w E3. Kombinacje z regułą delta raportujemy, ale nie wchodzą do werdyktu (reguła
  delta zapomina prawie całkowicie w każdym warunku, BWT ≈ −0.9).

### 6b. E3.5 — odporność obalenia H-E3c (zapisane 2026-10-22, PRZED uruchomieniem)

**Cel:** sprawdzić, czy „nowość → rzadszy kod zapomina więcej niż stały kod o tej samej
średniej” zachodzi także w innych architekturach i przy innej regule czytnika, a nie
tylko w konfiguracji z E3.3. Skrypt `run_dose.py`, figura i kryteria w `analyze.py`.

- **Siła modulacji g** ∈ {−1, −0.5, 0, +0.5, +1}: f_spoczynek = f_c·r^{g/2}, f_nowość =
  f_c·r^{−g/2}, f_c = √(f_gęsty·f_rzadki), r = f_gęsty/f_rzadki (g = +1 ≡ `mod_novelty`,
  g = −1 ≡ `mod_novelty_inv`). Dla każdego g ≠ 0 kontrola: stałe f = średnie f
  zrealizowane przez modulację. **Efekt Δ(g) = BWT(mod g) − BWT(stałe f g).**
- **Osie (komórki):** architektura warstwy DG {N = 500, 1000, 2000, 5000 przy fan-in 30;
  fan-in 10 i 100 przy N = 2000} × neuron {Izhikevich, LIF} × czytnik {R-STDP, delta,
  **rgate**} = 36 komórek. `rgate` = trójczynnikowa bez osłabiania (nagroda bramkuje tylko
  wzmacnianie wybranego, poprawnego wyjścia; skalowanie synaptyczne) — czytnik, który sam
  prawie nie zapomina, więc efekt rzadkości nie jest maskowany regułą (E3.4).
- **Przebiegi:** sieci 0–4 dla N = 2000 / fan-in 30, sieci 0–2 dla pozostałych;
  kolejności 0, 1 (10 lub 6 przebiegów na komórkę).
- **Hiperparametry:** η i regulator z ziarna 99 (architektura domyślna) dla wszystkich
  architektur, bez ponownego strojenia; η i f_gęsty/f_rzadki dla `rgate` strojone tak samo
  jak dla pozostałych czytników (walidacja, ziarno 99) przed przebiegiem.

**Kryteria:**
1. **Obalenie H-E3c jest odporne**, jeśli średnie Δ(+1) < 0 w ≥ 90% komórek (≥ 33/36)
   **i** w żadnej komórce Δ(+1) nie jest istotnie dodatnie (Wilcoxon p < 0.05).
   Jeśli w którejś komórce Δ(+1) jest istotnie dodatnie — H-E3c działa w tej
   konfiguracji, a obalenie nie jest ogólne.
2. **Czytnik bez osłabiania:** to samo kryterium osobno dla 12 komórek z `rgate`
   (≥ 11/12, żadna istotnie dodatnia). To jest najważniejszy test — tu pytanie jest
   najczystsze.
3. **Dawka–odpowiedź (opisowo):** w ilu komórkach Δ(+1) ≤ Δ(+0.5) ≤ 0 (monotonicznie);
   oraz znak Δ(−1) (kierunek odwrócony) — raportujemy bez kryterium.

### 6c. E3.6 — H-E3c na zadaniu separacji wzorców z `dg_core` (zapisane 2026-10-22, PRZED uruchomieniem)

**Cel:** sprawdzić tę samą hipotezę na zadaniu, dla którego model DG został zbudowany,
z modelem `dg_core` bez zmian (Brian2, 200 GC + FS + HMC, parametry domyślne). Skrypt
`run_dgtask.py`.

- **Zadanie** jak w 1A (`readout_deferred/run_classification.py`): 10 prototypów
  o wzajemnym podobieństwie R_in ∈ {0.5, 0.75, 0.9}, p_active = 0.25, szum bit-flip 0.2;
  100 prób uczących i 50 testowych na klasę; uczone sekwencyjnie parami
  (0/1 → … → 8/9), 3 epoki na zadanie, czytnik 10-klasowy na częstotliwościach GC.
- **Poziomy K_GC:** bisekcja (`solve_k_gc_for_active_fraction`, średnia z 3
  prototypów) do f ∈ {3, 5, 7, 10, 14, 20, 30%}; f_c = 10%, r = 4 (ustalone z góry,
  bez strojenia na tym zadaniu).
- **Dawka–odpowiedź** g ∈ {−1, −0.5, 0, +0.5, +1} z kontrolą stałego f o tej samej
  średniej, jak w E3.5; czytniki R-STDP, delta, rgate z η jak dla MNIST (Izhikevich).
  Regulator: a, b z pilotażu na sieci 99 (dla każdego R_in i czytnika osobno), τ = 20.
- **Przebiegi:** sieci 0–2 × kolejności 0, 1 (6 na komórkę), 3 R_in × 3 czytniki =
  9 komórek.
- **Kryterium:** jak w sek. 6b, pkt 1: obalenie H-E3c przenosi się na zadanie
  separacji, jeśli Δ(+1) < 0 w ≥ 8/9 komórek i w żadnej nie jest istotnie dodatnie
  (Wilcoxon p < 0.05). Dodatkowo raportujemy, czy przy najwyższym podobieństwie
  (R_in = 0.9) — gdzie separacja powinna być najważniejsza — kierunek jest inny.

> ⚠️ **Zastrzeżenie (2026-10-22, po odpowiedzi prof. Błasiak):** E3.6 liczy się na
> obecnej kalibracji `dg_core` — gęste tło wejściowe 400 Hz i hamowanie toniczne ~74%.
> Według odpowiedzi kalibrować trzeba do ex vivo (wejście = salwy protokołu Madara),
> hamowanie toniczne jest za silne względem fazowego, a separację trzeba oceniać razem
> z R_w (`korespondencja/2026-10-22_odpowiedz_blasiak.md`). E3.6 odpowiada więc na pytanie
> „czy H-E3c przenosi się na zadanie separacji w obecnym modelu”, a nie „w modelu
> skalibrowanym do skrawka” — to drugie dopiero po rekalibracji.

### 6e. E3.6x — to samo zadanie na modelu skalibrowanym do skrawka (zapisane 2026-10-24, PRZED uruchomieniem)

Model: `dg_core.exvivo.exvivo_best_config()` — najlepszy punkt siatki v3 kalibracji ex vivo
(salwa 20 mV, p_rel 0.6, PP→FS 0.5, FS→GC 2, GC→FS ≈ 0, FS→FS 1, K_GC przez bisekcję).
Wejście: wzorzec wskazuje, które GC dostają salwy (p_active 0.25, szum 0.2 jak wyżej);
salwy w pociągu Poissona 10 Hz (jak protokoły Madara), osobnym dla każdej próby, wspólnym dla
wszystkich poziomów K; bez tła (skrawek). Poziomy f: 3–20% (ok. 25% GC dostaje wejście, więc
30% jest nieosiągalne); f_c = 10%, r = 4 bez zmian. Wszystko inne (zadanie, czytniki, η,
dawka–odpowiedź, pilotaż na sieci 99, sieci 0–2 × 2 kolejności) **jak w sek. 6c**.
Skrypt: `run_dgtask.py --regime exvivo`, wyniki `results/e36x/`.
Uwaga z testu (2026-10-24): K skalibrowane na 3 prototypach daje na rzeczywistych próbach
f ≈ 4–6% dla poziomów 3% i 5% (kilka GC odpala zawsze), więc dolny koniec zakresu jest
płytszy niż zakładano. Regulator i kontrola wybierają poziomy po ZMIERZONYM f, więc
porównanie modulacja vs stałe f pozostaje uczciwe, ale efektywna rozpiętość r < 4.

**Kryterium — identyczne jak w sek. 6c** (obalenie H-E3c przenosi się, jeśli Δ(+1) < 0
w ≥ 8/9 komórek i w żadnej nie jest istotnie dodatnie). Dodatkowo porównujemy komórka po
komórce z E3.6 (stara kalibracja): czy kierunek Δ(+1) się zgadza.

### 6f. E3.8 — test mechanizmu „rozcieńczać przy osłabianiu, izolować przy wzmacnianiu” (zapisane 2026-10-27, PRZED uruchomieniem)

**Hipoteza** (z dyskusji 2026-10-26): reguły znormalizowane per obraz zmieniają odpowiedź
czytnika o tyle samo niezależnie od gęstości kodu, więc gęsty kod rozkłada każdą poprawkę
na więcej synaps. Przy regułach z osłabianiem duże, szkodliwe poprawki na starcie nowego zadania
są przy „nowość → gęściej” rozcieńczone, a przy „nowość → rzadziej” skoncentrowane na
najsilniej pobudzonych neuronach, z których czytane są stare klasy. Przy regule bez osłabiania
nie ma czego rozcieńczać i lepsza jest izolacja (rzadki kod). Skrypt `run_mechanism.py`,
Split-MNIST, architektura domyślna, sieci 0–4 × kolejności 0, 1, oba neurony.

Nowe reguły (`learning.py`): `rstdp_raw`, `delta_raw` — bez normalizacji per obraz (stała skala
dobrana przy f_c, żeby średnia wielkość zmian była porównywalna); `rmix` — `rgate` z udziałem
osłabiania λ (przy pomyłce wagi do wybranego wyjścia maleją o λ·η·ĉ).

**Kryteria** (każde osobno dla Izhikevicha i LIF, Wilcoxon parowany po 10 przebiegach):
- **H-M1 (rozcieńczanie):** w oknach nowości (pierwsze 300 obrazów zadań 2–5) część zmian wag
  trafiająca w wagi starych klas na ich neuronach jest **mniejsza** przy „nowość → gęściej” niż
  przy stałym f o tej samej średniej ocenianym na tym samym poziomie (`matched_inv_evalrest`);
  p < 0.05, ≥ 8/10, dla R-STDP i delta.
- **H-M2 (rola normalizacji):** przewaga „nowość → gęściej” (Δ(−1)) jest **mniejsza** bez
  normalizacji niż z nią (Δ(−1)_raw − Δ(−1)_norm < 0, p < 0.05), dla R-STDP i delta.
- **H-M3 (kontrola oceny):** „nowość → gęściej” zapomina mniej niż stałe f o tej samej średniej
  oceniane na tym samym (rzadkim) poziomie — Δ(−1)_evalrest > 0, p < 0.05, ≥ 8/10, dla R-STDP
  i delta. Jeśli nie — wcześniejsza przewaga była artefaktem poziomu oceny.
- **H-M4 (udział osłabiania):** Δ(+1) zmienia znak z λ: Δ(+1) > 0 przy λ = 0 i Δ(+1) < 0 przy
  λ = 1, oba p < 0.05.

**Mechanizm uznajemy za poparty**, jeśli H-M3 i H-M4 przechodzą dla obu neuronów, a H-M1 lub
H-M2 dla co najmniej jednego czytnika z osłabianiem.

### 6g. E3.7 — sieć z warstwą ukrytą uczoną trójczynnikowo (zapisane 2026-10-27, PRZED uruchomieniem)

Skrypt `run_hidden.py`: kod DG → warstwa ukryta (500 jednostek ReLU) → 10 wyjść; obie warstwy
uczone regułą typu AGREL (Roelfsema & van Ooyen 2005; nagroda × sprzężenie zwrotne od
wybranego wyjścia × aktywność). Warianty: `agrel` (błąd predykcji nagrody może być ujemny →
osłabianie) i `agrel_pos` (tylko nagroda zmienia wagi → bez osłabiania); skalowanie synaptyczne
w obu. η strojone na sieci 99 (MNIST statycznie, walidacja), regulator z pilotażu na sieci 99;
f_gęsty/f_rzadki = 10%/3%. Jednostki warstwy ukrytej są „częstotliwościowe” (nie impulsowe).

**Kryterium (H-L1):** przewidywanie zasady z E3.5/E3.8 — Δ(+1) („nowość → rzadziej” vs stałe f
o tej samej średniej) **ujemne** dla `agrel` i **dodatnie** dla `agrel_pos`; w każdej z 4 komórek
(wariant × neuron) Wilcoxon p < 0.05 i właściwy znak w ≥ 8/10 przebiegach. Zasada przenosi się
na sieć z warstwą ukrytą, jeśli przechodzą wszystkie 4 komórki.

### 6h. E3.9 — zapominanie: przewaga nowych klas czy zniszczenie starych wag? (zapisane 2026-10-28, PRZED uruchomieniem)

**Hipoteza** (z E3.8, sek. 12f): przy czytnikach z osłabianiem (R-STDP, delta) zapominanie na
Split-MNIST class-incremental to głównie **przewaga nowych klas** — wiedza o starych klasach
zostaje w wagach, ale wyjścia nowszych klas wygrywają na obrazach starych klas. „Nowość →
gęściej” zapomina mniej, bo ogranicza tę przewagę. Skrypt `run_errors.py`: te same warunki
i ziarna co w E3.8 (mod, inv, stałe f o tej samej średniej, `matched_inv_evalrest`), czytniki
rstdp, delta, rgate, sieci 0–4 × kolejności 0, 1, oba neurony. Po nauce wszystkich zadań, na
obrazach testowych zadań 1–4 (cyfry 0–7):

- `acc_class` — dokładność 10-klasowa; `acc_within` — wybór ograniczony do 2 klas prawdziwego
  zadania; `acc_debiased` — po standaryzacji każdego wyjścia na zbalansowanej próbce obrazów
  treningowych wszystkich klas (korekta „z wyrocznią”, jak BiC);
- `err_newer` / `err_last` — część błędów wskazujących klasę nowszego / ostatniego zadania.

**Kryteria** (każde osobno dla neuronu × czytnika z osłabianiem, Wilcoxon parowany, 10 przebiegów):
- **H-R1 (wiedza zostaje):** przy stałym f (`matched_mod`) `acc_within` ≥ 0.80 (średnio) i
  `acc_within − acc_class` ≥ 0.30, p < 0.05, ≥ 8/10.
- **H-R2 (błędy idą w nowe klasy):** przy stałym f `err_newer` ≥ 0.80 (średnio, ≥ 8/10 przebiegów).
- **H-R3 (gęściej = mniej przejmowania):** `err_last` mniejsze przy „nowość → gęściej” niż
  przy `matched_inv_evalrest` (ta sama ocena), p < 0.05, ≥ 8/10; oraz `acc_within` różni się
  o mniej niż 0.03 (różnica dokładności wynika z przechylenia, nie z wiedzy).
- **H-R4 (korekta odzyskuje):** `acc_debiased − acc_class` ≥ 0.20 przy stałym f, p < 0.05.

**Mechanizm „przewagi nowych klas” uznajemy za poparty**, jeśli H-R1, H-R2 i H-R3 przechodzą
dla delty i R-STDP u obu neuronów (H-R4 — pomocniczo). Jeśli H-R1 nie przechodzi
(`acc_within` niskie), zapominanie to zniszczenie starych wag. rgate raportujemy opisowo
(oczekiwanie: mała przewaga nowych klas, bo prawie nie zapomina).

### 6i. E3.7b — warstwa ukryta bez osłabiania heterosynaptycznego (zapisane 2026-10-28, PRZED uruchomieniem)

Powód: w E3.7 (sek. 12g) normalizacja wag jednostki ukrytej wspólnej dla klas działała jak
osłabianie, więc `agrel_pos` nie był wariantem „bez osłabiania”. `run_hidden.py`, trzy nowe
warianty (szczegóły w docstringu): `pos_bound` (tylko nagroda, W1 bez normalizacji, wagi
przycięte do ±4/√n_in), `pos_pool` (tylko nagroda, 10 pul po 50 jednostek przypisanych
wyjściom — normalizacja tylko w obrębie klasy), `agrel_bound` (z osłabianiem, W1 ograniczone
jak w `pos_bound` — kontrola kierunku). Procedura jak w 6g: η z {0.01, 0.03, 0.1, 0.3} na sieci 99,
regulator z pilotażu na sieci 99, f_gęsty/f_rzadki = 10%/3%, sieci 0–4 × kolejności 0, 1.

**Kryterium (H-L1b):** Δ(+1) **dodatnie** dla `pos_bound` i `pos_pool`, **ujemne** dla
`agrel_bound`; w każdej komórce (wariant × neuron) Wilcoxon p < 0.05 i właściwy znak w ≥ 8/10.
**Warunek sensowności:** komórka jest rozstrzygająca tylko, jeśli ACC przy stałym f > 0.25
(czyli więcej niż „pamięta tylko ostatnie zadanie” ≈ 0.20); w przeciwnym razie raportujemy ją
jako nierozstrzygającą, a nie jako obalenie. Zasada przenosi się na warstwę ukrytą, jeśli
przechodzą wszystkie rozstrzygające komórki i jest ich co najmniej 4 z 6, w tym oba warianty
„tylko nagroda” dla co najmniej jednego neuronu.

### 6j. E3.9h — rozbicie błędów dla sieci z warstwą ukrytą (zapisane 2026-10-29, PRZED uruchomieniem)

Pytanie: czy prawie całkowite zapominanie **wspólnej** warstwy ukrytej (E3.7 `agrel_pos`, E3.7b
`pos_bound`; BWT ≈ −0.7…−0.9) to też przewaga nowych klas, jak przy czytnikach liniowych z
osłabianiem (E3.9), czy zniszczenie reprezentacji starych klas? Kontrola: `pos_pool`. Skrypt
`run_hidden_errors.py`: te same sieci, ziarna, η i regulator co E3.7/E3.7b; miary jak w 6h.
Warunki: stałe f przy f_c (`fixed`), g = +1 i jego stałe f, g = −1 i stałe f o jego średniej
oceniane na tym samym poziomie (`matched_inv_evalrest`).

**Kryteria** (osobno dla wariantu wspólnego × neuron, warunek `fixed`, 10 przebiegów):
- **przewaga nowych klas**, jeśli `acc_within` ≥ 0.80 (średnio), `acc_within − acc_class` ≥ 0.30
  (p < 0.05, ≥ 8/10) i `err_newer` ≥ 0.80 (średnio);
- **zniszczenie reprezentacji**, jeśli `acc_within` < 0.65 (losowo = 0.50);
- w pozostałych przypadkach — mieszane (raportujemy liczby).
Pomocniczo: czy „nowość → rzadziej” (które w `pos_bound` zmniejsza zapominanie o 0.18) podnosi
`acc_within` (ochrona wiedzy) czy tylko obniża `err_last` (mniej przejmowania) — porównanie
`mod` z `matched_mod`, Wilcoxon.

### 6k. Fig. 1 — poziomy f 70% i 90% (2026-10-29, opisowo)

Uzupełnienie E3.1 bez zmiany istniejących kodów: osobne kody dla f ∈ {0.70, 0.90}
(`precompute_codes.py --levels 0.7 0.9 --tag hi` → `results/codes/{neuron}_s{seed}_hi.npy`)
i E3.1 na nich (`run_static.py --exp e31 --codes-tag hi` → `results/e31_hi/`); te same sieci 0–4,
te same η. Bez kryterium — pytanie opisowe: czy po maksimum przy 10–25% dokładność dalej spada
i czy losowa projekcja zachowuje się tak samo. Uwaga: przy f = 90% K może spaść poniżej −4
(G_crit < 0), czyli neurony strzelają bez wejścia — zapisujemy K w meta.

### 6d. E3.7 — sieć uczona R-STDP z warstwą ukrytą (plan pierwotny; zrealizowany jako 6g)

Uwaga z 2026-10-22: wynik może zależeć od tego, *jaka sieć* uczy się regułą
trójczynnikową — dotąd uczył się tylko czytnik liniowy na stałym kodzie. E3.7: warstwa
ukryta między DG a czytnikiem (albo plastyczne połączenia PP→DG), uczona trójczynnikowo
z sygnałem zwrotnym od wybranego wyjścia (typu AGREL, Roelfsema & van Ooyen 2005).
Kodów nie da się wtedy liczyć z góry — wymaga symulacji w pętli na GPU. Rozpocząć po
wynikach E3.5 i E3.6.

### 6l. E3.10 — sterowanie rzadkością a standardowa korekta przechylenia (zapisane 2026-11-01, PRZED uruchomieniem)

**Pytanie** (Q-ML1, README sek. 6a): skoro przy czytnikach z osłabianiem korzystne sterowanie działa
przez przechylenie wyjść (E3.9), czy daje coś ponad standardową korektę bez starych danych?
Korekta: **WA** (weight aligning, Zhao i in. 2020) — po nauce zadania t wagi wyjść klas zadania t
mnożone przez γ = średnia norma wag klas starszych / średnia norma wag klas zadania t; dalsza nauka
startuje z wyrównanych wag. Skrypt `run_wa.py`: czytniki rstdp, delta (rgate pominięty — normalizuje
kolumny, WA nic w nim nie zmienia); warunki mod, matched_mod, inv, matched_inv, matched_inv_evalrest,
każdy bez WA i z WA; sieci 0–4 × kolejności 0, 1; oba neurony; hiperparametry bez zmian.

**Kryteria** (każde osobno dla neuronu × czytnika — 4 komórki; Wilcoxon parowany, 10 przebiegów):
- **H-W1 (WA działa, test poprawności):** BWT(matched_inv, WA) − BWT(matched_inv, bez WA) > 0,
  p < 0.05, ≥ 8/10.
- **H-W2 (główne — sterowanie ponad WA):** przy WA Δ(−1) = BWT(inv) − BWT(matched_inv) > 0,
  p < 0.05, ≥ 8/10.
- **H-W3 (pomocniczo — co jest silniejsze):** porównanie BWT(inv, bez WA) z BWT(matched_inv, WA)
  — opisowo, z ACC obok.

**Werdykt:** „sterowanie rzadkością dodaje coś ponad WA”, jeśli H-W2 przechodzi w ≥ 3/4 komórkach;
„WA zastępuje sterowanie”, jeśli H-W2 nie przechodzi w żadnej, a średnie Δ(−1) przy WA ≤ 0.02 we
wszystkich; w pozostałych przypadkach — częściowo. Raportujemy też Δ(−1) przy WA względem
`matched_inv_evalrest` i Δ(+1) („nowość → rzadziej”) przy WA.

### 6m. E3.11 — potwierdzenie E3.9 i E3.5 na nowych sieciach (zapisane 2026-11-01, PRZED uruchomieniem)

**Pytanie** (Q-ML2): czy kluczowe wyniki z sieci 0–4 powtarzają się na sieciach 5–9 (nieużywanych
w E3.5, E3.8, E3.9; użytych tylko w potwierdzeniu E3.3)? Hiperparametry, regulator i kod bez zmian;
wyniki w osobnych katalogach (`results/e35_confirm/`, `results/e39_confirm/`).

**Kryteria** (sieci 5–9 × kolejności 0, 1 = 10 przebiegów na komórkę; Wilcoxon parowany):
- **E3.5 (architektura domyślna, `run_dose.py`):** Δ(+1) > 0 dla rgate oraz Δ(+1) < 0 dla R-STDP
  i delty, w każdej z 6 komórek (neuron × czytnik) p < 0.05 i właściwy znak w ≥ 8/10.
  Potwierdzone, jeśli przechodzi 6/6.
- **E3.9 (`run_errors.py`):** kryteria H-R1, H-R2, H-R3 z sek. 6h bez zmian, dla R-STDP i delty
  u obu neuronów. Potwierdzone, jeśli przechodzi to samo co na sieciach 0–4 (H-R1, H-R2 wszędzie;
  H-R3 dla delty); osobno raportujemy, czy H-R3 dla R-STDP przechodzi na nowych sieciach.

### 6n. Program „mapa warunków” E3.12–E3.15 — protokół eksploracji i potwierdzenia (zapisane 2026-11-03, PRZED uruchomieniem)

**Cel** (po rozmowie z promotorem, artykuł ML na ECAI): znaleźć i potwierdzić warunki, w których
sterowanie rzadkością DG sygnałem nowości zmniejsza zapominanie — i opisać całą mapę, nie tylko
warunki pozytywne. Osie: **A** czym sterujemy (A1 hamowanie toniczne `K` — zrobione; A2 poziom k-WTA,
czyli hamowanie zależne od aktywności; A3 rekrutacja rzadko używanych neuronów), **B** reguła uczenia,
**C** rozmiar warstwy N, **D** zadanie.

**Faza 1 — eksploracja (sieci 0–4 × kolejności 0, 1; Split-MNIST):**
- **E3.12 (A2, `run_knobs.py --knob kwta`):** kod = k-WTA (binarny, top-k napędu X·M, fan-in 30),
  nowość przesuwa f między 10% a 2.5% (f_c = 5%, r = 4, ustalone z góry); warunki mod (g = +1), inv
  (g = −1) i stałe f o ich średnich; czytniki rgate, fly, rstdp, delta; N ∈ {1000, 2000, 5000, 10000, 20000}.
- **E3.13 (A3, `run_knobs.py --knob recruit`):** k-WTA przy stałym f = 5%; przy wyborze top-k napęd
  neuronu j dostaje premię n·β·σ·(1 − u_j / max u), gdzie n = nowość z regulatora (0–1), σ = SD napędu
  w obrazie, u_j = średnia krocząca aktywności neuronu (τ = 2000 obrazów), β = 1 (ustalone z góry).
  Warunki: `rec` (premia bramkowana nowością), `rec_always` (premia zawsze, bez nowości), `rec_rand`
  (premia bramkowana nowością, ale dla losowych neuronów zamiast rzadko używanych), `fixed` (bez premii).
  Przy teście bez premii. Te same czytniki i N. Liczba aktywnych neuronów jest identyczna we wszystkich
  warunkach, więc kontrola o dopasowanej średniej nie jest potrzebna.
- Hiperparametry: η każdego czytnika strojone dla każdego N na sieci 99 (MNIST statycznie, walidacja),
  regulator (a, b) z pilotażu na sieci 99 — przed fazą 1, bez zaglądania do Split-MNIST.

**Reguła wyboru kandydatów (z fazy 1 do potwierdzenia):** komórka = sterowanie × czytnik × N. Efekt
= BWT(warunek) − BWT(kontrola): dla A2 kontrola = stałe f o tej samej średniej; dla A3 `rec` względem
każdej z trzech kontroli (`fixed`, `rec_always`, `rec_rand`). Kandydat, jeśli efekt ≥ +0.02, Wilcoxon
p < 0.01 i ≥ 9/10 dodatnich, a ACC nie spada o więcej niż 0.01 (dla A3: względem wszystkich trzech
kontroli naraz). **Raportujemy wszystkie komórki** (mapa), z liczbą przetestowanych komórek.

**Faza 2 — sieci głębokie (E3.14):** k-WTA w warstwach ukrytych MLP (2–3 warstwy, backprop), te same
warianty A2/A3 i kontrole, oraz odniesienia fine-tuning i EWC. Kryteria zapisane osobno przed fazą 2.

**Faza 3 — potwierdzenie (E3.15):** każdy kandydat na sieciach 5–9 × kolejności 0, 1 na Split-MNIST oraz
na drugim zadaniu (Split-FashionMNIST albo cechy CIFAR-10 — do ustalenia przed fazą 3), bez zmiany
hiperparametrów. Potwierdzony, jeśli efekt > 0, p < 0.05, ≥ 8/10 na obu zadaniach.

### 6o. E3.14 — sieci głębokie uczone backpropem (zapisane 2026-11-03, PRZED uruchomieniem)

**Pytanie** (argument promotora i moje wcześniejsze zastrzeżenie: dotąd sterowaliśmy tylko stałą warstwą DG):
czy sterowanie rzadkością **warstw ukrytych, które się uczą**, zmniejsza zapominanie? Skrypt `run_deep.py`:
MLP z D warstwami ukrytymi po H jednostek (ReLU + k-WTA), SGD, batch 32, jedna epoka na zadanie, Split-MNIST
class-incremental; sieci 0–4 × kolejności 0, 1. Osie: strata {`ce`, `masked` — CE tylko po klasach obecnych
w batchu, odpowiednik „bez osłabiania”} × D {1, 2, 3} × H {500, 2000, 5000} = 18 komórek. f jak w E3.12
(10% / 2.5%, f_c = 5%). lr, a, b, λ strojone na sieci 99. Warunki: A2 mod/inv z kontrolami, A3 rec z trzema
kontrolami, odniesienia: bez k-WTA (`relu`), EWC.

**Przewidywanie (z E3.5):** przy `masked` kierunek „nowość → rzadziej” zmniejsza zapominanie, przy `ce` —
„nowość → gęściej”. Wynik raportujemy jako mapę 18 komórek.

**Reguła wyboru kandydatów i potwierdzenie:** jak w sek. 6n (efekt ≥ 0.02, p < 0.01, ≥ 9/10, ACC nie spada
o więcej niż 0.01; dla A3 względem wszystkich trzech kontroli). Odniesienia EWC i `relu` — opisowo.

### 6p. Dopisek do sek. 6n: bliskie trafienie `rgate` (zapisane 2026-11-03, po obejrzeniu mapy N = 1000–5000, PRZED potwierdzeniem)

Regułę kandydatów stosujemy bez zmian. E3.12 × rgate × „nowość → rzadziej” ma +0.016…+0.019 (10/10), czyli poniżej
progu 0.02, ale to czytnik o wysokiej ACC, a kierunek zgadza się z E3.5. Włączamy go do E3.15 jako **test dodatkowy,
oznaczony jako spoza reguły** (efekt zauważony po obejrzeniu danych), z tym samym kryterium potwierdzenia.

### 6q. Poprawka do E3.15 i potwierdzenie kandydatów z E3.14 (zapisane 2026-11-04, po obejrzeniu pierwszych wyników E3.15, PRZED poniższymi przebiegami)

**Poprawka protokołu — CIFAR-10.** Sek. 6n zakładała te same hiperparametry co na MNIST. Na cechach CIFAR-10 test okazał
się nieważny: ACC 0.11–0.15 przy kodzie niosącym informację (regresja logistyczna na k-WTA 0.76, na cechach 0.86), bo η
z MNIST jest za małe (rgate statycznie: 0.10 przy η = 0.01, 0.63 przy η = 0.2). Pierwsze przebiegi raportujemy jako nierozstrzygające.
Powtórka: η z siatki rozszerzonej (rgate {0.01, 0.05, 0.2, 0.5}, rstdp {0.25, 0.5, 1, 2}) i regulator strojone **na sieci 99,
na cechach CIFAR-10, statycznie**, bez zaglądania do sieci 5–9; `results/e315_cifar10f_retuned/`. Kryterium bez zmian.
Warunek ważności: ACC przy stałym f > 0.25 (powyżej „pamięta tylko ostatnie zadanie”).

**Potwierdzenie E3.14 (sieci 5–9 × kolejności 0, 1).** Kandydaci wg reguły: `masked` × D1 × H {2000, 5000} × „nowość → rzadziej”.
Test dodatkowy, oznaczony jako spoza reguły: `masked` × D2 × H2000 × „rzadziej” (+0.134, 9/10, ale ΔACC −0.013, czyli tuż poza progiem).
Zadania: MNIST i Fashion-MNIST z hiperparametrami z MNIST bez zmian; CIFAR-10 z lr, a, b, λ strojonymi na sieci 99 na cechach CIFAR-10.
Potwierdzony: efekt > 0, p < 0.05, ≥ 8/10 na każdym ważnym zadaniu. `results/e315d_{zadanie}/`.

### 6r. E3.16 — czy korekta wyjść zastępuje sterowanie rzadkością przy CE maskowanej? (zapisane 2026-11-05, PRZED uruchomieniem)

**Nowa miara główna.** Rozbicie macierzy dokładności (2026-11-05, post hoc, wyniki_szczegolowe.md sek. 12q) pokazało, że BWT nagradza też słabsze
uczenie. Od tej pory miary główne to **`old_final`** (dokładność na zadaniach 1–4 po nauce wszystkich) i **ACC**; BWT — pomocniczo.

**Układ.** `run_deep.py --phase wa`: `masked` × D1 × H {2000, 5000}; warunki `mod`, `matched_mod`, `fixed`, `relu`, każdy bez WA i z WA (po każdym zadaniu wagi
wyjść jego klas skalowane do średniej normy wyjść klas starszych, Zhao i in. 2020); MNIST, Fashion-MNIST, cechy CIFAR-10 (hiperparametry jak w sek. 6q);
**nowe sieci 10–14** × kolejności 0, 1. `results/e316_{zadanie}/`.

**Kryteria** (osobno zadanie × H, Wilcoxon parowany, 10 przebiegów):
- **H-S1 (test poprawności):** WA podnosi `old_final` przy stałym f (`matched_mod`), p < 0.05, ≥ 8/10.
- **H-S2 (główne):** przy WA sterowanie nadal pomaga: `old_final` i ACC warunku `mod` wyższe niż `matched_mod`, oba p < 0.05, ≥ 8/10.
- **H-S3:** ACC(`mod` bez WA) > ACC(`matched_mod` z WA), p < 0.05, ≥ 8/10 — sterowanie lepsze od samej korekty.

**Werdykt na zadanie:** „sterowanie wnosi coś ponad korektę”, jeśli H-S1 i (H-S2 lub H-S3) przechodzą przy obu H; „korekta wystarcza”, jeśli H-S1 przechodzi,
a H-S2 i H-S3 nie, przy obu H; inaczej mieszane. Bez H-S1 zadanie nie rozstrzyga.

### 6s. E3.17 — inne scenariusze, przełączanie podsieci, kontrola poziomu oceny (zapisane 2026-11-05, PRZED uruchomieniem)

**Powód.** Po E3.16: w class-incremental zapominanie to głównie przechylenie wyjść, które załatwia prosta korekta. Hipoteza o DG dotyczy jednak interferencji w reprezentacji. Dwa
sygnały post hoc (obejrzane przed zapisem tego protokołu, więc **nie liczą się jako dowód**): w E3.14 przy pełnej CE i D = 3 „gęściej” podnosi dokładność w obrębie zadania (+0.09…+0.12, także z kontrolą oceny); E3.6x, R_in 0.5,
rgate: ACC +0.34 (podejrzenie: efekt poziomu oceny; mod oceniany gęsto, kontrola rzadziej).

**Układ (`run_scenarios.py`; eksploracja: MNIST, sieci 0–4 × kolejności 0, 1):**
- Scenariusze: `split_ce` (Split-MNIST, pełna CE; miara task-IL: wybór w obrębie pary), `split_masked` (CE maskowana; miara class-IL), `parity` (domain-IL: te same zadania, etykieta parzysta/nieparzysta, 2 wyjścia),
  `permuted` (domain-IL: 5 permutacji pikseli, 10 wyjść, 20 000 obrazów na zadanie).
- Sieć: D ∈ {1, 2, 3}, H = 2000, k-WTA, SGD; lr ∈ {0.03, 0.1, 0.3, 1.0}, a, b, λ strojone na sieci 99 dla każdej komórki.
- Warunki: `fixed`, `relu`, `ewc`; `mod`, `inv` z kontrolami `matched_*` **i** `matched_*_evalrest` (ta sama średnia f, ocena na poziomie spoczynkowym modulacji); `rec` z trzema kontrolami;
  **nowe:** `ctx_n` — przełączanie podsieci nowością: każdy kontekst to losowe 25% jednostek każdej warstwy ukrytej (k-WTA w ich obrębie), nowy kontekst, gdy nowość n przekracza 0.5 od dołu (co najmniej 2000 obrazów odstępu, maks. 10 kontekstów); test: kontekst o największej pewności dla każdego obrazu.
  Kontrole: `ctx_o` (przełączenia na znanych granicach zadań, test jak wyżej), `xdg` (górna granica: granice i numer zadania przy teście znane), `ctx_rand` (tyle samo przełączeń co `ctx_n`, w losowych chwilach).

**Miary główne:** `old_final` i ACC (w `split_ce` liczone w obrębie pary).

**Reguła kandydatów (komórka = scenariusz × D):** efekt `old_final` ≥ 0.02, p < 0.01, ≥ 9/10, ACC nie spada o więcej niż 0.01:
- `mod`, `inv`: względem **obu** kontroli (`matched_*`, `matched_*_evalrest`);
- `rec`: względem `fixed`, `rec_always`, `rec_rand`;
- `ctx_n`: względem `fixed` i `ctx_rand`.
Raportujemy całą mapę (12 komórek × 4 mechanizmy = 48 testów kandydatów). Oczekujemy ok. 0–1 fałszywych trafień przy tej regule; potwierdzenie obowiązkowe.

**Potwierdzenie:** nowe sieci 5–9, MNIST i Fashion-MNIST, oraz cechy CIFAR-10 po strojeniu na sieci 99; efekt > 0, p < 0.05, ≥ 8/10 w `old_final`, ACC nie spada o więcej niż 0.01, na każdym ważnym zadaniu.

**Kontrole poziomu oceny dla wcześniejszych wyników:** (a) `split_masked` D1 H {2000, 5000}, MNIST, Fashion-MNIST, CIFAR-10, sieci 10–14: `mod` względem `matched_mod_evalrest`. Jeśli przewaga znika, wynik z sek. 12q jest artefaktem poziomu oceny.
(b) E3.6x: `run_dgtask.py --eval-ctl`, g = ±1, kontrola stałego f oceniana na poziomie spoczynkowym modulacji, `results/e36x/ctl/`.

### 6t. E3.18 — potwierdzenie kandydatów E3.17 i kontrola poziomu oceny dla E3.5 (zapisane 2026-11-05, PRZED uruchomieniem)

**(a) Potwierdzenie (`run_scenarios.py`, nowe sieci 5–9 × kolejności 0, 1; MNIST i Fashion-MNIST z hiperparametrami z MNIST, cechy CIFAR-10 po strojeniu na sieci 99, `results/e318_{zadanie}/`):**
- `parity` × D1 × `ctx_n` (kandydat) oraz `parity` × D2 × `ctx_n` (test spoza reguły: względem `ctx_rand` p = 0.010, 8/10, tuż poza progiem): względem `fixed` i `ctx_rand`.
- `split_ce` × D2 × `inv` (kandydat): względem `matched_inv` i `matched_inv_evalrest`.
Potwierdzony: `old_final` efekt > 0, p < 0.05, ≥ 8/10 i ACC nie spada o więcej niż 0.01, względem każdej kontroli, na każdym zadaniu. Opisowo: `ewc`, `relu`, `ctx_o`, `xdg`.
Zastrzeżenie znane przed uruchomieniem: w E3.17 `ctx_n` wyczerpuje limit 10 kontekstów ok. 38 000 obrazów, a tylko 24% przełączeń przypada przy granicach zadań.

**(b) E3.5 × kontrola oceny (`run_dose.py --eval-ctl`, architektura domyślna, sieci 0–9 × kolejności 0, 1, `results/e35_ctl/`).** Po E3.6x (efekt zniknął po kontroli) sprawdzamy główny wynik.
Warunek `matched_evalrest`: stałe f o tej samej średniej, ocena na poziomie spoczynkowym modulacji. Miary `old_final`, ACC i BWT. Kryterium (20 przebiegów, Wilcoxon, p < 0.05, właściwy znak w ≥ 16/20):
rgate × g = +1: `mod` lepsze; R-STDP i delta × g = +1: `mod` gorsze; R-STDP i delta × g = −1: `mod` lepsze — **względem `matched_evalrest`**, w `old_final`. Zasada kierunku stoi, jeśli rgate × g = +1 i co najmniej jedna z reguł z osłabianiem przechodzą dla obu neuronów.

### 6u. E3.19 — mapa wariantów przełączania podsieci (zapisane 2026-11-05, PRZED uruchomieniem; przed wynikami potwierdzenia z sek. 6t)

**Eksploracja** (`run_ctx.py`; `parity` i `split_masked` × D {1, 2} × H2000, MNIST, sieci 0–4 × kolejności 0, 1; lr, a, b z E3.17). Warianty `ctx_n`, zmieniane po jednym względem `base` (25% jednostek, maks. 10 podsieci, odstęp 2000 obrazów, test: największa pewność, detektor: nowość n):
`frac10`, `frac50` (udział jednostek), `max5`, `max20` (limit), `gap6000` (odstęp), `ens` (test: średnia softmax po podsieciach), `loss` (detektor: skok straty, z > 3 względem średniej kroczącej), `inf` i `inf_max20`
(**detektor przez dopasowanie**: każdy batch trafia do podsieci o największej średniej pewności; nowa podsieć, gdy ta pewność < θ; θ = 10. percentyl pewności na batchach po pierwszych 1000 obrazach, sieć 99, stały kod). Odniesienia: `fixed`, `ctx_o`, `base_rand`.

**Wybór do potwierdzenia:** w każdej komórce wariant o najwyższej ACC, jeśli ACC ≥ ACC(`base`) + 0.02 i Wilcoxon p < 0.01, ≥ 9/10; raportujemy wszystkie warianty (10 wariantów × 4 komórki = 40 porównań). Wybór na maksimum jest optymistyczny, dlatego potwierdzenie
wyłącznie na **nowych sieciach 15–19**, na MNIST, Fashion-MNIST i CIFAR-10, względem `fixed`, `ctx_rand` (te same parametry) i EWC: ACC i `old_final` efekt > 0, p < 0.05, ≥ 8/10.

### 6v. E3.19c i E3.20 (zapisane 2026-11-06, PRZED uruchomieniem, po obejrzeniu E3.18 i E3.19)

**E3.19c — potwierdzenie wyboru z sek. 6u.** Reguła wskazała jeden wariant: `frac10` × `parity` × D1. Nowe sieci 15–19 × kolejności 0, 1; MNIST, Fashion-MNIST, cechy CIFAR-10. Warunki: `fixed`, `ewc`, `ctx_n`, `ctx_rand`, `ctx_o`, `xdg`, przy 10% jednostek; dla porównania `ctx_n` przy 25% (`base`) na tych samych sieciach.
Potwierdzony na zadaniu: `ctx_n` lepsze w ACC **i** `old_final` od `fixed`, `ctx_rand` i `ewc`, każde p < 0.05, ≥ 8/10. Wynik raportujemy osobno dla każdego zadania.

**E3.20 — poprawiony detektor przez dopasowanie (eksploracja).** W E3.19 `inf` miało błąd projektu: nowa podsieć jest nieuczona, więc nigdy nie wygrywa wyboru przez pewność. Wynik `inf` nie jest dowodem przeciw idei.
`inf_hold`: po otwarciu nowej podsieci batche trafiają do niej przez `min_gap` obrazów, potem wybór przez pewność. Warianty: min_gap {2000, 6000}, limit {10, 20}; komórki i sieci jak w E3.19. Wybór do potwierdzenia: ACC ≥ `base` + 0.02, p < 0.01, ≥ 9/10.
Jeśli żaden wariant nie przejdzie, porzucamy ten detektor.

### 6w. E3.21 — porównanie z replay (zapisane 2026-11-06, PRZED uruchomieniem)

**Powód.** Przegląd literatury: van de Ven i in. 2022 podają dla Split-MNIST domain-IL ER 93.75% (100 przykładów na klasę), przy „None” 60% i EWC 63%. Warunki inne niż nasze, więc potrzebne porównanie w tym samym układzie.
**Układ** (`run_scenarios.py`, `parity` × D1 × H2000, sieci 15–19 × kolejności 0, 1, pary z `results/e319c_*` po tych samych ziarnach; MNIST, Fashion-MNIST, cechy CIFAR-10; lr z E3.17, bez ponownego strojenia pod ER):
`er200`, `er1000` — ER ze zbiornikiem (reservoir, bez granic zadań) na 200 lub 1000 przykładów, sieć bez k-WTA, batch replay 32; `er1000_kwta` — to samo przy k-WTA 5%; `ctx_er` — `ctx_n` + ER 1000 (przykład wraca przez podsieć, w której był zapisany), przy 10% i 25% jednostek.
**Kryteria** (ACC i `old_final`; Wilcoxon, p < 0.05, ≥ 8/10):
- **H-R1:** `ctx_n` lepsze od `er200` i od `er1000`, osobno na każdym zadaniu. Jeśli nie: bez bufora `ctx_n` jest tańsze, ale nie konkurencyjne (raportujemy koszt pamięci obok ACC).
- **H-R2:** `ctx_er` lepsze od `er1000` (najlepszy z wariantów udziału wybierany **nie** jest: oba raportowane osobno).
Wynik H-R1 i H-R2 decyduje, czy mechanizm wnosi coś obok replay.

### 6x. E3.22 — potwierdzenie `inf_hold` w class-IL (zapisane 2026-11-06, PRZED uruchomieniem)

Reguła z sek. 6v wskazała `hold_gap6000` przy `split_masked` × D {1, 2} (ACC +0.05 i +0.12 względem `base`; `base` był tam słaby, poniżej przełączeń losowych). Potwierdzenie: nowe sieci 15–19 × kolejności 0, 1; MNIST i Fashion-MNIST z hiperparametrami z MNIST, cechy CIFAR-10 po strojeniu lr, a, b, θ na sieci 99.
Warunki: `fixed`, `ewc`, `hold_gap6000`, `hold_rand` (tyle samo przełączeń w losowych chwilach), `ctx_o`, `er1000` (bez k-WTA; bieżący batch CE maskowana, replay pełna CE). Potwierdzony na zadaniu: ACC i `old_final` wyższe od `fixed`, `hold_rand` i `ewc`, każde p < 0.05, ≥ 8/10. Względem `er1000` raportujemy osobno: czy `hold_gap6000` jest lepsze, p < 0.05, ≥ 8/10.

---

## 7. Program pod ECAI (plan_ecai.md)

### 7.0 E4.0 — środowisko i metody odniesienia (zapisane 2026-11-08, PRZED uruchomieniem na CIFAR-100)

`cl_bench.py`: cechy ResNet-18 (ImageNet), Split-CIFAR-100 (10 zadań × 10 klas i 20 × 5; stała kolejność klas, ziarno 1993), MLP 512 → 1000 (ReLU) → 100,
SGD, batch 32, 5 epok na zadanie, bufor 2000 (20 na klasę). **TinyImageNet odrzucony:** cechy z ImageNet widziały te obrazy (wyciek).
**Strojenie:** sieć 99, 10% zbioru uczącego jako walidacja; lr ∈ {0.01, 0.03, 0.1} × siatka metody (EWC λ ∈ {1e2, 1e3, 1e4}; SI c ∈ {0.1, 1, 10};
LwF α ∈ {0.5, 1, 2}; DER++ (α, β) ∈ {(0.1, 0.5), (0.5, 0.5), (0.5, 1)}); wybór po ACC na walidacji. Przebiegi: sieci 0–4, zbiór testowy.
**Test poprawności środowiska** (zanim użyjemy go w E4.1–E4.3): (1) fine-tuning ACC ≤ 1.5/T; (2) joint > każda metoda; (3) ER > fine-tuning
o ≥ 0.10; (4) BiC ≥ ER − 0.02; (5) EWC i LwF nie lepsze od ER (class-IL). Jeśli któreś nie przejdzie — szukamy błędu, zanim pójdziemy dalej.

**Wynik (2026-11-08):** 5/5 warunków spełnionych dla T10 i T20 (wyniki_szczegolowe.md sek. 13a). Środowisko dopuszczone do E4.1–E4.3.
Uwaga: ER + WA (0.30) poniżej ER (0.53). To nie jest warunek testu, ale wariant uproszczony; patrz sek. 13a.

### 7.1 E4.1 — zasada kierunku na Split-CIFAR-100 (zapisane 2026-11-09, PRZED strojeniem i przebiegami)

**Hipoteza (z E3.5 / E3.18, ustalona przed tym eksperymentem):**
- Przy czytniku bez osłabiania starych wyjść pomaga „rzadziej przy nowości” (g = +1).
- Przy czytniku z osłabianiem pomaga „gęściej przy nowości” (g = −1), a g = +1 szkodzi.

**Środowisko:** jak w E4.0 (`cl_bench.load`, cechy ResNet-18, ocena class-IL po klasach już widzianych). Skrypt: `run_e41.py`.

**Dwie rodziny modeli:**
- **local:** stały kod k-WTA. N = 5000 jednostek, każda sumuje 30 losowych cech. Jedno przejście po danych.
  - Czytniki: `rgate` (bez osłabiania) i `delta` (z osłabianiem).
  - Wersja na indeksach aktywnych jednostek, zgodna z `learning.Readout` (sprawdzone `test_sparse_equiv`, max |ΔW| < 1e-8).
- **deep:** MLP 512 → 2000 (ReLU + k-WTA) → 100. SGD, batch 32, 5 epok na zadanie.
  - Strata `masked`: CE po klasach bieżącego zadania (bez osłabiania).
  - Strata `seen`: CE po wszystkich widzianych klasach (z osłabianiem).

**Sterowanie:**
- f_spocz = 0.05·4^(g/2), f_nowość = 0.05·4^(−g/2), dawki g ∈ {−1, −0.5, +0.5, +1}.
- Regulator niepewności. a, b to 5. i 95. percentyl N̄ w pilocie przy stałym f.

**Warunki w każdym przebiegu:**
- `fixed` (f = 0.05).
- Dla każdej dawki g:
  - `ctrl_g`: ocena przy f_spocz.
  - `matched_g`: stałe f równe średniej z `ctrl_g`, ocena przy tym samym f.
  - `evalrest_g`: to samo stałe f, ale ocena przy f_spocz.
- deep dodatkowo: `relu` (bez k-WTA).

**Strojenie (sieć 99, 10% zbioru uczącego jako walidacja, T10):**
- η ∈ {0.01, 0.05, 0.2, 0.5} dla rgate, {0.01, 0.05, 0.2} dla delta; lr ∈ {0.01, 0.03, 0.1} dla deep. Wybór po ACC.
- Pilot a, b na tej samej sieci.
- T20 używa hiperparametrów z T10.
- **Warunek użyteczności czytnika:** learn ≥ 0.30 w strojeniu (szansa w zadaniu: 0.10). Czytnik poniżej progu raportujemy jako niedziałający w tej skali i nie liczymy go do testu.

**Test główny (T10, 20 przebiegów: sieci 0–9 × kolejności klas 0, 1):**
- Miara: `old_final`, `ctrl_g` względem `evalrest_g`. Wilcoxon dwustronny, p < 0.05, właściwy znak w ≥ 16/20.
- Przewidywania:
  - `rgate` i `masked` × g = +1: `ctrl` lepsze.
  - `delta` i `seen` × g = +1: `ctrl` gorsze.
  - `delta` i `seen` × g = −1: `ctrl` lepsze.
- **Zasada kierunku stoi na tej skali**, jeśli co najmniej jeden czytnik bez osłabiania przechodzi przy g = +1 **i** co najmniej jeden czytnik z osłabianiem przechodzi przy g = −1.
- **Pełna replikacja:** przechodzą wszystkie 6 przewidywań.

Hipoteza jest ustalona z góry, więc test robimy od razu na 20 przebiegach, jak w E3.18, bez osobnej eksploracji.

**Opisowo (nie wchodzą do testu):**
- ACC; to, czy zysk w `old_final` kosztuje ACC > 0.01.
- Porównanie z `matched_g`.
- Dawki ±0.5 i kierunek zależności Δ od g.
- T20 z tymi samymi kryteriami.
- Porównanie z metodami z E4.0. Uwaga: tam H = 1000 i ReLU, tu H = 2000 i k-WTA.

**Jeśli żadna część nie przejdzie:** to wynik graniczny (zasada nie przenosi się na 100 klas). Teza artykułu przesuwa się w stronę pułapek ewaluacji (plan_ecai.md).

**Wynik (2026-11-09):** zasada kierunku **nie stoi** (T10 i T20). Przechodzi tylko `masked` × g = +1 (oraz `seen` × g = +1 przy T20, z pomijalnym efektem).
Kontrole `evalrest` i `matched` dają przeciwne wnioski (wyniki_szczegolowe.md sek. 13b).

### 7.2 E4.1b — czy liczy się moment sterowania? (zapisane 2026-11-09, PRZED przebiegami; po obejrzeniu E4.1)

**Po co:** w E4.1 kontrole `evalrest` i `matched` dały przeciwne wnioski. Żadna z nich nie oddziela *momentu* zmiany f (zsynchronizowanego z nowością) od *rozkładu* poziomów f w uczeniu.

**Nowe kontrole** (`run_e41.py --phase timing`, `results/e41b/`). Liczone dla g = ±1, wszystkie oceniane przy f_spocz, jak `ctrl_g`:
- `shift_g`: przebieg f z `ctrl_g` (zapisany krok po kroku) przesunięty cyklicznie o pół zadania. Ten sam rozkład i autokorelacja, ale szczyty wypadają w środku zadań zamiast na granicach.
- `shuf_g`: ten sam przebieg f losowo permutowany. Ten sam rozkład, bez autokorelacji.
- `ctrl_g` liczymy ponownie (odtwarza E4.1 co do bitu). Zapisujemy też średnie f w pierwszych 10% kroków zadania i w pozostałych.

**Przebiegi:** 4 czytniki z E4.1, sieci 0–9 × kolejności 0, 1, T10; opisowo T20.

**Ujawnienie:** przed zapisaniem tych kryteriów widzieliśmy jeden przebieg testowy (`local delta` i `deep masked`, sieć 0, kolejność 0). Wchodzi on do zbioru 20 przebiegów. Przewidywania poniżej pochodzą z E3, nie z tego przebiegu.

**Test główny:** `old_final`, `ctrl_g` względem `shift_g`. Wilcoxon dwustronny, p < 0.05, ten sam znak w ≥ 16/20.

**Pytanie 1 — czy moment ma znaczenie?** Komórka (czytnik × g) „zależy od momentu”, jeśli test główny przechodzi w którąkolwiek stronę.

**Pytanie 2 — zasada kierunku przy czystej kontroli.** Przewidywania jak w sek. 7.1, z `shift` zamiast `evalrest`:
- `rgate` i `masked` × g = +1: `ctrl` > `shift`.
- `delta` i `seen` × g = −1: `ctrl` > `shift`.
- `delta` i `seen` × g = +1: `ctrl` < `shift`.

Zasada stoi według tej samej definicji co w 7.1. Jeśli efekt momentu ma znak przeciwny do przewidywanego, raportujemy to wprost jako wynik przeciwny do zasady.

**Opisowo:**
- `shuf`.
- Rozkład różnic na dwie części:
  - `evalrest − shift`: wpływ rozkładu f na uczenie przy tej samej ocenie;
  - `ctrl − shift`: wpływ momentu.
- ACC.
- T20.

**Wynik (2026-11-09):** formalnie „zasada stoi” (T10, T20: `rgate` × g = +1 i `seen` × g = −1); pełna replikacja nie.
Delta idzie wyraźnie przeciw przewidywaniu (g = +1: +0.065, 20/20; g = −1: −0.066, 0/20). Interpretacja w wyniki_szczegolowe.md sek. 13c.

### 7.3 E4.1c — kontrola momentu na Split-MNIST, ustawienie E3.18 (zapisane 2026-11-09, PRZED jakimkolwiek przebiegiem E4.1c)

**Po co:** E4.1b pokazało na CIFAR-100, że względem kontroli momentu delta zyskuje na „rzadziej przy nowości”, czyli przeciwnie do zasady kierunku z E3.
Zasadę z E3.5 / E3.18 ustaliliśmy wyłącznie względem `matched` i `matched_evalrest`. Sprawdzamy, czy przetrwa kontrolę momentu w swoim oryginalnym ustawieniu.

**Ustawienie (`run_dose.py --timing-ctl`, `results/e41c/`):** jak E3.18(b), architektura domyślna (N = 2000, fan-in 30), kody impulsowe izh i lif.
- Reguły: rstdp, delta, rgate.
- Sieci 0–9 × kolejności 0, 1 (20 przebiegów).
- η i regulator z hparams.json, bez zmian.

**Warunki dla g = ±1:**
- `mod`: sterowanie, ocena przy f_spocz. Powtórzone; musi odtworzyć `mod` z `results/e35_ctl/`.
- `shift`: ten sam przebieg poziomów przesunięty cyklicznie o pół średniej długości zadania.
- `shuf`: ten sam przebieg poziomów, losowo permutowany.
- Obie kontrole oceniane przy f_spocz.

**Miara:** `old_final` (średnia dokładność starych zadań po ostatnim zadaniu; główna miara od E3.16) oraz ACC.

**Test główny:** `mod` względem `shift`. Wilcoxon dwustronny, p < 0.05, właściwy znak w ≥ 16/20.

**Przewidywania zasady kierunku (jak w sek. 6t(b)):**
- rgate × g = +1: `mod` lepsze.
- rstdp i delta × g = +1: `mod` gorsze.
- rstdp i delta × g = −1: `mod` lepsze.

**Zasada stoi na Split-MNIST przy kontroli momentu,** jeśli dla obu neuronów przechodzą:
- rgate × g = +1,
- i co najmniej jedna reguła z osłabianiem przy g = −1.

**Pytanie dodatkowe (z E4.1b):** czy delta × g = +1 daje `mod` > `shift` (≥ 16/20, p < 0.05), tak jak na CIFAR-100? Jeśli tak, zasada kierunku dla delty była artefaktem wyboru kontroli także w E3.

**Opisowo:** `shuf`; porównanie `matched_evalrest` − `shift` i `matched` − `shift` (z `e35_ctl`, te same sieci) jako miara tego, ile wniosku E3.18 pochodziło z rozkładu f, a nie z momentu.

**Wynik (2026-11-09):** zasada kierunku przy kontroli momentu **nie stoi**. rgate × g = +1 i delta × g = −1 mają `mod` < `shift` (0–1/20) dla obu neuronów.
Pytanie dodatkowe: delta × g = +1 daje `mod` > `shift` (16/20, p < 0.01), ale efekt jest mały (+0.002…+0.004). Interpretacja w wyniki_szczegolowe.md sek. 13d.

## 8. Program „dekorelacja, nie rozrzedzenie” (article/PLAN_PUBLIKACJI.md sek. 3)

### 8.0 E5.0 — metody analityczne i prototypowe jako odniesienie (zapisane 2026-11-12, PRZED przebiegami)

**Ujawnienie:** widzieliśmy pilotaże z 2026-11-12 (wyniki_szczegolowe.md sek. 14; jedno ziarno, λ i η wybierane częściowo na teście). Kryteria niżej ustalamy po nich.

`run_e50.py`, cechy `cifar100f`. Metody: NCM (kosinus), SLDA, ridge na cechach, losowa ekspansja + ReLU + ridge (typu RanPAC; N = 10 000),
rzadka ekspansja + top-k + ridge (typu Fly-CL; N = 10 000, 300 wejść na jednostkę, k = 1000), rzadki kod binarny + prototypy (typu FlyModel; k = 500).
Wszystkie akumulują statystyki, więc dokładność końcowa nie zależy od kolejności zadań. λ i współczynnik kurczenia wybierane na 10% zbioru uczącego (ziarno 99);
ziarna projekcji 0–4. To tabela odniesienia, bez hipotezy. Drugi krok (osobny wpis): inne zbiory i modele cech, odtworzenie liczb z literatury.

### 8.1 E5.1 — dekorelacja uczona lokalnie i reguły trójczynnikowe (zapisane 2026-11-12, PRZED strojeniem i przebiegami)

**Model** (`run_e51.py`): warstwa y = (I + L)⁻¹x na cechach `cifar100f` (512), L symetryczne; reguła ΔL = η(yyᵀ − I) liczona na batchu 32, jedno przejście
po strumieniu zadań. Split-CIFAR-100, T = 10 (główne) i T = 20 (opisowo). 20 przebiegów: ziarna kolejności przykładów 0–9 × kolejności klas 0, 1.
**Strojenie:** ziarno 99, kolejność klas 0, 10% zbioru uczącego jako walidacja; wybór po ACC. Miary: ACC, `old_final`.
Test: Wilcoxon dwustronny, p < 0.05, właściwy znak w ≥ 16/20.

**Część A — czy lokalna dekorelacja działa (czytnik: prototypy hebbowskie akumulowane w przestrzeni wyjściowej w chwili uczenia, test kosinusowy).**
η ∈ {3e-4, 1e-3, 3e-3, 1e-2}. Warunki: `none` (NCM), `exact_all` (wybielanie kowariancją wewnątrzklasową z całych danych), `exact_task1`,
`local` (uczona cały czas), `local_task1` (plastyczność wyłączona po zadaniu 1), `global` (hamowanie nieustrukturyzowane: wszystkie pary hamują się
jednakowo, uczona jedna siła + wzmocnienie własne), `diag` (tylko normalizacja wariancji, bez hamowania między jednostkami).
- **H-D1 (bramka G1, cz. 1):** `local` − `none` ≥ 0.05 w ACC (średnia) i test przechodzi.
- **H-D2 (bramka G1, cz. 2):** `local` ≥ `exact_all` − 0.02 (średnia ACC).
- **H-D3 (liczy się struktura hamowania):** `local` > `global` i `local` > `diag`, każde o ≥ 0.02 i test przechodzi.
- **H-D4 (uczenie ciągłe dekoratora pomaga):** `local` > `local_task1`, test przechodzi.
- Opisowo: prototypy liczone w przestrzeni wejściowej i przepuszczane przez końcowy dekorelator (miara dryfu), średnia |korelacja| kanałów.

**Część B — reguła trójczynnikowa na synapsach hamujących: nowość bramkuje plastyczność kodera.**
η_t = 2η*·n_t, gdzie η* z części A, n_t ∈ [0, 1] to nowość z niepewności czytnika prototypowego (1 − różnica dwóch najwyższych prawdopodobieństw,
softmax z β = 20 po kosinusach; średnia krocząca τ = 50 obrazów; a, b = 5. i 95. percentyl z przebiegu pilotowego na ziarnie 99 przy stałym η*).
Warunki: `gate` (plastyczność przy nowości), `gate_anti` (η_t = 2η*(1 − n_t)), `gate_const` (stałe η równe średniej z `gate`),
`gate_shift` (przebieg η_t z `gate` przesunięty o pół zadania — kontrola momentu z E4.1b).
- **H-G1:** `gate` > `gate_const` **i** `gate` > `gate_shift` w ACC, oba testy przechodzą → bramkowanie nowością pomaga ponad sam budżet plastyczności i jego zmienność.
- **H-G2 (słabsza, oszczędność):** `gate` nie gorsze od `local` o więcej niż 0.005 ACC przy mniejszej sumie η_t (raportujemy stosunek budżetów).
- Oczekiwanie przed uruchomieniem: niepewne; po E4.1b–c nie zakładamy, że moment ma znaczenie. Wynik zerowy raportujemy tak samo jak dodatni.

**Część C — czy zdekorelowany kod pomaga czytnikom trójczynnikowym.** Czytniki z `learning.Readout` (n_out = 100), obraz po obrazie:
`rgate` (nagroda bramkuje wzmacnianie), `rstdp` (nagroda × ślad), oraz `delta` (nadzorowany, opisowo). Kody: `raw` (cechy) i `dec` (`local` z części A,
uczony równolegle z czytnikiem). η czytnika strojone osobno dla każdej pary czytnik × kod: rgate {0.01, 0.05, 0.2, 0.5}, rstdp {0.1, 0.25, 0.5, 1, 2}, delta {0.01, 0.05, 0.2}.
- **H-R1:** dla `rgate` i dla `rstdp`: `dec` − `raw` ≥ 0.03 w ACC i test przechodzi. Raportujemy każdy czytnik osobno.

**Bramka G1** (PLAN_PUBLIKACJI sek. 3.5) = H-D1 i H-D2. Jeśli nie przejdzie, teza „dekorelacja” odpada i wracamy do tezy metodologicznej.

**Poprawka do 8.1, część C (2026-11-12, po obejrzeniu strojenia na walidacji ziarna 99, PRZED przebiegami testowymi).**
W strojeniu optimum η czytnika wypadło na brzegu siatki dla większości par (np. rgate przy 0.5 dla obu kodów, rstdp `raw` przy 0.1, delta `raw` przy 0.01).
Porównanie kodów zależałoby wtedy od zakresu siatki. Dlatego: jeśli optimum jest na brzegu, siatkę rozszerzamy w tę stronę krokiem ×2.5
(najwyżej 4 dodatkowe wartości), aż optimum będzie wewnątrz; ta sama procedura dla obu kodów (`run_e51.py --phase tune_ext`, nadal ziarno 99 i walidacja).
Kryterium H-R1 bez zmian.
Uzupełnienie poprawki (2026-11-12, nadal przed przebiegami testowymi): po 4 rozszerzeniach optimum dla `raw` było wciąż na brzegu
(delta `raw` przy η = 0.000256, rstdp `raw` przy 0.00256), więc limit rozszerzeń podnosimy do 10. Procedura ta sama dla obu kodów.

### 8.2 E5.2 — „ucz bez hamowania, odtwarzaj z hamowaniem”: potwierdzenie i ablacja przełącznika trybu (zapisane 2026-11-12, PRZED strojeniem i przebiegami)

**Ujawnienie:** widzieliśmy pilot z 2026-11-12 (wyniki_szczegolowe.md sek. 15c): jedno ziarno, cechy i ekspansja 2000 na CIFAR-100, λ ustawione ręcznie,
batch 512; w nim wariant bez przełącznika dawał 0.07–0.08. Kryteria niżej ustalamy po tym pilocie.

**Model** (`run_e52.py`): cechy standaryzowane → opcjonalna losowa ekspansja N jednostek z ReLU → warstwa z hamowaniem zwrotnym L (start: L = 0), czytnik S.
Dla batcha (32 obrazy) pobudzenie x, odpowiedź z hamowaniem y = (I + L)⁻¹x, etykiety t (one-hot). Reguły hebbowskie: ΔL = aaᵀ/λ, ΔS = btᵀ, gdzie a, b ∈ {x, y}.
Odtwarzanie zawsze z hamowaniem: wynik = Sᵀy. Cztery warianty (sygnał dla reguły hamowania, sygnał dla czytnika):
`xx` (proponowany: obie reguły widzą pobudzenie przed hamowaniem), `xy`, `yx`, `yy`. Odniesienia: `none` (bez hamowania, Sᵀx), `ridge` (regresja grzbietowa na całym zbiorze).

**Dane:** `cifar100f` (10 zadań × 10 klas; główny) oraz `cifar10f`, `mnist`, `fashion` (5 zadań × 2 klasy; dodatkowe). Ocena class-IL po klasach widzianych.
**Przebiegi:** ziarna 0–9 (projekcja i kolejność przykładów) × kolejności klas 0, 1 = 20 na zbiór. **Strojenie:** λ ∈ {1e-2, …, 1e5} osobno dla każdego wariantu,
zbioru i N, na ziarnie 99 z 10% walidacji. Test: Wilcoxon dwustronny, p < 0.05, właściwy znak w ≥ 16/20.

- **H-E1 (dokładność równoważności):** w każdym przebiegu i dla każdego N: |ACC(`xx`) − ACC(`ridge` przy tym samym λ i tej samej projekcji)| ≤ 0.001,
  a dla tej samej projekcji ACC(`xx`) przy dwóch kolejnościach klas różni się o ≤ 0.001. Sprawdzane dla N ∈ {0, 2000, 5000, 10 000} na `cifar100f` i N ∈ {0, 2000} na pozostałych.
- **H-E2 (poziom):** na `cifar100f` przy N = 10 000 średnia ACC(`xx`) ≥ 0.67, czyli co najmniej 0.03 nad SLDA (0.639) i nad każdą metodą z buforem z E4.0 (najlepsza: BiC 0.558).
- **H-E3 (przełącznik trybu jest konieczny):** na każdym zbiorze, dla N = 0 i N = 2000: ACC(`xx`) − max(ACC(`xy`), ACC(`yx`), ACC(`yy`)) ≥ 0.05 (średnia) i test przechodzi
  względem każdego z trzech wariantów. Raportujemy osobno, którą regułę psuje brak przełącznika.
- Opisowo: `none`; ACC po każdym zadaniu; `old_final`.

**Werdykt:** teza „tryb kodowania i odtwarzania” stoi, jeśli przechodzą H-E1, H-E2 i H-E3 na `cifar100f` oraz H-E3 na co najmniej 2 z 3 zbiorów dodatkowych.

**Wynik E5.1 (2026-11-12/13):** G1 przeszła (H-D1…H-D4 przeszły, T10 i T20); H-G1 i H-G2 nie przeszły; H-R1 nie przeszła dla rgate i rstdp (delta +0.11, opisowo). wyniki_szczegolowe.md sek. 15b.
**Wynik E5.2 (2026-11-13):** CIFAR-100: H-E1, H-E2, H-E3 przeszły. Zbiory dodatkowe: H-E3 przeszła na Fashion-MNIST, nie na CIFAR-10 (przewaga 0.036–0.043) i MNIST przy N = 0 (0.028);
H-E1 nie przeszła na MNIST przy N = 0 (0.0022). **Werdykt: teza w zapisanej postaci nie przechodzi** (1 z 3 zbiorów dodatkowych). wyniki_szczegolowe.md sek. 15d.

### 8.3 E5.4 — odtwarzanie w sieci impulsowej (zapisane 2026-11-13, PRZED strojeniem i przebiegami)

**Ujawnienie:** widzieliśmy pilot `pilots/pilot_e54_spiking_feasibility.py` (2000 obrazów testowych, ziarno 0, q ∈ {0.2, 0.5}, p ∈ {0.02, 0.1}, λ ∈ {100, 1000}):
z odejmowaniem średniej sieć impulsowa dochodziła do wyniku dokładnego w ok. 1000 kroków; bez niego przy N = 2000 nie (0.13–0.51).

**Model** (`run_e54.py`): uczenie jak w wariancie `xx` z E5.2 (sumy hebbowskie na pobudzeniu przed hamowaniem, plus liczniki klas i suma pobudzeń, żeby
każda jednostka mogła odjąć własną średnią). Odtwarzanie w sieci impulsowej: każda jednostka to para neuronów integrate-and-fire (+/−);
potencjał V_i = x_i − Σ_j (I + L)_ij y_j, gdzie y_i = kwant d_i × (liczba impulsów + minus liczba impulsów −); neuron może wystrzelić, gdy |V_i| > d_i(1 + L_ii)/2,
i robi to z prawdopodobieństwem p na krok (asynchronicznie). Kwant d_i = q × typowa amplituda odpowiedzi jednostki (odchylenie standardowe z danych uczących).
Wynik = Sᵀy po T krokach. Dane `cifar100f`, pełny zbiór testowy, wynik końcowy class-IL (nie zależy od kolejności zadań — E5.2).

**Strojenie** (ziarno 99, 10% walidacji, T = 300, N = 2000): λ ∈ {10, 100, 1000} × q ∈ {0.1, 0.2, 0.5} × p ∈ {0.01, 0.02, 0.05}; wybór po ACC; te same wartości dla każdego N.
**Przebiegi:** ziarna 0–9 (projekcja i losowość impulsów); N ∈ {0, 2000}; T ∈ {100, 300, 1000}; N = 10 000 opisowo na ziarnach 0–2.
Odniesienie w każdym przebiegu: wynik dokładny przy tym samym λ.

- **H-S1 (zbieżność):** dla N = 0 i N = 2000 średnia ACC sieci impulsowej przy T = 1000 jest nie niższa niż dokładna − 0.01.
- **H-S2 (krótki czas):** przy T = 300: ACC ≥ dokładna − 0.03 oraz ≥ 0.608 (NCM + 0.05), dla obu N.
- **H-S3 (próg homeostatyczny jest potrzebny przy ekspansji):** N = 2000, T = 1000: z odejmowaniem średniej − bez ≥ 0.05, w ≥ 9/10 ziaren.
- Opisowo: liczba impulsów na obraz i na neuron; N = 10 000; wersja częstotliwościowa (Euler) przy tych samych T.

**Wynik E5.4 (2026-11-13):** H-S1, H-S2, H-S3 przeszły (N = 0 i N = 2000). Opisowo: przy N = 10 000 sieć impulsowa z tymi samymi parametrami nie dochodzi do wyniku (0.44 wobec 0.706). wyniki_szczegolowe.md sek. 15e.

### 8.4 E5.4b — skala sieci impulsowej (zapisane 2026-11-13, PRZED strojeniem i przebiegami)

**Ujawnienie:** widzieliśmy pilot `pilots/pilot_e54b_spiking_scale.py` (walidacja, 2000 obrazów, ziarno 99; przerwany przed końcem części N = 10 000):
przy p = c/ρ sieć impulsowa dochodziła do wyniku dokładnego dla N = 2000, 5000 i 10 000 (np. N = 10 000, q = 0.1, c = 2, T = 3000: 0.682 wobec 0.687), a przy stałym p = 0.05 nie.

**Reguła skalowania:** prawdopodobieństwo impulsu p = min(1, c/ρ), gdzie ρ to największa wartość własna znormalizowanej macierzy sprzężeń D^(−1/2)(I + L)D^(−1/2)
(miara tego, jak silnie jednostki hamują się nawzajem; liczona iteracją potęgową). Reszta modelu jak w sek. 8.3, z odejmowaniem średniej jednostki.

**Strojenie tylko przy N = 2000** (ziarno 99, 10% walidacji, T = 1000): c ∈ {1, 2, 4} × q ∈ {0.1, 0.3} × λ ∈ {10, 100}; wybór po ACC. Te same c, q, λ dla wszystkich N.
**Przebiegi:** `cifar100f`, pełny zbiór testowy, ziarna 0–4, N ∈ {2000, 5000, 10 000}, T ∈ {300, 1000, 3000}.

- **H-S4 (reguła przenosi się między rozmiarami):** dla każdego N średnia ACC sieci impulsowej przy T = 3000 ≥ dokładna − 0.01.
- **H-S5 (poziom):** N = 10 000, T = 3000: średnia ACC ≥ 0.69.
- Opisowo: T = 300 i 1000; impulsy na jednostkę i obraz; ρ w funkcji N.

### 8.5 E5.2b — inne zbiory i sieci cech; zgodność z literaturą (zapisane 2026-11-13, PRZED wyciągnięciem cech i przebiegami)

**Dane:** cechy z `extract_features.py` (wagi torchvision ImageNet-1k): {`cifar100`, `cub200`, `imagenet_r`} × {`resnet50`, `vit_b_16`} — 6 par.
CUB-200: oficjalny podział; ImageNet-R: losowe 80/20 (ziarno 1993). Class-IL, 10 zadań o równej liczbie klas.
**Model:** wariant `xx` z E5.2 przy N = 0 i N = 10 000; odniesienia: NCM (kosinus), `ridge` przy tym samym λ. λ strojone na 10% zbioru uczącego (ziarno 99), osobno dla pary i N.
Ziarna projekcji 0–4, kolejność klas 0 (niezależność od kolejności pokazana w E5.2). Miary: ACC końcowa oraz Ā = średnia po zadaniach z dokładności na klasach widzianych
(miara używana w pracach RanPAC i Fly-CL).

- **H-L1 (równoważność poza CIFAR-100/ResNet-18):** |ACC(`xx`) − ACC(`ridge`)| ≤ 0.001 w każdym przebiegu.
- **H-L2 (zysk nad prototypami):** na każdej z 6 par ACC(`xx`, N = 10 000) − ACC(NCM) ≥ 0.05.
- **H-L3 (zgodność z literaturą):** `cifar100` × `resnet50`, N = 10 000: Ā w przedziale 0.827 ± 0.04 (RanPAC na ResNet-50 wg tabeli w pracy Fly-CL: 82.72).
  Zastrzeżenie zapisane z góry: protokoły mogą się różnić (wersja wag, normalizacja, kolejność klas); jeśli H-L3 nie przejdzie, szukamy przyczyny, zanim użyjemy tych liczb w porównaniach.
- Opisowo: N = 0; pary z ViT względem liczb z literatury (tam ViT-B/16 uczony na ImageNet-21k, u nas ImageNet-1k — nieporównywalne wprost).

**Wynik E5.4b (2026-11-13):** H-S4 i H-S5 przeszły (strata ≤ 0.003 dla N = 2000, 5000, 10 000; N = 10 000: 0.701). wyniki_szczegolowe.md sek. 15f.
**Wynik E5.2b (2026-11-13):** H-L2 przeszła (6/6). H-L1 nie przeszła w zapisanej postaci (ImageNet-R: różnica do 0.002). H-L3 nie przeszła (Ā = 0.725);
przyczyna znaleziona po fakcie: λ wybrane po dokładności końcowej jest za małe we wczesnych zadaniach (przy λ = 100–1000 Ā = 0.81). wyniki_szczegolowe.md sek. 15g.

### 8.6 E5.2c — wybór λ dla wszystkich etapów strumienia (zapisane 2026-11-13, PRZED strojeniem i przebiegami)

**Ujawnienie:** po E5.2b sprawdziliśmy eksploracyjnie (`pilots/check_e52b_abar.py`, CIFAR-100 × ResNet-50, N = 10 000, ziarno 0, zbiór testowy), że λ = 0.01 załamuje dokładność po zadaniu 2 (0.17),
a λ = 100–1000 daje Ā = 0.806–0.812 przy tej samej ACC końcowej (0.735–0.737).

**Zmiana procedury:** λ wybieramy na walidacji (ziarno 99, 10% zbioru uczącego) po **Ā** — średniej po zadaniach z dokładności na klasach widzianych — zamiast po dokładności końcowej.
Siatka λ ∈ {1e-2, …, 1e5}. Wariant `xx`. Dane: `cifar100f` (ResNet-18; N ∈ {0, 2000, 5000, 10 000}) i sześć par z E5.2b (N ∈ {0, 10 000}). Ziarna projekcji 0–4, 10 zadań.
Miary: ACC końcowa, Ā, najniższa dokładność po którymkolwiek zadaniu. Odniesienie: NCM liczony przyrostowo (Ā i ACC).

- **H-C1 (dokładność końcowa się nie zmienia):** dla każdej pary i N: |ACC końcowa − wartość z E5.2 / E5.2b| ≤ 0.01.
- **H-C2 (zgodność z literaturą):** CIFAR-100 × ResNet-50, N = 10 000: Ā w przedziale 0.827 ± 0.04.
- **H-C3 (brak załamania):** dla każdej pary i N najniższa dokładność po którymkolwiek zadaniu ≥ ACC końcowa − 0.01.
- Opisowo: Ā obwodu względem Ā NCM na każdej parze.

### 8.7 E5.2d — dane zdarzeniowe: Spiking Heidelberg Digits (zapisane 2026-11-13, PRZED jakimkolwiek przebiegiem na tych danych)

Cechy z `extract_shd.py` (liczby impulsów w 70 grupach kanałów × 20 przedziałach po 50 ms; ustalone z góry, bez strojenia). Class-IL: 10 zadań po 2 klasy.
Procedura jak w sek. 8.6 (`run_e52c.py --name shd_counts`): wariant `xx`, N ∈ {0, 10 000}, λ wybierane po Ā na walidacji, ziarna 0–4; odniesienie NCM.
- **H-V1:** ACC końcowa `xx` przy N = 10 000 − ACC NCM ≥ 0.05.
- **H-V2:** najniższa dokładność po którymkolwiek zadaniu ≥ ACC końcowa − 0.01 (brak załamania).
- Opisowo: N = 0; Ā. Zastrzeżenie: zbiór testowy SHD zawiera też mówców spoza zbioru uczącego; liczby nie są porównywalne z sieciami uczonymi gradientowo na pełnych przebiegach czasowych.

### 8.8 E5.3 — hamowanie przez interneurony i lokalna reguła strzelania (zapisane 2026-11-13, PRZED przebiegami)

**Ujawnienie:** widzieliśmy pilot `pilots/pilot_e53_sparse_inhibition.py` (walidacja, 2000 obrazów, ziarno 99, λ = 100): przycinanie najsłabszych synaps daje ok. 0.03;
k interneuronów + jednakowe wzmocnienie własne: N = 2000, k = 200 / 500: 0.612 / 0.642 (pełne 0.640); N = 10 000, k = 500 / 1000: 0.637 / 0.674 (pełne 0.688);
hamowanie w G lokalnych grupach, N = 10 000: 0.681 / 0.656 / 0.635 dla G = 2 / 5 / 10; lokalna suma wag hamujących ≈ 1.5 ρ dla obu N.

`run_e53.py`, `cifar100f`, pełny zbiór testowy, ziarna 0–4, λ z E5.2c (wybrane po Ā) dla danego N, z odejmowaniem średniej jednostki.

**Część A — interneurony.** Hamowanie między jednostkami przechodzi przez k interneuronów (k głównych składowych macierzy L), a resztę widma zastępuje jednakowe
wzmocnienie własne wszystkich jednostek. Synaps: 2·N·k zamiast N². N ∈ {2000, 10 000}, k ∈ {N/20, N/10, N/5}. Odtwarzanie dokładne (bez impulsów).
- **H-I1:** dla obu N, przy k = N/10: ACC ≥ pełne − 0.02. Opisowo: k = N/20 i N/5; grupy lokalne (G = 2, 5, 10).

**Część B — lokalna reguła strzelania.** Zamiast globalnego ρ każda jednostka używa własnej sumy znormalizowanych wag hamujących r_i = Σ_j |A_ij| / √(A_ii A_jj):
p_i = min(1, c/r_i). Strojenie c ∈ {1, 2, 4, 8} przy N = 2000 (ziarno 99, walidacja, T = 1000, q = 0.1); test N ∈ {2000, 5000, 10 000}, T ∈ {300, 1000, 3000}.
- **H-I2:** dla każdego N przy T = 3000: ACC sieci impulsowej ≥ dokładna − 0.01.

**Wynik E5.2c (2026-11-13):** H-C2 przeszła (Ā = 0.813), H-C3 przeszła; H-C1 przeszła w 15/16 komórek (CUB-200 × ResNet-50, N = 10 000: ACC +0.015, czyli poprawa ponad próg). **E5.2d:** H-V1 (+0.26) i H-V2 przeszły. wyniki_szczegolowe.md sek. 15h.
**Wynik E5.3 (2026-11-13):** H-I2 przeszła (strata ≤ 0.005). H-I1 nie przeszła w zapisanej postaci: k = N/10 wystarcza przy N = 10 000 (strata 0.004), nie przy N = 2000 (0.035; tam potrzeba N/5). wyniki_szczegolowe.md sek. 15i.

### 8.9 E5.2e — ablacja przełącznika trybu przy λ wybieranym po Ā (zapisane 2026-11-13, PRZED strojeniem i przebiegami)

Powtórzenie E5.2 (sek. 8.2) z jedną zmianą: λ każdego wariantu (`xx`, `xy`, `yx`, `yy`) wybierane na walidacji po Ā zamiast po dokładności końcowej (`run_e52e.py`).
Dane, N ∈ {0, 2000}, 20 przebiegów na zbiór i test jak w sek. 8.2. Znamy wynik E5.2 (przewaga `xx` 0.03–0.08, zawsze 20/20).
- **H-E3′:** kryterium jak H-E3 (przewaga ACC końcowej `xx` nad najlepszym wariantem ≥ 0.05 i test względem każdego wariantu), osobno dla każdego zbioru i N.
  Werdykt jak w 8.2: `cifar100f` oraz co najmniej 2 z 3 zbiorów dodatkowych.
- Opisowo: przewaga w Ā; wybrane λ.

### 8.10 E5.5 — impulsy poza CIFAR-100: odtwarzanie bez ponownego strojenia i kodowanie na impulsach (zapisane 2026-11-13, PRZED przebiegami)

**Część A — odtwarzanie siecią impulsową na innych danych** (`run_e55.py --part recall`): `shd_counts`, `cifar100_vit_b_16`, `cub200_vit_b_16`; N = 10 000; λ z E5.2c dla danego zbioru;
lokalna reguła strzelania z **parametrami z E5.3 strojonymi na CIFAR-100 × ResNet-18 przy N = 2000** (c = 4, q = 0.1), bez ponownego strojenia. Ziarna 0–4, T ∈ {300, 1000, 3000}.
- **H-T1:** na każdym z trzech zbiorów przy T = 3000: ACC sieci impulsowej ≥ dokładna − 0.01.

**Część B — kodowanie na impulsach** (`run_e55.py --part encode`): `cifar100f` i `shd_counts`, N = 10 000. Podczas uczenia każda jednostka warstwy emituje impulsy Poissona
o częstotliwości proporcjonalnej do pobudzenia; reguły hebbowskie liczone z liczby impulsów. Skala dobrana tak, żeby średnia liczba impulsów na jednostkę i przykład wynosiła
n̄ ∈ {0.3, 1, 3, 10, 30}. Odtwarzanie dokładne, pobudzenie testowe analogowe; opisowo także testowe z impulsów. λ z E5.2c, bez ponownego strojenia. Ziarna 0–4.
- **H-P1:** przy n̄ = 10 na obu zbiorach: ACC ≥ wersja analogowa − 0.02. Oczekiwanie przed uruchomieniem: niepewne (szum Poissona dodaje wariancję własną jednostek, czyli działa jak dodatkowa regularyzacja).

### 8.11 E5.2f — cechy ViT-B/16 uczonego na ImageNet-21k; porównanie z literaturą (zapisane 2026-11-13, PRZED wyciągnięciem cech)

Wagi `timm/vit_base_patch16_224.augreg_in21k`; cechy dla `cifar100`, `cub200`, `imagenet_r` (`extract_features.py --backbone vit_b_16_in21k`); procedura E5.2c (λ po Ā, N ∈ {0, 10 000}, ziarna 0–4).
Liczby odniesienia (Ā, ViT-B/16, wg tabeli w pracy Fly-CL): CIFAR-100: RanPAC 94.21, Fly-CL 93.89; CUB-200: RanPAC 92.67, Fly-CL 93.84.
- **H-F1:** CIFAR-100: Ā przy N = 10 000 ≥ 0.90. **H-F2:** CUB-200: Ā przy N = 10 000 ≥ 0.87.
  Progi są o ok. 0.04–0.06 poniżej liczb z literatury, bo tamte metody dodają kroki, których nie mamy (RanPAC: dostrajanie sieci na pierwszym zadaniu; Fly-CL: dobór regularyzacji na każdym zadaniu, normalizacja zależna od zbioru).
  Jeśli wynik będzie niższy, raportujemy lukę i jej nie tłumaczymy bez sprawdzenia.
- Opisowo: ImageNet-R; zysk nad NCM.

**Wynik E5.2e (2026-11-14):** jak E5.2 — CIFAR-100 i Fashion-MNIST przechodzą, CIFAR-10 i MNIST (N = 0) nie; przewaga 0.03–0.08, zawsze 20/20. wyniki_szczegolowe.md sek. 15j.

**Wynik E5.5 (2026-11-14):** **H-T1 przeszła** — strata sieci impulsowej przy T = 3000: SHD 0.004, CIFAR-100 × ViT 0.001, CUB-200 × ViT 0.006 (największa w pojedynczym ziarnie 0.007; próg 0.01), bez ponownego strojenia.
**H-P1 przeszła** — kodowanie z impulsów Poissona przy n̄ = 10: strata 0.003 (SHD) i 0.005 (CIFAR-100); próg 0.02. wyniki_szczegolowe.md sek. 15k.

**Wynik E5.2f (2026-11-14):** **H-F1 przeszła** (CIFAR-100: Ā = 0.936 ≥ 0.90), **H-F2 przeszła** (CUB-200: Ā = 0.907 ≥ 0.87). Luka do literatury: 0.006 (CIFAR-100, RanPAC 0.942) i 0.02–0.03 (CUB-200). wyniki_szczegolowe.md sek. 15l.

### 8.12 E5.6 — interneurony o wagach wejściowych uczonych hebbowsko, bez rozkładu na składowe główne (zapisane 2026-11-14, PRZED przebiegami potwierdzającymi)

**Pilot widziany wcześniej** (`pilots/pilot_e56_interneurons_bound.py`, log `results/logs/pilot_e56.log`; walidacja, jedno ziarno, 2000 obrazów): przy N = 10 000 i k = 20% wariant `power_u` 0.674, składowe główne 0.680,
pełne hamowanie 0.6835; przy k = 10%: 0.670 / 0.6745; wagi losowe (`gauss`, `sparse`) gorsze o 0.005–0.01 przy 10 000 i o 0.01–0.04 przy 2000. Przy N = 2000 i k = 20%: `power` 0.620, składowe główne 0.6315, pełne 0.6395.
Wzmocnienie własne jednakowe (`_u`) i osobne dla jednostki (`_d`) nie różniły się, więc testujemy tylko jednakowe. Wariantu `power1` (niżej) w pilocie nie było.

**Procedura** (`run_e56.py`): `cifar100f`, zbiór testowy, N ∈ {2000, 10 000}, k ∈ {N/10, N/5}, ziarna 0–4, λ z E5.2c, z odejmowaniem średniej. Interneuron j ma wagi wejściowe w_j, z = Wᵀx;
hebbowsko uczone B = Σ x zᵀ i K = Σ z zᵀ; hamowanie L = B K⁻¹ Bᵀ / λ plus jednakowe wzmocnienie własne z reszty śladu. Warianty W:
`gauss` (losowe stałe), `power` (W = znormalizowane Σ x (gᵀx) po wszystkich danych — wymaga dwóch przejść), **`power1` (to samo, ale tylko z danych pierwszego zadania; potem W stałe, a B i K zbierane w jednym przejściu
przez wszystkie zadania — wersja zgodna z uczeniem ciągłym)**; odniesienie: `pca` i pełne hamowanie. Miara: końcowa ACC.
- **H-N1:** N = 10 000, k = 2000, `power1`: średnia ACC ≥ pełne hamowanie − 0.015. Oczekiwanie: niepewne (pilot dotyczył `power` z pełnych danych, strata 0.0095).
- **H-N2:** `power1` ≥ `gauss` przy k = N/10 dla obu N (średnia z ziaren i co najmniej 4/5 ziaren).
- Opisowo: `power` wobec `power1` (koszt uczenia wag wejściowych tylko na pierwszym zadaniu), luka do `pca`, N = 2000.

**Wynik E5.6 (2026-11-14):** **H-N1 przeszła** (strata 0.0125 ≤ 0.015), **H-N2 nie przeszła** (`power1` nie lepsze od `gauss`: −0.011 przy N = 2000, −0.002 przy 10 000). wyniki_szczegolowe.md sek. 15m.

### 8.13 E5.7 — impulsy od początku do końca; twierdzenie o zbieżności na ziarnach testowych (zapisane 2026-11-14, PRZED przebiegami)

**Widziane wcześniej:** E5.5 (kodowanie z impulsów przy n̄ = 10: strata 0.003–0.005; odtwarzanie impulsowe: strata 0.004–0.005 na tych zbiorach — osobno) i pilot zbieżności (sek. 8.12; N = 2000, jedno ziarno walidacyjne).
Połączenia obu części impulsowych nie uruchamiano.

**Część A — od początku do końca** (`run_e57.py --part e2e`): `cifar100f` i `shd_counts`, N = 10 000, ziarna 0–4, λ z E5.2c, bez strojenia. Uczenie z liczby impulsów Poissona (n̄ = 10), potem odtwarzanie siecią impulsową
z lokalną regułą strzelania (c, q z E5.3; skala kwantu liczona z odpowiedzi na dane uczące z impulsów), T ∈ {1000, 3000}. Pobudzenie testowe: (i) z impulsów Poissona przy n̄ = 10 — **wariant główny**; (ii) analogowe — opisowo.
- **H-Z1:** wariant główny przy T = 3000 na obu zbiorach: średnia ACC ≥ obwód analogowy z odtwarzaniem dokładnym − 0.02. Oczekiwanie: strata ok. 0.01 (suma strat z E5.5), jeśli błędy się nie wzmacniają.

**Część B — ograniczenie błędu** (`run_e57.py --part bound`): `cifar100f`, zbiór testowy (pierwsze 2000 obrazów), N ∈ {2000, 10 000}, ziarna 0–4, λ z E5.2c, k ∈ {10, 100, 300, 1000, 3000}; dynamika w pojedynczej precyzji, rozwiązanie odniesienia w podwójnej.
- **H-B1 (sprawdzenie twierdzenia i implementacji):** w każdej komórce błąd względny (norma po całej partii oraz największy po pojedynczym obrazie) ≤ ((κ−1)/(κ+1))^k, z tolerancją 1e-4 na precyzję.
- **H-B2:** N = 2000, k = 1000: ACC ≥ dokładna − 0.01 w każdym ziarnie (pilot: 0.002). N = 10 000 opisowo (κ nieznane przed przebiegiem).

**Wynik E5.7 (2026-11-14):** **H-Z1 przeszła** (strata 0.010 na obu zbiorach; próg 0.02). **H-B1 przeszła** (0 naruszeń w 50 komórkach). **H-B2 przeszła** (strata ≤ 0.002). wyniki_szczegolowe.md sek. 15n.

**Dopisek do sek. 8.6 (2026-11-15, PRZED przebiegiem) — E5.2g, uzupełnienie opisowe.** Tabela 1 artykułu podaje dla N ≥ 5000 pięć ziaren przy λ wybranym po Ā. Dla spójności z resztą tabeli (20 przebiegów = 10 ziaren × 2 kolejności, a wynik nie zależy od kolejności)
dopisujemy ziarna 5–9 dla N = 5000 i 10 000 (`run_e52g.py`), z λ z E5.2c bez ponownego wyboru. Bez hipotezy; raportujemy średnią z 10 ziaren niezależnie od wyniku.
**Wynik E5.2g (2026-11-15):** 10 ziaren: N = 5000 ACC 0.685, N = 10 000 ACC 0.703 (ziarna 0–4: 0.684 i 0.704). wyniki_szczegolowe.md sek. 15o.

### 8.14 E6.2 — neurony LIF przy odtwarzaniu i kodowaniu; błąd wag (zapisane 2026-12-18, PRZED przebiegami na zbiorze testowym)

**Widziane wcześniej** (walidacja, cifar100f, jedno ziarno; wyniki_szczegolowe.md sek. 16): LIF a = 1e-3, opóźnienie 1 krok, N = 10 000: 0.661 wobec 0.684. Pilot kontrolny `pilot_e63_robust.py` **obalił** pomysł, że odporność na błąd wag to zasługa impulsów:
liniowa dynamika przerwana po 300 krokach i dokładne rozwiązanie z dodatkową przekątną są tak samo odporne, a gotowy klasyfikator W prawie nic nie traci. Nie będzie to teza artykułu.

**Przebieg** (`run_e62.py`): `cifar100f`, `shd_counts`, zbiór testowy, N = 10 000, ziarna 0–4, λ z E5.2c, c = 4, q = 0.1, T = 3000, bez strojenia. Odtwarzanie: przeciek 1e-3 na krok, hamowanie od innych jednostek opóźnione o 1 krok, odczyt = średnia z drugiej połowy okna.
Kodowanie LIF: stały prąd ∝ pobudzeniu, τ 20 ms, refrakcja 2 ms, okno 100 ms, losowa faza początkowa, wzmocnienie ustawione na średnio 10 impulsów (wzór zamknięty dla stałego prądu). Tak samo dla danych testowych.
- **H-L1:** odtwarzanie LIF z pobudzeniem analogowym: średnia strata do dokładnego ≤ 0.03 na obu zbiorach.
- **H-L2:** LIF w kodowaniu i odtwarzaniu: średnia strata do analogowego dokładnego ≤ 0.05 na obu zbiorach.
- **H-L3:** przy błędzie zapisanego stanu (szum mnożny 10%; 8 bitów) liniowe odtwarzanie przerwane po 300 krokach z zaburzonej macierzy A jest lepsze niż zaburzona zapisana odwrotność (RLS) w ≥ 4/5 ziaren, na obu zbiorach.
  Opisowo: dokładne, dokładne + przekątna 100, sieć LIF, zaburzony klasyfikator W.

**Wynik E6.2 (2026-12-19):** **H-L1, H-L2, H-L3 przechodzą.** Strata odtwarzania LIF 0.023 (CIFAR-100) i 0.030 (SHD, tuż przy progu 0.03: 0.0297); całość LIF 0.038 i 0.041 (próg 0.05); H-L3 5/5 ziaren w każdej komórce. wyniki_szczegolowe.md sek. 17.

### 8.15 E6.2b — dwie kontrole do E6.2 (zapisane 2026-12-19, PRZED przebiegiem, PO wynikach E6.2; powód: ocena repozytorium, sek. 7.3)

1. **Nierówna kwantyzacja.** W E6.2 macierz A miała przekątną zapisaną osobno, a odwrotność R (RLS) kwantyzowano jedną skalą razem z przekątną. To mogło zaniżyć wynik R przy 8 bitach. Teraz obie macierze tak samo: (a) przekątna osobno, (b) przekątna osobno i skala osobna dla każdego wiersza.
   **H-L3b:** przy 8 bitach liniowe odtwarzanie (300 kroków) z A lepsze niż z R w ≥ 4/5 ziaren na obu zbiorach, w obu wariantach. Jeśli nie — zdanie o 8 bitach ograniczamy albo usuwamy (wynik dla szumu 10% zostaje).
2. **Skala kwantu z dokładnej odwrotności.** We wszystkich dotychczasowych przebiegach impulsowych (E5.4–E6.2) kwant d_i = q·σ_i, a σ_i liczono z dokładnego rozwiązania A⁻¹x na 5000 próbek uczących. To wielkość nielokalna. Teraz σ_i = k · std(x_i)/A_ii (tylko własne pobudzenie i własna waga);
   k ∈ {0.5, 1, 2, 4, 8} wybrane na walidacji cifar100f (ziarno 99), bez strojenia na SHD.
   **H-L4:** LIF (jak H-L1) z lokalnym kwantem traci ≤ 0.02 do LIF z kwantem z dokładnego rozwiązania na obu zbiorach. Jeśli nie — artykuł mówi wprost, że skala kwantu wymaga kalibracji dokładnym rozwiązaniem.

### 8.16 E6.8 — obwód wobec metod uczonych lokalnie (zapisane 2026-12-19, PRZED strojeniem i przebiegami)

Dotąd porównywaliśmy się z metodami analitycznymi (to samo rozwiązanie) i gradientowymi na małej sieci. Brakuje właściwej grupy odniesienia: reguły **lokalne** (zmiana wagi zależy od aktywności przed/po i sygnału danej jednostki klasy), jedno przejście, bez bufora, te same cechy i ta sama ekspansja.
- **Metody** (`run_e67_local.py`): prototypy (1 i 5 na klasę), reguła delta i softmax + entropia krzyżowa, obie na wszystkich widzianych klasach albo tylko na klasach bieżącego zadania (maska — najmocniejsza prosta obrona przed zapominaniem). Każda bez ekspansji i z N = 10 000; odjęta średnia bieżąca; batch 32.
  Krok uczenia strojony osobno dla każdego zbioru, N i metody po Ā na walidacji (ziarno 99, siatka 6 wartości).
- **Zbiory:** cifar100f, cifar100 × ViT IN-21k, cub200 × ViT IN-21k, imagenet_r × ViT IN-21k, shd_counts; 10 zadań, ziarna 0–4 (ziarno = projekcja, kolejność klas i kolejność próbek).
- Wynik obwodu: z E5.2c (N = 10 000, bez nowych przebiegów; nie zależy od kolejności).
- **H-B1:** na każdym zbiorze ACC końcowa obwodu ≥ najlepsza metoda lokalna (po wszystkich wariantach i obu N) **+ 0.03**. Oczekiwanie: na CUB-200 z cechami IN-21k niepewne (prototypy 0.865, obwód 0.885).
- Zastrzeżenie do tekstu: wersja LIF obwodu traci ok. 0.04 (E6.2), więc porównujemy też z nią tam, gdzie ją mamy (cifar100f, shd_counts).

**Wynik E6.2b (2026-12-19):** **H-L3b nie przechodzi: 0/5 na obu zbiorach, w obu wariantach** (CIFAR-100: obwód 0.673, RLS 0.689 / 0.701; SHD: 0.812, 0.835 / 0.839; CIFAR-100 bez ziarna 4 przy zapisie tej notatki). Zdanie o 8 bitach usuwamy; H-L3 w części 8-bitowej było artefaktem. **H-L4 przechodzi:** w pełni lokalny kwant traci 0.004 (CIFAR-100) i 0.001 (SHD).

**Poprawka 8.16 (2026-12-19, przed przebiegami testowymi; widziana tylko walidacja SHD bez ekspansji):** skrypt padał na typie danych; maski miały najlepszy krok na brzegu siatki, więc siatki rozszerzone (delta do 1.8, granica stabilności; softmax do 100). Kryterium bez zmian.

### 8.17 E6.7 — przyspieszone odtwarzanie (zapisane 2026-12-19, PRZED przebiegami na zbiorach testowych)

**Dynamika:** z_{k+1} = z_k + ω(x − A h_k) + β(z_k − z_{k−1}), h = stan przekazywany sąsiadom; ω = 4/(1+√μ₁)², β = ((√μ₁−1)/(√μ₁+1))². Dolna granica widma 1 wynika z A = I + L, L ⪰ 0; μ₁ = 1.05 × iteracja potęgowa (20 kroków). Każda jednostka potrzebuje jednej dodatkowej zmiennej lokalnej (poprzedni stan).
Impulsy stopniowane: jednostka wysyła całkowitą wielokrotność kwantu 0.01·std(x_i)/A_ii, gdy jej stan odbiegł od ostatnio wysłanego o więcej niż pół kwantu. Odczyt: średnia z ostatniej 1/3 kroków.

**Twierdzenie (h = z):** ‖z_k − y*‖ ≤ (2k+1) ρ^k ‖y*‖, ρ = √β = (√μ₁−1)/(√μ₁+1), dla z₀ = z₋₁ = 0. *Dowód:* dla wartości własnej μ ∈ [1, μ₁] błąd spełnia e_{k+1} = (1+β−ωμ)e_k − βe_{k−1}, e₀ = e₋₁. Z ω = (1+ρ)²/μ₁ = (1−ρ)² mamy |1+β−ωμ| ≤ 2ρ, więc
e_k = ρ^k [U_k(c) − ρU_{k−1}(c)] e₀, c = (1+β−ωμ)/(2ρ) ∈ [−1, 1], U — wielomiany Czebyszewa drugiego rodzaju, |U_k(c)| ≤ k+1. Stąd |e_k| ≤ ρ^k(2k+1)|e₀|. Liczba kroków rośnie jak √μ₁ (zwykła dynamika: jak μ₁).

**Widziane wcześniej** (walidacja cifar100f, ziarno 99, `pilot_e67*.py`): N = 10 000, 100 kroków: bezwładność 0.683, stopniowane q = 0.01 (ok. 6 bitów) 0.683, zwykła 0.641 (stan) przy dokładnym 0.6835; 30 kroków: 0.671–0.676. Impulsy ±1 z bezwładnością **nie działają** (dokładność bliska zeru); q ≥ 0.1 też nie.
Przy szumie wag 10% bezwładność z dolną granicą 1 załamuje się po ok. 100 krokach (pomaga silniejsze tłumienie albo mniej kroków) — podajemy jako ograniczenie.

**Przebieg** (`run_e67.py`): 5 zbiorów (cifar100f, trzy × ViT IN-21k, shd_counts), N = 10 000, ziarna 0–4, T ∈ {30, 50, 100}, bez strojenia.
- **H-A1:** impulsy stopniowane, T = 100: średnia strata do dokładnego ≤ 0.005 na każdym zbiorze.
- **H-A2:** ograniczenie z twierdzenia zachodzi w każdym kroku 1–200 i oszacowane μ₁ ≥ prawdziwe, w każdym przebiegu.
- **H-A3:** wymiana ciągła, T = 30: średnia strata ≤ 0.02 na każdym zbiorze.
- Opisowo: zwykła dynamika przy tych samych T, liczba zdarzeń, bity.

### 8.18 E6.7h — ciaśniejsze twierdzenie: mniejszy pierwszy krok (zapisane 2026-12-19, PO wyniku E6.7 na cifar100f, PRZED tym przebiegiem)

Ograniczenie z 8.17 jest prawdziwe, ale przy k = 100 wynosi ok. 25, czyli nic nie mówi (zmierzony błąd 0.10). Zmiana: pierwszy krok mnożony przez 1/(1+β), reszta bez zmian.
**Twierdzenie (wersja do artykułu):** ‖z_k − y*‖ ≤ ρ^k (1 + k(1−ρ²)/(1+ρ²)) ‖y*‖. *Dowód:* jak w 8.17, ale e₁ = (1 − ωμ/(1+β))e₀ = (2ρc/(1+ρ²))e₀, więc e_k = ρ^k[(1−b)T_k(c) + b·U_k(c)]e₀ z b = (1−ρ²)/(1+ρ²); |T_k| ≤ 1, |U_k| ≤ k+1. (Wynik klasyczny dla stacjonarnej iteracji drugiego rzędu; nasz wkład to odczytanie go w obwodzie i dolna granica 1 bez pomiaru.)
Ten wariant jest w artykule **główny** niezależnie od wyniku; E6.7 w dodatku. Zbiory, ziarna i T bez zmian (`run_e67.py --first`, `results/e67h/`). **H-A1, H-A2 (z nowym ograniczeniem), H-A3 bez zmian progów.**

**Wynik E6.7 (2026-12-19):** **H-A1 i H-A2 przechodzą na 5/5 zbiorów; H-A3 nie przechodzi** (SHD, T = 30: strata 0.021 > 0.02; pozostałe przechodzą). wyniki_szczegolowe.md sek. 18.

**Wynik E6.7h (2026-12-20):** jak E6.7: **H-A1 i H-A2 przechodzą na 5/5 zbiorów** (T = 100: strata ≤ 0.001; 0 naruszeń; ograniczenie w kroku 100: 0.39 / 0.17 / 0.002 / 0.10 / 0.21 przy błędzie 0.10 / 0.04 / 0.0015 / 0.02 / 0.17), **H-A3 nie przechodzi** (SHD, T = 30: 0.022 > 0.02).
**Wynik E6.8 (2026-12-20):** **H-B1 nie przechodzi** (3/5 zbiorów): przewaga obwodu nad najlepszą z 12 wersji lokalnych +0.114 (CIFAR-100), +0.209 (SHD), +0.057 (ImageNet-R), ale +0.029 (CIFAR-100 × ViT) i +0.020 (CUB-200 × ViT) przy progu 0.03. Obwód jest najlepszy na każdym zbiorze. wyniki_szczegolowe.md sek. 19.

### 8.19 E6.9 — szum wag hamujących a przyspieszone odtwarzanie (zapisane 2026-12-20, PRZED przebiegiem)

Draft opiera zdanie o wrażliwości na szum na jednym ziarnie walidacyjnym. Przebieg (`run_e69_noise.py`): pięć zbiorów z E6.7, N = 10 000, ziarna 0–4, zbiór testowy; szum mnożny, niezależny dla każdej synapsy pozaprzekątnej i przekątnej L (σ ∈ {0, 0.02, 0.05, 0.1}),
dolna granica widma μ₀ ∈ {1, 10, 100}: ω = 4/(√μ+√μ₀)², β = ((√μ−√μ₀)/(√μ+√μ₀))², pierwszy krok ω/(1+β); impulsy stopniowane jak w E6.7h; T ∈ {30, 50, 100, 200}; μ z iteracji potęgowej na zaszumionej macierzy.
**Widziane:** pilot `pilot_e67_accel.py` (walidacja CIFAR-100, szum 10%): μ₀ = 10: 0.668 / 0.443 / 0.012 po 30 / 100 / 200 krokach; μ₀ = 100: 0.647 / 0.668 / 0.600.
- **H-N1:** przy szumie 10% **stałe** ustawienie μ₀ = 100, T = 50 (jedno dla wszystkich zbiorów) traci średnio ≤ 0.04 do rozwiązania dokładnego bez szumu na każdym z pięciu zbiorów.
- Opisowo: cała siatka; przy jakim szumie działa ustawienie podstawowe (μ₀ = 1, T = 100). Jeśli H-N1 nie przejdzie, artykuł mówi, że metoda wymaga dokładnych wag.
- **Wynik (2026-12-20): H-N1 nie przechodzi** (SHD 0.042 przy progu 0.04). Szczegóły: wyniki_szczegolowe.md sek. 20.
