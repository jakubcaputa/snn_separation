# P8 — tabela testów modelu DG (artykuł PLOS CB, S1 Table)

*Zebrane 2026-12-09 z `STATUS.md` sek. 3 i `experiments/calib_exvivo/README.md`. Do przeniesienia do `plos_cb_draft.tex` (S1 Table) po wynikach P1 i P3.*

Zasada: osobno testy z kryterium zapisanym **przed** przebiegiem i analizy eksploracyjne. Wynik podajemy także wtedy, gdy test był nieważny albo nie przeszedł.
Gdzie dokumentacja nie mówi jednoznacznie, kiedy zapisano kryterium, test trafia do części eksploracyjnej (nie dopisujemy rejestracji wstecz).

## A. Testy z kryterium zapisanym przed przebiegiem

| test | pytanie | kryterium (skrót) | gdzie zapisane | wynik | uwagi |
|---|---|---|---|---|---|
| **E1″** szerszy sweep, wyrównana aktywność | czy hamowanie fazowe zmienia separację przy innym R_in, z aktywnymi MC albo w czasie? | nachylenie względem W_FS_GC istotne po Bonferronim (40 testów, p < 1.25·10⁻³) **i** potwierdzone tym samym znakiem w sąsiednim R_in | `prereg_test` w `run_matched_activity.py`; STATUS sek. 3.4 | **brak zależności** (2 istotne komórki, niesąsiednie) | próg `sep_t` (powtarzalność ≥ 0.05) dodany po pilocie, przed głównym przebiegiem |
| **E1‴** zapłon sieci, test potwierdzający | czy aktywne MC + słabe hamowanie fazowe dają zapłon, na nowych seedach? | R1b (główne): więcej zapłonów przy W = 0 niż W = 2 dla λ = 1 i 1.5; R1a, R2, R3, R4 | `PREREG_RUNAWAY` w `run_runaway_confirm.py`; STATUS sek. 3.4 | **R1b nie przeszło** (λ = 1: 2/20 vs 0/20, p = 0.24); R2 ✓, R3 ✓ (trywialnie), R1a ✗, R4 ✗ | poprawka (częstość zapłonu jako wynik główny) po pilocie, przed przebiegiem; wynik zapłonu w SI jako eksploracyjny |
| **E1x** reżim skrawka, separacja czasowa, wyrównana częstotliwość | czy wynik E1′ przenosi się do modelu skrawka (miara Madara)? | jak E1″: 18 testów, Bonferroni, potwierdzenie w sąsiednim R_in; równoważność ±0.10 | `calib_exvivo/README.md` (2026-11-01) | **zależność** (10/18 komórek) — przez rzetelność R_w („separacja przez szum”) | |
| **E1xs** reżim skrawka, separacja przestrzenna | to samo, separacja przestrzenna | jak E1x | `calib_exvivo/README.md` (2026-11-07) | **nieważny** — FS milkną (0 Hz), hamowanie fazowe nie działa | wada projektu, nie wynik zerowy |
| **E1xs2** poprawka E1xs | jak E1xs, napęd FS przeskalowany | jak E1x; warunek ważności FS ≥ 5 Hz | `calib_exvivo/README.md` (2026-11-08) | **brak zależności, nierozstrzygające** (FS 9.8 Hz, ważny) | zakłócone przez odsetek aktywnych → P3 |
| **Przewidywanie gabazyny** | co model przewiduje dla eksperymentu Oli i Kingi? | kierunki: FR rośnie, R_w rośnie, R_b rośnie, separacja R_in − R_b maleje; wielkości opisowo | `PREDICTION_gabazine.md`, commit `75ccd60` (2026-10-27) | **czeka na dane** | |
| **P2** identyfikowalność bloku tonicznego | czy dane wymagają, by gabazyna obniżała hamowanie toniczne? | H-T1: blok toniczny > 0 w ≥ 95% losowań bootstrapu; H-T2: tylko fazowy (do 71%) nie osiąga ×1.43 | `calib_exvivo/README.md` (2026-12-10) | **oba nie przechodzą** (89%; tylko fazowy 71% daje ×1.59) — dane nie rozstrzygają | część A (strata bez członu FS) policzona i ujawniona przed zapisaniem kryteriów |
| **P1** walidacja na 110 GC Madara | czy model bez ponownego dopasowania odtwarza zależność od wejścia? | H-V1 Spearman R_b ≥ 0.7; H-V2/V3 \|Δ\| ≤ 0.10 w ≥ 2/3 protokołów; H-V4 znak separacji | `calib_exvivo/README.md` (2026-12-09) | **częściowo**: V1 ✓ (ρ = 0.79), V4 ✓ (9/9), V2 ✗ (6/10), V3 ✗ (3/10) | dwie poprawki odczytu danych; pierwszy przebieg analizy (na błędnym przypisaniu plików) widziany i ujawniony |
| **P3a** reżim skrawka, wyrównany odsetek aktywnych | czy przy stałym odsetku aktywnych hamowanie fazowe zmienia separację przestrzenną? | jak E1x; ważność: FS ≥ 5 Hz, ≥ 80% trafionych | `calib_exvivo/README.md` (2026-12-09) | **brak zależności, nierozstrzygające** (ważny: FS 9.8 Hz, 225/225; 0/18 istotnych; równoważność ±0.10 w 16/18) | efekt z E1xs2 znika po wyrównaniu odsetka |
| **P3b** odsetek i częstotliwość jednocześnie | to samo przy obu wyrównaniach | 6 testów; < 60% trafionych → niewykonalne | `calib_exvivo/README.md` (2026-12-09) | **brak zależności, nierozstrzygające** (59/75 trafionych; 0/6 istotnych) | drugorzędne |

| **P3c** P3a i E1xs2 przy 2000 GC | jak P3a / E1xs2 | jak E1x, 18 testów | `calib_exvivo/README.md` (2026-12-19) | **zależność**: wyrównana częstotliwość 12/18, odsetek 2/18 (obie ujemne) | zastępuje wynik 200 GC jako główny |
| **P4b / P4c** miary informacyjne, dwa bodźce | czy informacja potwierdza „separację przez szum”? | H-B1 (1.5 Hz: indeks rośnie, I maleje), H-B2 (6 Hz: I rośnie), H-B3 (tasowanie), H-B4 (P4c: większy spadek R_w) | `calib_exvivo/README.md` (2026-12-18, 12-19) | H-B1 ✗, H-B2 ✗, H-B3 ✓ (oba bodźce), H-B4 ✓ (5/5) | pierwsze przebiegi P4 nieważne (niewyrównana częstotliwość) |
| **P5 / P6** 2000 GC; neuron LIF | czy wyniki zależą od skali i neuronu? | H-S1 brak efektu ±0.10; H-S2 null-e; H-S3 przez szum | `calib_exvivo/README.md` (2026-12-18) | H-S1 ✗ (2000 GC: efekt −0.10…−0.18; LIF nierozstrzygnięte), H-S2 ✓, H-S3 ✓ | zmienia główny wniosek |
| **P5b** przyczyna efektu skali | czy znika przy równym hamowaniu? | H-M1: mniej niż połowa efektu | `calib_exvivo/README.md` (2026-12-19) | ✓ (−0.02 wobec −0.18) | |

*Wersja angielska tej tabeli jest w `plos_cb_draft.tex` (S1 Table), przeniesiona 2026-12-20.*

## B. Analizy eksploracyjne (kryterium nieudokumentowane jako zapisane przed przebiegiem)

| analiza | wynik | uwagi |
|---|---|---|
| **E1** mapa reżimów (H1: optimum separacji przy pośredniej aktywności) | H1 obalona: maksimum jedzie za progiem odrzucania cichych punktów | pierwsza wersja testu krańca dawała **fałszywe** potwierdzenie H1 (błąd w kodzie, przed 2026-09-21); zastąpiona testem kształtu po fakcie |
| **E1′** wyrównana aktywność (tło ciągłe) | brak efektu hamowania fazowego: nachylenie −0.003, p = 0.60 | najmniejsze p (0.03) nie przechodzi korekty na 6 porównań — korekta opisana, ale moment zapisania kryterium nieudokumentowany |
| **Null-e** (permutacyjny, k-WTA) | oba zawodzą w przeciwne strony; nadwyżka nad permutacyjnym = −r_out | odczyt z 2026-10-06 („obwód gorszy niż null”) wycofany |
| **E2** atrybucja Shapleya | zdominowana przez aktywność (r = −0.97) | „przeżywa kontrolę nullem” wycofane — test pusty z konstrukcji |
| **1A** odczyt liniowy | DG 0.885 vs surowe 0.940 | |
| **Kalibracja v1–v4** | kontrola zgodna; gabazyna tylko z blokiem tonicznym | dopasowanie, nie test |
| **5 vs 10 powtórzeń** | mediany różnią się ≤ 0.03 | pytanie prof. Błasiak |

## Do sprawdzenia przed wysłaniem

- E1′ i E1: sprawdzone 2026-12-09 — historia gita nie rozstrzyga (kod i wyniki trafiały do tych samych commitów: 2026-09-14, 09-28, 10-07; pierwszy commit z `prereg` w `e1_regime_map/` to 2026-10-07, czyli E1″). **Zostają w części B.**
- Liczby z części B pochodzą z `STATUS.md`; przy przenoszeniu do S1 Table sprawdzić z plikami wyników.
