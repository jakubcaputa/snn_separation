# Draft odpowiedzi do prof. Anny Błasiak — 2026-12-09

*Odpowiedź na jej mail z 2026-10-22. ⚠️ DRAFT — do przeczytania przed wysłaniem; wysyła użytkownik.*
*Zastępuje szkic z 2026-11-12 (punkty 1–5 bez zmian merytorycznych; doszły: przeprosiny za zwłokę, nowy kierunek z części obliczeniowej, propozycja spotkania).*
*Pod podpisem: notatki dla mnie (nie wysyłać) — co sprawdzić przed wysłaniem i skąd każda liczba.*
*Załączniki: `experiments/calib_exvivo/PREDICTION_gabazine.md` (albo PDF z niego) i `article/figures/fig7-slice.png`.*

---

**Temat:** Model DG po Pani uwagach — przewidywanie dla eksperymentu z gabazyną i propozycja dalszej pracy

Pani Profesor,

dziękuję za odpowiedź z 22 października i przepraszam, że odpisuję dopiero teraz. Każda z uwag zmieniła model, więc
najpierw krótko, co z nich wyszło, potem przewidywanie dla eksperymentu Oli i Kingi, a na końcu propozycja, jak
moglibyśmy pracować dalej.

**1. Kalibracja do skrawka.** Model jest teraz napędzany tak jak preparat: wejściem są salwy z protokołów stymulacji
Madara, a pojedynczy puls odpowiada zsumowanemu EPSP wielu synaps, zgodnie z Pani wyjaśnieniem. Warunek kontrolny
zgadza się z danymi: komórki ziarniste ok. 3 Hz, R_w 0.41 (dane 0.49), R_b 0.30 (dane 0.29).

**2. Interneurony FS** odpalają w tym reżimie ok. 10 Hz (w danych Madara 8.4 Hz) i przed komórkami ziarnistymi;
hamowanie FS→FS jest włączone. Wcześniejsze 46 Hz było skutkiem ciągłego tła na wejściu. W aplikacji
suwak „W FS→FS” jest w panelu bocznym, w sekcji „Wagi synaptyczne”; domyślnie stoi na 0, więc trzeba go przesunąć.

**3. Rzetelność odpowiedzi (R_w)** liczymy wszędzie obok dekorelacji i potwierdza się to, o czym Pani pisała. Gdy przy
tej samej częstotliwości komórek ziarnistych (1.5 Hz) zwiększamy hamowanie fazowe kosztem tonicznego, wskaźnik
separacji rośnie, ale tylko dlatego, że odpowiedzi stają się nierzetelne: R_w spada z ok. 0.75 do ok. 0.23. Przy
wyższej aktywności (6 Hz) jest odwrotnie: hamowanie fazowe poprawia rzetelność.

**4. Pięć czy dziesięć powtórzeń.** Na danych Madara mediany R_w i R_b różnią się między 5 a 10 powtórzeniami najwyżej
o 0.03, więc 5 powtórzeń wystarcza do porównań na poziomie populacji (pojedynczych komórek nie sprawdzaliśmy).

**5. Hamowanie toniczne a fazowe.** Efekt gabazyny (częstotliwość komórek ziarnistych ×1.6, wzrost R_w i R_b) model
odtwarza tylko wtedy, gdy gabazyna obniża także hamowanie toniczne, o ok. 30%. Gdy blokuje wyłącznie hamowanie
fazowe, efekt w przeszukanym zakresie nie przekracza ×1.4. Albo 100 nM gabazyny w skrawku obniża też prąd toniczny,
albo hamowanie fazowe w modelu jest nadal za słabe względem tonicznego, czyli dokładnie Pani uwaga.

**Przewidywanie dla eksperymentu Oli i Kingi.** Zapisaliśmy je 27 października, zanim zobaczyliśmy jakiekolwiek dane
z tych eksperymentów, z datą w repozytorium:
https://github.com/jakubcaputa/snn_separation/blob/75ccd60/experiments/calib_exvivo/PREDICTION_gabazine.md
(załączam też plik). Dla R_in = 0.75 i 5 powtórzeń model przewiduje po gabazynie: częstotliwość komórek ziarnistych
×1.8, R_w 0.42 → 0.75, R_b 0.32 → 0.57, czyli gorszą separację. Burstów model nie generuje, więc dla nich
przewidywania nie ma. Bardzo chciałbym porównać je z danymi, gdy będą gotowe — niezależnie od tego, czy się
potwierdzi.

**Nowy kierunek, o który chciałbym zapytać.** W modelu hamowanie fazowe idzie przez stałe, losowe połączenia i przy
stałej aktywności nie dekoreluje odpowiedzi. Równolegle sprawdzaliśmy na sieciach abstrakcyjnych, co robi hamowanie,
którego siła uczy się z tego, które komórki są aktywne razem. Takie hamowanie usuwa to, co wzorce mają wspólnego, i
pozwala zapamiętywać kolejne wzorce bez nadpisywania starych — ale tylko wtedy, gdy podczas uczenia hamowanie zwrotne
jest osłabione, a działa w pełni dopiero przy przypominaniu. To przypomina hipotezę Hasselmo o acetylocholinie, która
w czasie kodowania tłumi połączenia zwrotne. Stąd dwa pytania do Pani jako fizjologa:
(a) czy w DG są dane o plastyczności synaps między komórkami ziarnistymi a interneuronami zależnej od wspólnej
aktywności, oraz (b) czy agoniści cholinergiczni zmieniają w skrawku hamowanie FS→GC? Jeśli to ma sens
eksperymentalnie, mogłaby z tego wyjść wspólna, testowalna hipoteza.

**Pytania otwarte z wcześniejszych maili (wystarczy po zdaniu):**

1. Czy 100 nM gabazyny w Państwa skrawkach obniża także hamowanie toniczne komórek ziarnistych?
2. Protokół Oli i Kingi: ile powtórzeń każdego pociągu, jakie R_in, jakie stężenie gabazyny i czy te same pociągi
   10 Hz co u Madara? Od tego zależy, którą tabelę przewidywania porównać.
3. Mossy cells → komórki ziarniste: czy jest liczba, na której można oprzeć siłę tej drogi (amplituda EPSP, liczba
   kontaktów albo częstotliwość MC)?
4. Czy wzrost burstów po gabazynie jest dla Państwa istotną częścią wyniku? Jeśli tak, zmienimy model neuronu.

**Propozycja.** Piszemy artykuł o modelu i narzędziu (celujemy w PLOS Computational Biology), w którym kalibracja do
skrawka i to przewidywanie są osobną częścią. Następny krok to sprawdzenie modelu na wszystkich nagraniach Madara
(110 komórek ziarnistych, FS i mossy cells) bez ponownego dopasowania. Czy znalazłaby Pani pół godziny na rozmowę
w grudniu albo w styczniu — online albo u Pani w Instytucie? Chciałbym omówić porównanie z danymi Oli i Kingi oraz
formę współpracy przy tej części artykułu.

Z wyrazami szacunku,
Jakub Caputa

---
---

## Notatki dla mnie — nie wysyłać

**Przed wysłaniem sprawdzić:**
- **Link do commita `75ccd60`** — czy otwiera się bez logowania (2026-11-01 działał; od tamtej pory nie sprawdzany). Jeśli repo jest prywatne, wysłać tylko załącznik i datę commita.
- **Suwak FS→FS** — sprawdzone 2026-12-09: `interactive_dg.py:735`, panel boczny, sekcja „Wagi synaptyczne [mV]”, zakres 0–5, **domyślnie 0** (w punkcie skalibrowanym 1). Zdanie dopisane w pkt 2. Rozważyć zmianę domyślnej wartości w aplikacji na skalibrowaną, zanim prof. znowu ją otworzy.
- **Akapit „Nowy kierunek”** — wynik z artykułu ML (ECAI, jeszcze niewysłany, podwójnie ślepa recenzja). Opis jest ogólny i nie podaje liczb; mail prywatny do współpracowniczki nie narusza anonimowości. Jeśli promotor woli tego nie ujawniać przed wysłaniem do ECAI, usunąć cały akapit — reszta maila stoi bez niego.
- **Ostatni akapit** (współpraca / współautorstwo, PLOS CB) — skonsultować z promotorem, jak w szkicu z 12.11.
- **Pytania (a) i (b)** w „Nowym kierunku” to pytania, nie twierdzenia — nie sprawdzałem literatury o plastyczności GC↔IN ani o wpływie karbacholu na FS→GC w DG. Warto przejrzeć przed rozmową (Hasselmo 2006; Gómez-Ocádiz i in. 2021 — depolaryzacja GC przez receptory muskarynowe przy nowości).

**Skąd liczby** (bez zmian od szkicu z 2026-11-12; w modelu biologicznym od tego czasu nic nie liczono):
- Pkt 1: `experiments/calib_exvivo/README.md` („Stan w skrócie”); siatka v4: GC 2.99 Hz, R_w 0.408, R_b 0.303. Dane: 7 GC przed gabazyną, R_in 0.76, bin 10 ms, 10 powtórzeń — R_w 0.49, R_b 0.29 (`results/madar_targets.md`).
- Pkt 2: model 9.6 Hz, dane 8.41 Hz (n = 20); latencje FS 5.9 / GC 7.3 ms.
- Pkt 3: E1x (`calib_exvivo/README.md`, „Wynik E1x”): przy 1.5 Hz R_w 0.71–0.79 → 0.23–0.24 (W_FS_GC 0 → 8); przy 6 Hz R_w 0.63–0.69 → 0.85–0.88.
- Pkt 4: `results/madar_targets.md`: różnice median ≤ 0.03 (gc_all, bin 10 ms).
- Pkt 5: dane ×1.6 (mediana ilorazów parami; zakres 1.3–11), model ×1.77 [1.36–2.76]; tylko blok fazowy: maks. ×1.41 w siatce v4.
- Przewidywanie: `PREDICTION_gabazine.md`, commit `75ccd60` z 2026-10-27; R_in 0.75, 5 powtórzeń: ×1.82, R_w 0.42 → 0.75, R_b 0.32 → 0.57.
- „Nowy kierunek”: `article/ecai_draft.tex` (Proposition 1; wyniki E5.2–E5.7, `experiments/e3_sparsity_third_factor/wyniki_szczegolowe.md` sek. 15c–15n).
- „Propozycja”: walidacja na 110 GC = analiza P1 (`article/PLAN_PUBLIKACJI.md` sek. 2.3) — **jeszcze nie zrobiona**; jeśli będzie gotowa przed wysłaniem, wpisać wynik zamiast zapowiedzi.
- Pytania: 1 = C1, 2 = C2, 3 = B4, 4 = bursty (STATUS sek. 2). Pytanie o τ_m z poprzedniego szkicu usunięte, żeby mail był krótszy — wrócić do niego na spotkaniu.
