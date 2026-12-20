# Draft odpowiedzi do prof. Anny Błasiak — 2026-12-09

*Odpowiedź na jej mail z 2026-10-22. ⚠️ DRAFT — do przeczytania przed wysłaniem; wysyła użytkownik.*
*Zastępuje szkic z 2026-11-12. Aktualizacja 2026-12-10: pkt 2 (FS) poprawiony po błędzie odczytu danych; **pkt 5 i przewidywanie przepisane po P2** (dane nie rozstrzygają między blokiem tonicznym a silniejszym fazowym — dwa warianty przewidywania); propozycja z wynikiem P1.*
*Pod podpisem: notatki dla mnie (nie wysyłać) — co sprawdzić przed wysłaniem i skąd każda liczba.*
*Załączniki: `experiments/calib_exvivo/PREDICTION_gabazine.md` (wariant A, zarejestrowany), `experiments/calib_exvivo/PREDICTION_gabazine_wariantB.md` (porównanie A/B) i `article/figures/fig7-slice.png`.*

---

**Temat:** Model DG po Pani uwagach — przewidywanie dla eksperymentu z gabazyną i propozycja dalszej pracy

Pani Profesor,

dziękuję za odpowiedź z 22 października i przepraszam, że odpisuję dopiero teraz. Każda z uwag zmieniła model, więc
najpierw krótko, co z nich wyszło, potem przewidywanie dla eksperymentu Oli i Kingi, a na końcu propozycja, jak
moglibyśmy pracować dalej.

**1. Kalibracja do skrawka.** Model jest teraz napędzany tak jak preparat: wejściem są salwy z protokołów stymulacji
Madara, a pojedynczy puls odpowiada zsumowanemu EPSP wielu synaps, zgodnie z Pani wyjaśnieniem. Warunek kontrolny
zgadza się z danymi: komórki ziarniste ok. 3 Hz, R_w 0.41 (dane 0.49), R_b 0.30 (dane 0.29).

**2. Interneurony FS** odpalają w tym reżimie ok. 10 Hz i przed komórkami ziarnistymi (w danych Madara FS nagrywano przy innym
protokole, gdzie odpalają ok. 18 Hz, a model ok. 15 Hz);
hamowanie FS→FS jest włączone. Wcześniejsze 46 Hz było skutkiem ciągłego tła na wejściu. W aplikacji
suwak „W FS→FS” jest w panelu bocznym, w sekcji „Wagi synaptyczne”; domyślnie stoi na 0, więc trzeba go przesunąć.

**3. Rzetelność odpowiedzi (R_w)** liczymy wszędzie obok dekorelacji i potwierdza się to, o czym Pani pisała. Gdy przy
tej samej częstotliwości komórek ziarnistych (1.5 Hz) zwiększamy hamowanie fazowe kosztem tonicznego, wskaźnik
separacji rośnie, ale tylko dlatego, że odpowiedzi stają się nierzetelne: R_w spada z ok. 0.75 do ok. 0.23. Przy
wyższej aktywności (6 Hz) jest odwrotnie: hamowanie fazowe poprawia rzetelność.

**4. Pięć czy dziesięć powtórzeń.** Na danych Madara mediany R_w i R_b różnią się między 5 a 10 powtórzeniami najwyżej
o 0.03, więc 5 powtórzeń wystarcza do porównań na poziomie populacji (pojedynczych komórek nie sprawdzaliśmy).

**5. Hamowanie toniczne a fazowe.** Efekt gabazyny (częstotliwość komórek ziarnistych ×1.6, wzrost R_w i R_b) model
odtwarza na dwa sposoby: (A) gabazyna blokuje ok. 30% hamowania fazowego i jednocześnie obniża toniczne o ok. 30%,
albo (B) blokuje ok. 70% hamowania fazowego, a tonicznego nie rusza (tak jak 200 nM u Stell i Mody 2002). Sprawdziliśmy
to statystycznie i siedem par komórek Madara nie rozstrzyga między tymi wariantami. Rozstrzygnąłby pomiar prądu
tonicznego albo odsetka zablokowanych IPSC przy stężeniu, którego Państwo używają.

**Przewidywanie dla eksperymentu Oli i Kingi.** Zapisaliśmy je 27 października, zanim zobaczyliśmy jakiekolwiek dane
z tych eksperymentów, z datą w repozytorium:
https://github.com/jakubcaputa/snn_separation/blob/75ccd60/experiments/calib_exvivo/PREDICTION_gabazine.md
(załączam też plik). To przewidywanie dotyczy wariantu A; wariant B policzyliśmy teraz, także bez wglądu w dane.
Dla R_in = 0.75 i 5 powtórzeń oba przewidują po gabazynie wzrost częstotliwości komórek ziarnistych i gorszą
separację, ale w różnej skali: (A) ×1.8, R_w 0.42 → 0.75, R_b 0.32 → 0.57; (B) ×1.6, R_w 0.42 → 0.61,
R_b 0.32 → 0.47. Dane Oli i Kingi mogą więc przy okazji rozstrzygnąć, który wariant jest bliższy prawdy. Burstów
model nie generuje, więc dla nich przewidywania nie ma. Bardzo chciałbym porównać to z danymi, gdy będą gotowe —
niezależnie od wyniku.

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

1. Czy 100 nM gabazyny w Państwa skrawkach obniża także hamowanie toniczne komórek ziarnistych, i jaką część
   IPSC fazowych blokuje? (To rozstrzyga między wariantami A i B.)
2. Protokół Oli i Kingi: ile powtórzeń każdego pociągu, jakie R_in, jakie stężenie gabazyny i czy te same pociągi
   10 Hz co u Madara? Od tego zależy, którą tabelę przewidywania porównać.
3. Mossy cells → komórki ziarniste: czy jest liczba, na której można oprzeć siłę tej drogi (amplituda EPSP, liczba
   kontaktów albo częstotliwość MC)?
4. Czy wzrost burstów po gabazynie jest dla Państwa istotną częścią wyniku? Jeśli tak, zmienimy model neuronu.

**Propozycja.** Piszemy artykuł o modelu i narzędziu (celujemy w PLOS Computational Biology), w którym kalibracja do
skrawka i to przewidywanie są osobną częścią. Sprawdziliśmy już model bez ponownego dopasowania na wszystkich
110 nagraniach komórek ziarnistych Madara: odtwarza kolejność protokołów i kierunek separacji, ale nie poziom
rzetelności odpowiedzi — w modelu zmienia się ona między protokołami dużo mniej niż w danych. Chętnie poznałbym
Pani zdanie, skąd w preparacie bierze się ta zmienność. Czy znalazłaby Pani pół godziny na rozmowę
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

**Skąd liczby:**
- Pkt 1: `experiments/calib_exvivo/README.md` („Stan w skrócie”); siatka v4: GC 2.99 Hz, R_w 0.408, R_b 0.303. Dane: 7 GC przed gabazyną, R_in 0.76, bin 10 ms, 10 powtórzeń — R_w 0.49, R_b 0.29 (`results/madar_targets.md`).
- Pkt 2: model 9.6 Hz w protokole kalibracyjnym; **dawne „dane 8.41 Hz” były błędem odczytu** (nagrania GC przypisane do FS, `calib_exvivo/README.md`, „Druga poprawka odczytu”). Po poprawce FS (tylko VariablePatterns): dane 17.7 Hz, model 14.5 Hz. Latencje FS 5.9 / GC 7.3 ms.
- Pkt 3: E1x (`calib_exvivo/README.md`, „Wynik E1x”): przy 1.5 Hz R_w 0.71–0.79 → 0.23–0.24 (W_FS_GC 0 → 8); przy 6 Hz R_w 0.63–0.69 → 0.85–0.88.
- Pkt 4: `results/madar_targets.md`: różnice median ≤ 0.03 (gc_all, bin 10 ms).
- Pkt 5: P2 (`calib_exvivo/README.md`, „Wynik P2”, 2026-12-10): bootstrap po 7 parach — blok toniczny > 0 tylko w 89% losowań (kryterium 95% nie przeszło); blok fazowy 71% bez tonicznego daje ×1.59 (dane ×1.6). Dawne zdanie „tylko fazowy maks. ×1.41” było prawdziwe tylko przy bloku fazowym 30%.
- Przewidywanie A: `PREDICTION_gabazine.md`, commit `75ccd60` z 2026-10-27; R_in 0.75, 5 powtórzeń: ×1.82, R_w 0.42 → 0.75, R_b 0.32 → 0.57.
- Przewidywanie B: `PREDICTION_gabazine_wariantB.md` (2026-12-10; **niezacommitowane — zacommitować przed wysłaniem maila, żeby miało datę**): ×1.62, R_w 0.42 → 0.61, R_b 0.32 → 0.47.
- „Nowy kierunek”: `article/ecai_draft.tex` (Proposition 1; wyniki E5.2–E5.7, `experiments/e3_sparsity_third_factor/wyniki_szczegolowe.md` sek. 15c–15n).
- „Propozycja”: walidacja na 110 GC = P1 — **zrobiona 2026-12-09, werdykt „częściowo”**: kolejność protokołów i kierunek separacji tak, poziomy R_w nie (`calib_exvivo/README.md`, „Wynik P1”). Rozważyć wpisanie wyniku do maila zamiast zapowiedzi (np. „model bez dopasowania odtwarza kolejność i kierunek, ale nie poziom rzetelności — chciałbym o tym porozmawiać”).
- Pytania: 1 = C1, 2 = C2, 3 = B4, 4 = bursty (STATUS sek. 2). Pytanie o τ_m z poprzedniego szkicu usunięte, żeby mail był krótszy — wrócić do niego na spotkaniu.
