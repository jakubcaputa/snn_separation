# Draft maila do prof. Anny Błasiak — 2026-11-01

*Odpowiedź na jej mail z 2026-10-22. ⚠️ DRAFT — do przeczytania przed wysłaniem.*
*Pod podpisem: notatki dla mnie (nie wysyłać) — skąd każda liczba.*
*Załącznik: `experiments/calib_exvivo/PREDICTION_gabazine.md` (albo PDF z niego).*

---

**Temat:** Model DG skalibrowany do skrawka — przewidywanie dla eksperymentu z gabazyną

Pani Profesor,

dziękuję za odpowiedź z 22 października — zmieniła kierunek prac. Krótko, co z niej wyszło,
i prośba związana z eksperymentem Oli i Kingi.

**Co zrobiliśmy.** Zgodnie z Pani sugestią model jest teraz kalibrowany do skrawka: wejściem są
salwy z protokołów stymulacji Madara, a odpowiedzi oceniamy tymi samymi miarami co w jego pracy
(R_w — rzetelność odpowiedzi na powtórzenia, R_b — podobieństwo odpowiedzi na różne pociągi).
Model odtwarza warunek kontrolny we wszystkich miarach (GC ok. 3 Hz, R_w 0.41 vs 0.49 w danych,
R_b 0.30 vs 0.29, FS ok. 10 Hz, FS odpalają przed GC).

**Najciekawsze: gabazyna.** Efekt gabazyny (×1.6 częstotliwości GC, wzrost R_w i R_b) model
odtwarza tylko wtedy, gdy gabazyna obniża **także hamowanie toniczne** (o ok. 30%). Gdy blokuje
wyłącznie hamowanie fazowe, efekt nigdzie nie przekracza ×1.4. To wprost potwierdza Pani uwagę,
że w modelu hamowanie toniczne ma za dużą wagę względem fazowego — albo w skrawku 100 nM
gabazyny obniża też prąd toniczny.

**Przewidywanie.** Zanim Ola i Kinga przeanalizują swoje dane, chcielibyśmy, żeby model
przewidział wynik — dlatego zapisaliśmy przewidywanie 27 października, z datą w repozytorium:
https://github.com/jakubcaputa/snn_separation/blob/75ccd60/experiments/calib_exvivo/PREDICTION_gabazine.md
(załączam też plik). Dla R_in = 0.75 i 5 powtórzeń model przewiduje: częstotliwość GC ×1.8,
R_w 0.42 → 0.75, R_b 0.32 → 0.57, czyli gorszą separację po gabazynie. Burstów model nie
generuje, więc dla nich przewidywania nie ma.

**Pytania:**

1. **Gabazyna a prąd toniczny.** Czy 100 nM gabazyny w Państwa skrawkach obniża także
   hamowanie toniczne komórek ziarnistych? (Według Stell & Mody 2002 niskie stężenia je
   oszczędzają — wtedy problem leży w proporcjach w modelu.)
2. **Protokół Oli i Kingi.** Ile powtórzeń każdego pociągu, jakie R_in, jakie stężenie
   gabazyny i czy te same pociągi 10 Hz co u Madara? Od tego zależy, którą tabelę
   przewidywania porównać.
3. **Mossy cells → komórki ziarniste** (pytanie z września, wciąż otwarte). Czy jest liczba,
   na której można oprzeć siłę tej drogi (amplituda EPSP, liczba kontaktów, częstotliwość MC)?
   Od niej zależy, czy „zapłon” sieci w modelu jest realistyczny.
4. **Bursty.** Czy wzrost burstów po gabazynie jest dla Państwa istotną częścią wyniku? Jeśli
   tak, zmienimy model neuronu.
5. Drobne: τ_m ≈ 3 ms z adnotacji w danych Madara vs 10–50 ms — kwestia definicji?

I informacyjnie: piszemy artykuł o modelu i narzędziu, w którym kalibracja do skrawka
i to przewidywanie są osobną sekcją. Jeśli dane Oli i Kingi na to pozwolą, chętnie
zaproponowałbym współpracę przy tej części.

Z wyrazami szacunku,
Jakub Caputa

---
---

## Notatki dla mnie — nie wysyłać

- Kontrola, model vs dane: `experiments/calib_exvivo/README.md` („Stan w skrócie”); model = najlepszy
  punkt siatki v4 (`results/grid_v4_all.json`, `[0]`): GC 2.99 Hz, R_w 0.408, R_b 0.303, FS 9.6 Hz,
  latencje FS 5.9 / GC 7.3 ms. Dane: 7 GC przed gabazyną, R_in 0.76, bin 10 ms, 10 powtórzeń —
  R_w 0.49, R_b 0.29 (`results/madar_targets.md`).
- Gabazyna: dane ×1.6 (mediana ilorazów parami; zakres 1.3–11), model ×1.77 [1.36–2.76]; tylko blok
  fazowy: maks. ×1.41 w siatce v4, najlepsze dopasowanie ×1.12 (`grid_v4_all.json`, `gabazine_tonic == 0`).
  Figura: `article/figures/fig7-slice.png`.
- Przewidywanie: `PREDICTION_gabazine.md`, commit `75ccd60` z 2026-10-27 19:33 (wypchnięty; repo
  publiczne — sprawdzone 2026-11-01, link działa bez logowania).
  R_in 0.75, 5 powtórzeń: ×1.82, R_w 0.42 → 0.75, R_b 0.32 → 0.57, R_in − R_b 0.44 → 0.19.
- Pytanie 1 = C1 w STATUS sek. 2; 2 = C2; 3 = B4; 4 = bursty; 5 = τ_m.
- Ostatnie zdanie (współpraca / współautorstwo) — skonsultować z promotorem przed wysłaniem.
