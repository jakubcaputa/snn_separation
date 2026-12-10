# Przewidywanie dla gabazyny — wariant B (liczone 2026-12-10, przed kontaktem z danymi Oli i Kingi)

Powód: P2 (README, „Wynik P2”) pokazało, że dane z 7 par nie rozstrzygają między dwoma modelami działania gabazyny:
- **A** (zarejestrowany 2026-10-27, `PREDICTION_gabazine.md`, commit `75ccd60`): −30% hamowania fazowego FS→GC i −30% tonicznego;
- **B** (nowy): −71% hamowania fazowego, toniczne bez zmian (jak dla 200 nM u Stell i Mody 2002).
Ten sam punkt kontroli (τ_IPSC 8 ms, K_sd 2.5, W_FS_GC 2), 3 sieci, mediany po komórkach, bin 10 ms.

| R_in, 5 powtórzeń | wariant | ×FR | R_w kontrola → gabazyna | R_b kontrola → gabazyna | separacja R_in − R_b |
|---|---|---|---|---|---|
| 0.5 | A | ×1.89 | 0.45 → 0.69 | 0.18 → 0.29 | 0.30 → 0.20 |
| 0.5 | B | ×1.67 | 0.45 → 0.60 | 0.18 → 0.26 | 0.30 → 0.23 |
| 0.75 | A | ×1.82 | 0.42 → 0.75 | 0.32 → 0.57 | 0.44 → 0.19 |
| 0.75 | B | ×1.62 | 0.42 → 0.61 | 0.32 → 0.47 | 0.44 → 0.29 |
| 0.95 | A | ×1.87 | 0.41 → 0.76 | 0.37 → 0.71 | 0.58 → 0.24 |
| 0.95 | B | ×1.69 | 0.41 → 0.66 | 0.37 → 0.61 | 0.58 → 0.34 |

**Co rozróżnia warianty:** oba przewidują wzrost częstotliwości i gorszą separację. Różnią się wielkością: B daje mniejszy wzrost rzetelności R_w i podobieństwa R_b
(R_in 0.75: R_w → 0.61 wobec 0.75; R_b → 0.47 wobec 0.57) i mniejszy spadek separacji. Dla porównania dane Madara (100 nM, n = 7): R_w 0.49 → 0.80, R_b 0.29 → 0.55 — bliżej wariantu A.
Pomiar prądu tonicznego albo odsetka zablokowanych IPSC przy użytym stężeniu rozstrzygnąłby to bezpośrednio.
