# Draft odpowiedzi do prof. Anny Błasiak — 2026-11-12

*Odpowiedź na jej mail z 2026-10-22. ⚠️ DRAFT — wysyłka wstrzymana decyzją z 2026-11-12; do przeczytania przed wysłaniem.*
*Zastępuje szkic z 2026-11-01 (ten sam trzon; doszły: odpowiedzi na każdą uwagę z maila, wynik o rzetelności, plan walidacji).*
*Pod podpisem: notatki dla mnie (nie wysyłać) — skąd każda liczba.*
*Załącznik: `experiments/calib_exvivo/PREDICTION_gabazine.md` (albo PDF z niego) i `article/figures/fig7-slice.png`.*

---

**Temat:** Model DG skalibrowany do skrawka — co wyszło z Pani uwag i przewidywanie dla eksperymentu z gabazyną

Pani Profesor,

dziękuję za odpowiedź z 22 października. Każda z uwag zmieniła model, więc odpowiadam po kolei, a na końcu mam prośbę
związaną z eksperymentem Oli i Kingi.

**1. Kalibracja do skrawka.** Model jest teraz napędzany tak jak preparat: wejściem są salwy z protokołów stymulacji
Madara, a pojedynczy puls odpowiada zsumowanemu EPSP wielu synaps, zgodnie z Pani wyjaśnieniem. Odpowiedzi oceniamy
tymi samymi miarami co w jego pracy. Warunek kontrolny zgadza się z danymi: komórki ziarniste ok. 3 Hz, R_w 0.41
(dane 0.49), R_b 0.30 (dane 0.29).

**2. Częstotliwość interneuronów.** W tym reżimie FS odpalają ok. 10 Hz (w danych Madara 8.4 Hz) i przed komórkami
ziarnistymi. Wcześniejsze 46 Hz było skutkiem ciągłego tła na wejściu. Hamowanie FS→FS jest włączone.

**3. Rzetelność odpowiedzi (R_w).** Liczymy ją wszędzie obok dekorelacji i potwierdza się to, o czym Pani pisała.
Gdy przy tej samej częstotliwości komórek ziarnistych zwiększamy hamowanie fazowe kosztem tonicznego, to przy niskiej
aktywności (1.5 Hz) wskaźnik separacji R_in − R_b rośnie, ale tylko dlatego, że odpowiedzi stają się nierzetelne:
R_w spada z ok. 0.75 do ok. 0.23. Miara odniesiona do powtórzeń (R_w − R_b) w tym samym czasie maleje. Przy wyższej
aktywności (6 Hz) jest odwrotnie: hamowanie fazowe poprawia rzetelność. W artykule nazywamy to roboczo „separacją
przez szum”.

**4. Pięć czy dziesięć powtórzeń.** Na danych Madara mediany R_w i R_b po komórkach różnią się między 5 a 10
powtórzeniami najwyżej o 0.03, więc 5 powtórzeń wystarcza do porównań na poziomie populacji. Dla pojedynczych komórek
tego nie sprawdzaliśmy.

**5. Hamowanie toniczne a fazowe i gabazyna.** Tu jest wynik, który najbardziej chciałbym z Panią omówić. Efekt
gabazyny (częstotliwość komórek ziarnistych ×1.6, wzrost R_w i R_b) model odtwarza tylko wtedy, gdy gabazyna obniża
także hamowanie toniczne, o ok. 30%. Gdy blokuje wyłącznie hamowanie fazowe, efekt nigdzie w przeszukanym zakresie
parametrów nie przekracza ×1.4. Widzę dwa wyjaśnienia: albo 100 nM gabazyny w skrawku obniża też prąd toniczny,
albo hamowanie fazowe w modelu jest nadal za słabe względem tonicznego, czyli dokładnie Pani uwaga.

**Przewidywanie.** Zanim Ola i Kinga przeanalizują swoje dane, chcielibyśmy, żeby model przewidział wynik. Przewidywanie
zapisaliśmy 27 października, z datą w repozytorium:
https://github.com/jakubcaputa/snn_separation/blob/75ccd60/experiments/calib_exvivo/PREDICTION_gabazine.md
(załączam też plik). Dla R_in = 0.75 i 5 powtórzeń model przewiduje po gabazynie: częstotliwość komórek ziarnistych
×1.8, R_w 0.42 → 0.75, R_b 0.32 → 0.57, czyli gorszą separację. Burstów model nie generuje, więc dla nich
przewidywania nie ma.

**Pytania:**

1. **Gabazyna a prąd toniczny.** Czy 100 nM gabazyny w Państwa skrawkach obniża także hamowanie toniczne komórek
   ziarnistych? (Według Stell i Mody 2002 niskie stężenia je oszczędzają; wtedy problem leży w proporcjach w modelu.)
2. **Protokół Oli i Kingi.** Ile powtórzeń każdego pociągu, jakie R_in, jakie stężenie gabazyny i czy te same pociągi
   10 Hz co u Madara? Od tego zależy, którą tabelę przewidywania porównać.
3. **Mossy cells → komórki ziarniste** (pytanie z września, wciąż otwarte). Czy jest liczba, na której można oprzeć
   siłę tej drogi: amplituda EPSP, liczba kontaktów albo częstotliwość MC? Od niej zależy, czy „zapłon” sieci w modelu
   jest realistyczny.
4. **Bursty.** Czy wzrost burstów po gabazynie jest dla Państwa istotną częścią wyniku? Jeśli tak, zmienimy model neuronu.
5. Drobne: z adnotacji w danych Madara wychodzi τ_m ≈ 3 ms, a w naszej korespondencji padł zakres 10–50 ms.
   Czy to kwestia definicji?

**Co dalej po naszej stronie.** Sprawdzimy model na wszystkich nagraniach Madara (110 komórek ziarnistych, FS i mossy
cells), bez ponownego dopasowania, żeby zobaczyć, czy odtwarza zależność od podobieństwa wejść. Piszemy też artykuł
o modelu i narzędziu (celujemy w PLOS Computational Biology), w którym kalibracja do skrawka i to przewidywanie są
osobną częścią. Jeśli dane Oli i Kingi na to pozwolą, chętnie zaproponowałbym współpracę przy tej części.

Z wyrazami szacunku,
Jakub Caputa

---
---

## Notatki dla mnie — nie wysyłać

- **Pkt 1, kontrola:** `experiments/calib_exvivo/README.md` („Stan w skrócie”); najlepszy punkt siatki v4: GC 2.99 Hz, R_w 0.408, R_b 0.303.
  Dane: 7 GC przed gabazyną, R_in 0.76, bin 10 ms, 10 powtórzeń — R_w 0.49, R_b 0.29 (`results/madar_targets.md`).
- **Pkt 2, FS:** model 9.6 Hz, dane 8.41 Hz (n = 20); latencje FS 5.9 / GC 7.3 ms. FS→FS = 1 w punkcie skalibrowanym.
  W mailu z 22.10 prof. pisała, że nie znalazła suwaka FS→FS: w `interactive_dg.py` parametr `W_FS_FS` istnieje — **sprawdzić przed wysłaniem, czy jest widoczny jako suwak**, i ewentualnie dopisać jedno zdanie.
- **Pkt 3, R_w:** E1x (`calib_exvivo/README.md`, „Wynik E1x”): przy 1.5 Hz separacja +0.11…+0.35, R_w − R_b −0.03…−0.28, R_w 0.71–0.79 → 0.23–0.24 (W_FS_GC 0 → 8);
  przy 6 Hz R_w 0.63–0.69 → 0.85–0.88. W mailu zaokrąglone („ok. 0.75 → ok. 0.23”).
- **Pkt 4, powtórzenia:** `results/madar_targets.md`: różnice median ≤ 0.03 (gc_all, bin 10 ms).
- **Pkt 5, gabazyna:** dane ×1.6 (mediana ilorazów parami; zakres 1.3–11), model ×1.77 [1.36–2.76]; tylko blok fazowy: maks. ×1.41 w siatce v4, najlepsze dopasowanie ×1.12.
- **Przewidywanie:** `PREDICTION_gabazine.md`, commit `75ccd60` z 2026-10-27; R_in 0.75, 5 powtórzeń: ×1.82, R_w 0.42 → 0.75, R_b 0.32 → 0.57, R_in − R_b 0.44 → 0.19.
  **Sprawdzić przed wysłaniem, że link działa bez logowania** (2026-11-01 działał).
- **„Co dalej”:** walidacja na 110 GC = analiza P1 z `article/PLAN_PUBLIKACJI.md` (jeszcze nie zrobiona — jeśli będzie gotowa przed wysłaniem, wpisać wynik zamiast zapowiedzi).
- Pytania: 1 = C1, 2 = C2, 3 = B4, 4 = bursty, 5 = τ_m (STATUS sek. 2).
- Ostatnie zdanie (współpraca / współautorstwo) i wzmianka o PLOS CB — skonsultować z promotorem przed wysłaniem.
- Mail ma wartość jako przewidywanie tylko przed analizą danych Oli i Kingi.
