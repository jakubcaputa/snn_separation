# Ocena repozytorium, planu dwóch publikacji i szans na publikację

*Data oceny: 2026-12-19 | Oceniany stan kodu: `main` = `origin/main` (`f274a06`, 2026-12-18)*

> **STAN REPOZYTORIUM:** Gałąź `main` jest zsynchronizowana z `origin/main` (`f274a06`). Masz już lokalnie komplet aktualnych plików: oba drafty (`article/plos_cb_draft.tex`, `article/ecai_draft.tex`), `article/PLAN_PUBLIKACJI.md`, `experiments/calib_exvivo/`, `experiments/e3_sparsity_third_factor/` oraz `korespondencja/`.

---

## 1. Podsumowanie wykonawcze (TL;DR)

1. **Repozytorium ma ponadprzeciętny rygor naukowy** (preregistracje, kontrole, jawne wycofywanie obalonych hipotez, własne „surowe recenzje” w obu draftach), ale **narosły w nim dług organizacyjny i rozjazdy między dokumentami** (3 generacje plików planów + oba drafty nigdy nie były kompilowane w LaTeX-u).
2. **Podział na dwie publikacje (PLOS CB + ECAI 2027) to bardzo dobra decyzja** — obie opowiadają dwie strony tego samego medalu („nieustrukturyzowane hamowanie tylko reguluje aktywność” vs „ustrukturyzowane, uczone hamowanie wykonuje właściwą dekorelację”), a jednocześnie celują w różne społeczności.
3. **Krytyczna pułapka, której nie widać w obecnym planie:** oba artykuły leżą w **jednym repozytorium**. Upublicznienie tego repozytorium pod PLOS CB w marcu–kwietniu 2027 (z nazwiskiem i plikami `ecai_draft.tex` / `e3_sparsity_third_factor/`) **złamie podwójnie ślepą recenzję ECAI 2027** (wysyłka 30.04, decyzja 16.07). Trzeba wydzielić **dwa osobne, czyste repozytoria publikacyjne**.
4. **Aktualne szanse na publikację:**
   - **PLOS Computational Biology:** dziś **15–25%** (brak P4–P7, osłabiona po P1/P2 warstwa biologiczna, niespójność Abstract/Results po P2); po domknięciu P4–P7 i przeformułowaniu narracji **50–65%** (a **70–80%** z danymi gabazynowymi prof. Błasiak).
   - **ECAI 2027:** dziś **30–40%** (klasyczny *borderline* z powodu ryzyka „to jest RLS z historią” i braku przewagi w dokładności/koszcie); po domknięciu E6.2 + potencjalnie **E6.6 (odporność na kwantyzację i szum wag)** i mocnym skróceniu do 7 stron **45–55%**. W **TMLR** (plan B) ten sam materiał ma dziś już **65–75%**.

---

## 2. Ocena repozytorium

### 2.1 Co jest bardzo mocne (rzadkie w projektach doktoranckich)

- **Wyjątkowa uczciwość i higiena metodologiczna:** preregistracje kryteriów przed przebiegami (`prereg.md`, `calib_exvivo/README.md`, `P8_tabela_testow.md`), uczciwe raportowanie testów, które nie przeszły (P2, ablacja przełącznika trybu, interneurony jednoprzebiegowe), oraz jawne wycofywanie wcześniejszych wniosków po znalezieniu błędów (np. błąd testu krańca w E1, dwa błędy parsowania plików Madara). W recenzji w PLOS CB i TMLR to ogromny kapitał zaufania.
- **Jedno źródło prawdy w modelu DG (`experiments/dg_core/`):** 20 testów regresji pilnujących bit-w-bit zgodności, deterministyczne seedy, w pełni skryptowane generowanie figur (`make_article_figures.py`, `make_ecai_fig_*.py`), dojrzały workflow na klaster PLGrid/Athena.
- **Trafna autokrytyka (Appendix R w obu draftach):** wewnętrzne „surowe recenzje” celnie przewidują 90% zarzutów prawdziwych recenzentów.

### 2.2 Co wymaga naprawy (dług techniczny i formalny)

| problem | gdzie | dlaczego to ważne |
|---|---|---|
| **Rozjazd wewnątrz `plos_cb_draft.tex` po P2** | Abstract, Author Summary i podsekcja *A prospective prediction* vs sekcja *Identifiability* | Abstract i Author Summary wciąż twierdzą, że model odtwarza gabazynę *„only if the drug also lowers tonic inhibition”*, mimo że P2 (10.12) wycofało tę tezę (71% bloku fazowego bez tonicznego daje ×1.59 vs ×1.6). Podsekcja o przewidywaniu podaje tylko Wariant A, pomijając Wariant B. |
| **Współistnienie wielu pokoleń dokumentacji** | `PLAN_BADAWCZY.md` (wrzesień), `STATUS.md` (listopad), `ml_paper.md`, `article/PLAN_PUBLIKACJI.md` i `STAN_2026-12-10.md` (grudzień), `README.md` poszczególnych eksperymentów | Dla osoby z zewnątrz (i dla Ciebie po dłuższej przerwie) bardzo łatwo sięgnąć po nieaktualny dokument. Stare pliki warto przenieść do `archive/docs/`. |
| **Brak kompilacji obu plików `.tex`** | `article/plos_cb_draft.tex`, `article/ecai_draft.tex` | ECAI ma twardy limit **7 stron + 2 strony bibliografii**. Bez kompilacji nie wiadomo, czy draft ma 7.5 czy 11 stron — a cięcie 3–4 stron na ostatnią chwilę niszczy jakość argumentacji. |
| **Dług „czystości” repo pod publikację** | `experiments/e3_sparsity_third_factor/` (kilkadziesiąt skryptów `run_e*.sh`, przypadkowy plik `&1` z błędnego przekierowania shella); brak `LICENSE` i jednego polecenia odtwarzania figur | Wymóg PLOS CB (licencja OSI, reprodukowalność, DOI na Zenodo) i wymóg anonimowego kodu dla ECAI. |
| **Jedno repo dla dwóch artykułów o różnych reżimach jawności** | całe repo `snn_separation` | Konflikt między publicznym repo dla PLOS CB a *double-blind* dla ECAI (patrz sekcja 5.3). |

---

## 3. Ocena planu na dwie publikacje

### 3.1 Czy podział na dwa artykuły jest słuszny?

**Tak — w 100%.** Próba połączenia obu wątków w jedną pracę skończyłaby się jej odrzuceniem z obu stron (dla biologów za dużo abstrakcyjnego ML na ViT/CIFAR-100; dla ML za dużo kalibracji skrawków patch-clamp w Brian2).

Co ważniejsze, **obie prace tworzą spójną klamrę doktoratu**:
- **Publikacja 1 (PLOS CB):** pokazuje, że w standardowym modelu DG z *nieustrukturyzowanym* (globalnym/losowym) hamowaniem samo hamowanie fazowe przy wyrównanej aktywności nie daje separacji, a klasyczne miary mieszają separację z rzadkością i szumem.
- **Publikacja 2 (ECAI / ML):** pokazuje drugą stronę — że użyteczną częścią separacji wzorców nie jest rzadkość (rozrzedzenie), tylko *dekorelacja* wykonywana przez *ustrukturyzowane, uczone* hamowanie zwrotne, które w trybie kodowanie/odtwarzanie dokładnie realizuje regresję grzbietową i działa w sieci impulsowej.

### 3.2 Ocena decyzji strategicznych z `PLAN_PUBLIKACJI.md`

- **Rezygnacja z ICML 2027 (styczeń):** bardzo dobra decyzja. Materiał jest rzetelny, ale bez nowej przewagi teoretycznej/algorytmicznej szansa na ICML byłaby rzędu ~10%, a pogoń za styczniowym deadlinem rozbiłaby oba artykuły.
- **Typ artykułu w PLOS CB = Research Article (nie Software):** trafna decyzja. Software Article wymaga szerokiej adopcji narzędzia i limitu 3500 słów; Research Article broni się wynikami metodologicznymi i kalibracją, a narzędzie Streamlit jest mocnym bonusem.
- **Nieczekanie na dane gabazynowe prof. Błasiak:** słuszna decyzja. Zarejestrowane dwa warianty przewidywań (A i B) + kryterium falsyfikacji sprawiają, że artykuł stoi o własnych siłach, a ewentualne dane mogą dojść jako mocne wzmocnienie przed wysłaniem lub w trakcie rewizji.
- **Ryzyko równoległej pracy nad oboma artykułami:** jest realne. ECAI ma sztywny deadline (**abstrakt 26.04.2027, artykuł 30.04.2027**), a PLOS CB jest *rolling*. Równoległe pchanie P4–P7 i serii E6 + redakcji ECAI może doprowadzić do zmęczenia i niedomknięcia żadnego na czas. Lepsza jest praca w **wyraźnych blokach (sprintach)** z priorytetem kalendarzowym dla deadlinu ECAI w marcu–kwietniu (patrz sekcja 6).

---

## 4. Ocena szans na publikację

### 4.1 Publikacja 1: PLOS Computational Biology (`article/plos_cb_draft.tex`)

**Teza:** *To, co trzymamy stałe (frakcja aktywnych vs częstotliwość) i jak mierzymy rzetelność, decyduje o tym, co „robi” hamowanie w miarach separacji wzorców — pokazane w otwartym modelu DG skalibrowanym do nagrań ze skrawków.*

| stan | szacowane szanse | główny powód |
|---|---|---|
| **Stan dzisiejszy (19.12.2026)** | **15–25%** | Brak P4 (miary Birda 2024!), P5 (skala), P6 (drugi model neuronu), P7 (pakiet/DOI); po P1 i P2 historia biologiczna skurczyła się do jakościowej; rozjazd Abstract vs Results po P2. |
| **Po domknięciu P4, P5, P6, P7 + przepisaniu narracji** | **50–65%** (typowo: *major revision* → *accept*) | Zamyka wszystkie główne zarzuty z Appendix R; bardzo mocny profil metodologiczny + otwarte narzędzie (PLOS CB ceni takie prace). |
| **Po P4–P7 + porównanie z danymi prof. Błasiak** | **70–80%** | Prospektywna walidacja eksperymentalna rozstrzygająca Wariant A vs B podnosi pracę z czysto metodologicznej na pełnokrwistą neurobiologię obliczeniową. |

**Największe zagrożenia w recenzji PLOS CB:**
1. **„Bird, Cuntz i Jedlicka (2024) w naszym własnym czasopiśmie już pokazali, że korelacja nagradza rzadkość”:** dlatego **P4 (już uruchomione jako `p4b`) jest absolutnie krytyczne**. Trzeba wyraźnie pokazać, co wnosicie *ponad* Birda: (a) rozróżnienie wyrównywania frakcji aktywnych vs częstotliwości, (b) „separację przez szum” w miarach czasowych Madara i jak zachowują się na niej miary Birda, (c) zachowanie obu naturalnych nulli (w tym degenerację permutacyjnego w atrybucji Shapleya).
2. **„200 punktowych neuronów Izhikevicha to za mały i zbyt specyficzny model”:** parametr $K$ w Izhikevichu pełni trzy role naraz (spoczynek, próg, hamowanie toniczne). Bez **P5 ($N_{GC} = 2000$)** i **P6 (LIF/AdEx)** recenzent łatwo uzna wyniki za artefakt konkretnych równań.
3. **„Model skrawka nie odtwarza rzetelności $R_w$ ilościowo (3/10) i nie rozstrzyga mechanizmu gabazyny (P2)”:** trzeba to obrócić w zaletę — patrz pomysły w sekcji 5.1.

**Plan B (czasopisma zapasowe, gdyby PLOS CB odrzuciło):**
*eNeuro*, *Journal of Computational Neuroscience*, *Network Neuroscience*, *Frontiers in Computational Neuroscience*.

---

### 4.2 Publikacja 2: ECAI 2027 (`article/ecai_draft.tex`)

**Teza:** *Plastyczność hebbowska (na pobudzeniu przed hamowaniem) + hamowanie zwrotne (przy odtwarzaniu) dokładnie obliczają regresję grzbietową w uczeniu ciągłym bez bufora i bez jawnego odwracania macierzy; działa to w sieci impulsowej z lokalną regułą strzelania do $N=10\,000$, podczas gdy sama rzadkość nie pomaga.*

| stan | szacowane szanse | główny powód |
|---|---|---|
| **Stan dzisiejszy (19.12.2026)** | **30–40%** (*borderline*) | Praca bardzo czysta, uczciwa i spójna, ale główny zarzut „RLS/ACIL z historią biologiczną” + ~1000× wyższy koszt odtwarzania niż zapisana macierz $W$ + brak kompilacji pod limit 7 stron. |
| **Po E6.2 (LIF + opóźnienie) + E6.6 (odporność na kwantyzację/szum, jeśli przejdzie kontrole) + redakcja pod 7 stron** | **45–55%** | Pojawia się konkretna **przewaga funkcjonalna** odtwarzania impulsowego/iteracyjnego nad jawnym odwracaniem macierzy (odporność na 6–8-bitowe/zaszumione synapsy) i pełniejszy realizm SNN. |
| **Alternatywa: TMLR (z obecnym lub rozszerzonym materiałem)** | **65–75%** | TMLR ocenia poprawność i rygor dowodów, nie wymaga bicia SOTA ani ściskania materiału do 7 stron (zmieści też wartościową sekcję negatywną o pułapkach ewaluacji CL). |

**Największe zagrożenia w recenzji ECAI 2027:**
1. **„Zero nowości algorytmicznej — to RLS/ACIL/RanPAC”:** Proposition 1 ma trzy linijki, Proposition 2 to podręcznikowa iteracja Richardsona, a dokładność jest identyczna (lub minimalnie niższa niż RanPAC z adaptacją fazy 1). Na konferencji z akceptacją ~20–25% losowanie recenzenta z czystego *continual learning* (zamiast NeuroAI/SNN) grozi oceną *weak reject*.
2. **„Po co sieć impulsowa, skoro przy inferencji kosztuje ~1000× więcej operacji (E6.4)?”:** bez mocnej odpowiedzi (np. odporność sprzętowa E6.6 + równoległa dynamika analogowa / brak operacji $O(N^3)$ po każdym kroku w strumieniu) ten zarzut będzie wracał.
3. **Niespełnione kryteria preregistracyjne przy dwóch pobocznych filarach:** przełącznik trybu (margin 0.03–0.08 zamiast ≥ 0.05 na 2/3 zbiorów) i interneurony jednoprzebiegowe (uczone nie biją losowych). Uczciwe raportowanie tego jest wzorowe, ale oznacza, że ciężar artykułu musi w 100% leżeć na rdzeniu: **równoważność + skalowalna lokalna realizacja impulsowa + (ewentualnie) odporność E6.6 + kontrolowana weryfikacja hipotezy rzadkości**.
4. **Limit 7 stron:** obecny draft ma 4 tabele, 2 rysunki i dużo treści (w tym wariant online i wyniki negatywne). Bez wczesnej kompilacji w szablonie łatwo wpaść w pułapkę upychania.

**Plan B (gdyby ECAI nie przyjęło, lub jako świadomy wybór):**
*TMLR* (najlepsze dopasowanie pod profil tej pracy!), *Neural Computation*, *ICONS / NICE* (neuromorfika), warsztaty NeurIPS/ICLR (*Continual Learning*, *NeuroAI*).

---

## 5. Konkretne pomysły i rekomendacje

### 5.1 Pomysły do Publikacji 1 (PLOS Computational Biology)

1. **Natychmiast zsynchronizować `plos_cb_draft.tex` z wynikami P2:**
   - Przepisać Abstract, Author Summary i podsekcję *A prospective prediction* tak, aby od początku przedstawiały **oba warianty (A i B)**, zamiast wycofanego zdania „only if the drug also lowers tonic inhibition”.
   - Zaktualizować `fig7-slice.png` i `tab:slice` o porównanie Wariantu A i B.
2. **Przekuć P2 (nieidentyfikowalność) w atut metodologiczny — *model-guided experimental design*:**
   - Zamiast tonu obronnego („niestety 7 par komórek nie rozstrzyga”), pokazać to jako konkretny rezultat dla neurobiologów: *model ujawnia degenerację interpretacji gabazyny w małej próbie i wskazuje dokładnie dwa pomiary (prąd toniczny albo % bloku fazowych IPSC przy 100 nM), które jednoznacznie rozdzielają hipotezy A i B*, a oba warianty generują rozdzielne ilościowo przewidywania dla nadchodzących nagrań.
3. **Dodać w Discussion zwięzły Box / Tabelę: „5-punktowa checklista raportowania separacji wzorców”:**
   - (1) Zawsze podawaj aktywność dwiema liczbami: frakcją aktywnych komórek **i** średnią częstotliwością.
   - (2) W miarach czasowych zawsze podawaj rzetelność ($R_w$ lub $R_w - R_b$) obok $R_{in} - R_b$ (ochrona przed „separacją przez szum”).
   - (3) Przy porównaniu manipulacji obwodowych jawnie podaj, którą zmienną aktywności wyrównano (frakcję czy FR).
   - (4) Obok korelacji podaj miarę informacyjną (np. Bird i in. 2024), aby oddzielić separację od utraty informacji.
   - (5) Nie używaj permutacji wyjścia jako kontroli w atrybucji motywów (Shapley jest na nią z definicji nieczuły).
   - *Dlaczego warto:* takie konkretne ramy są chętnie cytowane i nadają pracy metodologicznej wysoką użyteczność dla czytelników PLOS CB.
4. **Ostra priorytetyzacja zaległych analiz:**
   - **Konieczne przed wysyłką:** `P4` (`p4b` — już w kolejce), `P5` ($N_{GC}=2000$), `P6` (LIF lub AdEx — kluczowe przez potrójną rolę $K$ w Izhikevichu), `P7` (czyste repo, BSD-3, Zenodo DOI), `P8` (wklejenie `P8_tabela_testow.md` jako S1 Table).
   - **Nie robić teraz:** dopasowania krzywych f–I z CCIV, dalszego rozwijania wątku zapłonu MC (zostaje w SI jako eksploracyjny).
5. **Wysłać krótkiego maila do prof. Błasiak (`korespondencja/2026-12-18_mail_blasiak_krotki.md`) jak najszybciej:**
   - Mail jest świetnie napisany (zwięzły, konkretny, zawiera Wariant A i B przed wglądem w dane). Akapit w nawiasach kwadratowych o kierunku ML można spokojnie zostawić — prywatna korespondencja ze współpracownikiem nie narusza podwójnie ślepej recenzji ECAI, a może dać cenną wiedzę biologiczną do sekcji Discussion w pracy ML.

### 5.2 Pomysły do Publikacji 2 (ECAI 2027)

1. **Pociągnąć trop E6.6 (odporność na kwantyzację 6–8 bitów i szum wag $L$) — to może być brakujący „killer result”:**
   - Wynik z pilota z 18.12 jest uderzający: przy $N=10\,000$ i wagach 8-bitowych jawna odwrotność spada do **0.019**, podczas gdy sieć LIF trzyma **0.660** (6 bitów: **0.006 vs 0.652**; szum 20%: **0.013 vs 0.629**).
   - Matematycznie jest to bardzo czytelne: zaburzenie/kwantyzacja macierzy Grama psuje dodatnią określoność i generuje bieguny w $(I + \tilde{L})^{-1}$, podczas gdy dynamika LIF z przeciekiem, progiem i skończonym oknem czasowym działa jak niejawna regularyzacja spektralna.
   - **Warunek uczciwości (już trafnie ujęty w `pilot_e63_robust.py`):** porównać nie tylko z gołym $(I+\tilde{L})^{-1}$, ale też z (a) dodaniem większej przekątnej $\delta I$, (b) wczesnym zatrzymaniem liniowej iteracji Richardsona, (c) skwantyzowanym klasyfikatorem $W$ i skwantyzowaną odwrotnością RLS.
   - Nawet jeśli liniowa iteracja z wczesnym zatrzymaniem okaże się równie odporna co LIF, to nadal jest mocny wynik sprzętowy: **odtwarzanie dynamiką rekurencyjną (bez jawnego odwracania) toleruje niską precyzję synaps (6–8 bitów / szum analogowy), przy której odwracanie macierzy się załamuje**.
2. **Dokończyć E6.2 (LIF z przeciekiem i opóźnieniem hamowania) i przemyśleć tytuł:**
   - Z pilotu E6.2 widać, że przeciek ($a = 10^{-3}$) i opóźnienie hamowania o 1–2 kroki niemal nie psują dokładności (strata ~0.005–0.02 przy $N=2000$–$10\,000$). Potwierdzenie tego z preregistracją zamyka zarzut „to nie są prawdziwe neurony LIF, tylko idealny solver”.
   - Jeśli E6.3 (kodowanie też z symulowanego LIF zamiast liczb Poissona) zadziała bez dużej straty → obecny tytuł *„…in a Dentate-Gyrus-Like Spiking Layer”* jest w pełni obroniony. Jeśli nie → zmienić uczciwie na *„…in a Dentate-Gyrus-Like Layer with Spiking Recall”*.
3. **Otwarcie wpisać rachunek kosztów (E6.4) do tekstu zanim zrobi to recenzent:**
   - Jawnie podać: uczenie na próbce to $O(N^2)$ bez odwracania $O(N^3)$, ale odtwarzanie w symulacji cyfrowej jest ~1000× droższe niż gotowe mnożenie $W x$. Wyjaśnić precyzyjnie, gdzie zysk realnie leży: **lokalność synaptyczna + brak globalnej inwersji + (jeśli E6.6 przejdzie) odporność na zaszumione/niskobitowe synapsy w równoległym sprzęcie analogowym/neuromorficznym**. Zero pustych obietnic o „energooszczędności”.
4. **Skompilować `ecai_draft.tex` jak najwcześniej i zaplanować budżet 7 stron:**
   - Proponowany podział 7 stron: Intro + Related Work (1.5 str.), Circuit + Proposition 1–2 + Fig. 1 (1.2 str.), Setting + Exactness/Mode Switch/Benchmarks (1.8 str.), Spiking Recall + LIF/Robustness + Fig. 2 (1.3 str.), Interneurons + Negative Results on Sparsity (0.7 str.), Discussion + Limitations (0.5 str.).
   - Wariant online z $\eta$ (sekcja 5.5) i szczegóły 4 kontroli mogą zostać skrócone do jednego zwięzłego akapitu + odesłania do Supplementary Material (Appendix A), żeby nie rozwadniać głównego wątku.
5. **Świadomie trzymać TMLR jako mocny Plan B:**
   - Jeśli ECAI odrzuci pracę (albo jeśli skracanie do 7 stron zbyt mocno okaleczy świetną część negatywną o pułapkach kontroli czasowej), wysłanie pełnej wersji (z całą sekcją o pułapkach i kontrolach!) do **TMLR** ma bardzo wysokie szanse powodzenia.

### 5.3 KRYTYCZNA KWESTIA OPERACYJNA: rozdzielenie repozytoriów a *double-blind* ECAI

To obecnie największe ukryte ryzyko organizacyjne w projekcie:
- **PLOS CB** wymaga publicznego repozytorium z licencją i DOI na Zenodo (planowane na marzec–kwiecień 2027).
- **ECAI 2027** ma **podwójnie ślepą recenzję** (wysyłka 30.04.2027, powiadomienie 16.07.2027).
- Dziś oba projekty są w **tym samym repozytorium `snn_separation`**, a ponadto `plos_cb_draft.tex` w Discussion wspomina o towarzyszącym artykule ML.

**Rekomendowane rozwiązanie (proste i w 100% bezpieczne):**
1. Prywatne repo robocze `snn_separation` zostaje **prywatne** aż do decyzji ECAI (lipiec 2027).
2. Dla **Publikacji 1 (PLOS CB)** wystawić osobne, czyste publiczne repozytorium (np. `dg-pattern-separation-model`) zawierające wyłącznie: `dg_core/`, `interactive_dg.py`, `e1_regime_map/`, `e2_motif_attribution/`, `calib_exvivo/`, `tests/`, `LICENSE` (BSD-3), `README.md` z jednym poleceniem odtwarzania figur — **bez śladu `e3_sparsity_third_factor/`, `ecai_draft.tex` i `PLAN_PUBLIKACJI.md`**. Na to czyste repo wystawić DOI na Zenodo.
3. Dla **Publikacji 2 (ECAI 2027)** wystawić osobne, **zanonimizowane** repozytorium (np. Anonymous GitHub / zanonimizowane archiwum w Supplementary) zawierające wyłącznie uporządkowany kod serii E5/E6 + `prereg.md` (zanonimizowane z nazwisk, ścieżek `/net/tscratch/people/plgjakubcaputa/...` i nazw grantów `plgdyplomanci...`!).
4. W `plos_cb_draft.tex` **usunąć lub zanonimizować** akapit w Discussion odnoszący się do artykułu ML (przynajmniej na czas recenzji ECAI, tzn. do lipca 2027 — później w rewizji PLOS CB można go dopisać z cytowaniem).

---

## 6. Proponowany, realistyczny harmonogram (grudzień 2026 – maj 2027)

Zamiast mieszać oba projekty codziennie, lepiej pracować w krótkich, celowanych blokach z ochroną sztywnego terminu ECAI:

| okres | priorytet główny | zadania konkretne |
|---|---|---|
| **Koniec grudnia 2026** | Domknięcie bieżących obliczeń + lektura 1. draftu | Wysłać maila do prof. Błasiak; zebrać wyniki `p4b` (już w kolejce) i `pilot_e63_robust.py` (wysłany); przeczytać `plos_cb_draft.tex` i poprawić rozjazdy po P2; posprzątać plik `&1` i zarchiwizować stare plany. |
| **Styczeń 2027** | **Blok eksperymentalny** (klaster dla PLOS + E6 dla ECAI) | **PLOS:** P5 ($N_{GC}=2000$) i P6 (LIF/AdEx) + włączenie wyników P4 do tekstu. **ECAI:** jeśli `pilot_e63_robust.py` przejdzie kontrole → prereg + potwierdzający przebieg E6.2/E6.6; pierwsza kompilacja obu `.tex` na Overleafie (pomiar stron ECAI!). |
| **Luty 2027** | **Zamrożenie wyników obu prac** | **ECAI:** przeniesienie na szablon ECAI 2027 (jak wyjdzie), zamknięcie TODO bibliograficznych, skrócenie do 7 stron, przygotowanie anonimowego repo. **PLOS:** dopisanie P4–P6 do Results i Discussion, wklejenie P8 jako S1 Table, dodanie 5-punktowej checklisty. |
| **Marzec 2027** | **Finalizacja ECAI + pakietowanie PLOS** | **ECAI:** uwagi promotora, pełny przegląd anonimizacji (brak nazwisk, brak ścieżek PLGrid w kodzie), gotowy PDF na koniec marca. **PLOS:** P7 — wydzielenie czystego repo biologicznego, BSD-3, `make figures`, Zenodo DOI. |
| **Kwiecień 2027** | **Wysyłka ECAI** | **26.04:** abstrakt ECAI 2027; **30.04:** pełny artykuł ECAI 2027 + Supplementary. |
| **Maj 2027** | **Wysyłka PLOS CB** | Ostatnie szlify na szablonie PLOS, ewentualne wpięcie danych prof. Błasiak (jeśli dotrą), wysyłka PLOS CB. |

---

## 7. Dodatkowe obserwacje techniczne (notatki dla agenta roboczego)

Poniższe uwagi wynikają bezpośrednio z przeglądu kodu i draftów na commicie `f274a06` — warto je uwzględnić w kolejnych krokach:

### 7.1 `plos_cb_draft.tex` i `make_article_figures.py` (konkretne rozjazdy po P2)
1. **Abstract i Author Summary** wciąż zawierają wycofaną tezę sprzed P2 (*„reproduces the effect of gabazine only if the drug also lowers tonic inhibition”*). Trzeba je przepisać pod wynik P2 (dwa nierozstrzygnięte warianty A i B na 7 parach komórek).
2. **Podsekcja *A prospective prediction*** podaje liczby tylko dla Wariantu A (×1.82, $R_w$: 0.42 → 0.75, $R_b$: 0.32 → 0.57), mimo że w sekcji *Identifiability* zapowiada podanie przewidywań dla obu wariantów. Dopisać Wariant B obok A także w tekście głównym i w `tab:slice`.
3. **Figura `fig7-slice.png` (panel c):** powstała przed P2 (pokazuje podział „z blokiem tonicznym vs bez” przy założeniu 30% bloku fazowego). W świetle P2 taki wykres może zmylić recenzenta — warto dodać na panelu (c) albo jako osobny znacznik wariant 71% bloku fazowego bez tonicznego (lub profil straty z P2).
4. **Akapit *Unstructured and structured inhibition* w Discussion:** odwołuje się do towarzyszącego manuskryptu ML. Na czas podwójnie ślepej recenzji ECAI (do 16.07.2027) usunąć to odesłanie lub zostawić wyłącznie ogólne zdanie bez linkowania do „companion study”, aby uniknąć de-anonimizacji ECAI.
5. **S1 Table:** wstawić gotową tabelę z `article/P8_tabela_testow.md` (i zweryfikować liczby z części B względem plików `.npz` przed wysłaniem).

### 7.2 `experiments/calib_exvivo/p4_info.py` (miary informacyjne Birda 2024)
1. **Stabilność estymatora obciążenia (`N_SHUF = 5`):** w `info()` tablica łączna ma $32 \times 32 = 1024$ koszyki; przy binie 100 ms liczba próbek wynosi $60/0.1 \times 5 = 3000$ (stosunek próbki/koszyki ≈ 3:1), więc surowe obciążenie jest spore. Podniesienie `N_SHUF` w fazie `--analyze` (np. do 20–50) kosztuje ułamek sekundy względem symulacji Brian2, a zmniejszy wariancję estymatora $I$ i `redundancy`.
2. **Binarność słów przy dużych binach:** `words()` ustawia bit na `1` dla ≥1 spajku w oknie (nie zlicza wielokrotnych spajków w oknie 50–100 ms przy 6 Hz). Warto to jawnie opisać w sekcji Methods jako jedną z różnic implementacyjnych (obok kodu przestrzennego i ze znakiem $R_X - R_Y$).

### 7.3 `experiments/e3_sparsity_third_factor/pilots/pilot_e63_robust.py` (trop E6.6 — odporność na kwantyzację i szum wag $L$)
1. **Uwaga na skalę kwantyzacji w `quant()`:** obecna funkcja kwantyzuje całą macierz $M = I + L$ jedną globalną skalą `M.abs().max()`. Jeśli przekątna $M_{ii}$ jest istotnie większa od wyrazów pozaprzekątnych, krok kwantyzacji synaps bocznych jest zawyżony. W teście potwierdzającym E6.6 warto sprawdzić **dwa warianty**: kwantyzację globalną całej macierzy $M$ oraz kwantyzację **oddzielnie dla części pozaprzekątnej $L_{ij}$** (i/lub per-row, co pasuje do lokalnej reguły $p_i = c/r_i$).
2. **Uwaga na brak przecieku dokładnej odwrotności do `sig`:** w `pilot_e63_robust.py` kwant `sig` jest wyliczany przez `torch.linalg.solve(Am, ...)` z niezaszumionej macierzy `Am`. Jeśli E6.6 wejdzie do tekstu jako wynik główny, w przebiegu potwierdzającym trzeba dopilnować, by skala kwantu nie korzystała z dokładnej odwrotności `Am` (albo wyraźnie sprawdzić, czy z jednolitym/lokalnie szacowanym kwantem efekt utrzymuje się identycznie).
3. **Konflikt jawności repozytoriów (do zaplanowania przed P7):** podczas tworzenia anonimowego repozytorium dla ECAI (i osobnego publicznego repo dla PLOS CB) wyczyścić wszystkie ścieżki typu `/net/tscratch/people/plgjakubcaputa/...`, nazwy grantów `plgdyplomanci...` oraz usunąć śmieciowy plik `experiments/e3_sparsity_third_factor/&1`.

---

## 8. Przygotowanie do wspólnego czytania pierwszej publikacji

Oba drafty są już lokalnie w katalogu `article/`:
1. **Artykuł biologiczny (PLOS CB):** `article/plos_cb_draft.tex`
2. **Artykuł ML (ECAI 2027):** `article/ecai_draft.tex`

Kiedy będziesz gotowy, napisz, od którego zaczynamy (i którą sekcję bierzesz na warsztat) — mogę iść z Tobą akapit po akapicie, tłumaczyć równania, pojęcia neurobiologiczne/matematyczne, a przy okazji od razu wyłapywać miejsca do poprawki redakcyjnej.
