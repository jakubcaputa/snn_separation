# Plan dwóch publikacji — stan, research, eksperymenty

*Utworzono 2026-11-12. Dokument wejściowy do rozmowy z promotorem. Zastępuje plan z `archive/docs/plan_ecai.md`
(tam zostaje historia E4.0–E4.1c).*

**Dwa cele:**
1. Artykuł biologiczny o narzędziu i modelu DG do badania separacji wzorców → PLOS Computational Biology. Draft: [plos_cb_draft.tex](plos_cb_draft.tex).
2. Artykuł ML wykorzystujący mechanizm separacji wzorców w SNN → ECAI 2027, a przy bardzo dobrych wynikach ICML 2027. Draft: [ecai_draft.tex](ecai_draft.tex).

---

## Powrót do pracy — 2026-12-09 (najpierw przeczytać to)

Od 2026-11-15 nic nie liczono ani nie zmieniano. Zmiany od 2026-11-12 (34 pliki) **nie są zacommitowane**.

**ECAI 2027 — nowe fakty z oficjalnej strony** (ecai2027.org/calls/main-track.html, odczyt 2026-12-09):
abstrakt (obowiązkowy, z pełną listą autorów) **26.04.2027**, artykuł **30.04.2027** (23:59 AoE); system zgłoszeń od 14.02.2027;
**7 stron + 2 strony bibliografii**; **podwójnie ślepa recenzja** (anonimowy PDF i materiały dodatkowe, bez podziękowań); szablon ECAI 2027 jeszcze nieopublikowany;
konferencja stacjonarna, Ateny 2–7.10.2027; powiadomienie 16.07.2027.

**Plan na najbliższe tygodnie:**

| kiedy | ECAI (artykuł ML) | PLOS CB (artykuł biologiczny) | inne |
|---|---|---|---|
| grudzień | rozmowa z promotorem: tytuł, współautorzy, czy rezygnujemy z ICML; bibliografia (12 TODO); kompilacja na Overleaf | kryteria P1, P3 do `calib_exvivo/README.md`, uruchomienie P1, P3; P8 (tabela testów) | commit zaległych zmian; mail do prof. Błasiak (`korespondencja/2026-12-09_mail_blasiak_draft.md`) |
| styczeń | skrócenie do 7 stron (anonimizacja: autorzy, URL repozytorium, autocytowanie w 3. osobie); uwagi promotora | wyniki P1/P3 → przepisanie Results; P2, P4 | spotkanie z prof. Błasiak (jeśli się zgodzi) |
| luty | przeniesienie na szablon ECAI, gdy wyjdzie; anonimowe repozytorium z kodem | P5, P6 | |
| marzec | ostatnie poprawki; materiały dodatkowe (dodatek A, B) | P7 (licencja, DOI) — wymaga decyzji o upublicznieniu repo; pełny tekst | |
| kwiecień | **abstrakt do 26.04, artykuł do 30.04** | wysyłka (kwiecień–maj; poślizg ok. 1–2 miesięcy względem planu z sek. 2.4) | |

**Stan PLOS 2026-12-10:** P1 zrobione (werdykt „częściowo”: kolejność i kierunek separacji tak, poziom R_w nie), P3a/P3b zrobione (przy wyrównanym odsetku aktywnych brak efektu hamowania fazowego — efekt z E1xs2 znika),
P8 w szkicu (`article/P8_tabela_testow.md`). Po drodze dwa błędy odczytu danych Madara (jednostki; przypisanie plików po samej nazwie) — poprawione; **cel FS 8.4 Hz w kalibracji był błędny** (prawdziwe FS: 17.7 Hz w innym protokole).
Wyniki w `experiments/calib_exvivo/README.md` (sekcje „Druga poprawka odczytu”, „Wynik P1”, „Wynik P3a i P3b”) i w `plos_cb_draft.tex`. Następne: P2 (z usunięciem członu FS ze straty kalibracji), P4.

**Decyzje dla użytkownika i promotora (nowe):**
1. ICML 2027 (koniec stycznia): rekomenduję **rezygnację** — materiał jest solidny, ale nie „bardzo dobry” w sensie ICML (przełącznik trybu nie przeszedł kryterium, interneuronów nie umiemy uczyć w jednym przejściu), a termin zjadłby grudzień–styczeń potrzebny na PLOS.
2. Mail do prof. Błasiak: nowy szkic z akapitem o kierunku z części ML i prośbą o spotkanie; czy ujawniać ten kierunek przed wysłaniem do ECAI (recenzja podwójnie ślepa — prywatny mail jej nie narusza, ale to decyzja promotora).
3. Trzeci artykuł: plan zakłada dwa (PLOS + ECAI). Jeśli potrzebny trzeci, naturalny kandydat to wyniki negatywne o rzadkości i cztery kontrole (dziś dodatek A draftu ECAI) jako artykuł warsztatowy — nie planowany.

### Plan od 2026-12-20 (aktualny — zastępuje tabelę powyżej)

**Zasady** (z oceny użytkownika, przyjęte): (1) ECAI: po E6.9 **koniec nowych eksperymentów**, tylko redakcja; wyjątek wymaga decyzji użytkownika. (2) PLOS: tylko P7 i uwagi współautorów.
(3) Nic dużego do draftu bez kompilacji. (4) `snn_separation` zostaje prywatne do decyzji ECAI (16.07.2027); PLOS dostaje osobne repozytorium bez plików ML.
Tropy z oceny, które są już zamknięte: odporność na 8 bitów i szum jako zaleta impulsów (**wycofane**, E6.2b i E6.3), LIF (E6.2, potwierdzone), rachunek kosztów (w drafcie).

| kiedy | ECAI | PLOS CB |
|---|---|---|
| do końca grudnia | E6.9 w drafcie (Limitations iv, dodatek F; H-N1 nie przeszło); **eksperymenty zamrożone** | uwagi użytkownika po lekturze; mail do prof. Błasiak |
| styczeń | uwagi promotora. Wolnych stron **nie zapełniamy na siłę** (decyzja 2026-12-20): coś dochodzi tylko wtedy, gdy wzmacnia artykuł; pierwszy kandydat to tabela „rzadkość a dekorelacja” z dodatku A | współautorzy, finansowanie; P7: osobne repo, licencja, jedno polecenie odtwarzające rysunki |
| luty–marzec | szablon ECAI, gdy wyjdzie (zgłoszenia od 14.02); anonimowe repozytorium; materiały dodatkowe | szablon PLOS, DOI, wysyłka, jeśli współautorzy gotowi |
| kwiecień | **abstrakt 26.04, artykuł 30.04** | — |

**Kompilacja 2026-12-20** (tectonic, poza repo): ECAI ok. 4.5 strony tekstu + ok. 1.6 strony bibliografii w szablonie zastępczym; PLOS 18 stron. PLOS wcześniej **nie kompilował się** (brak `\molar`) — poprawione.
**Casco-Rodriguez i in. (arXiv 2611.29888) przeczytane w całości:** wyuczone RNN z szumem, próbkowanie Langevina, odtwarzanie wspomnień; bez układów liniowych i tempa zbieżności, więc nie podważa Theorem 1.
Z ich bibliografii wynikło ważniejsze: dynamikę drugiego rzędu w obwodach z hamowaniem opisali już Aitchison i Lengyel 2016 (Hamiltonian Monte Carlo) — **nie piszemy, że jest nowa**; nowe jest zastosowanie, ograniczenie ze znaną dolną granicą i impulsy stopniowane.
**Aplikacja (2026-12-20):** nowy tryb „Skrawek: gabazyna” (`slice_mode.py`; model wprost z `dg_core`, wszystkie sweepy w jednej symulacji: `exvivo.run_protocol_batched`), suwak FS→HMC, poprawiona tabela bilansu hamowania.
Na protokole Madara R_in 0.75 i sieci 0 nowy przebieg daje A: ×1.73, R_w 0.43 → 0.76, R_b 0.33 → 0.57; B: ×1.57, 0.63, 0.47 (zapisane przewidywania z trzech sieci: ×1.82, 0.42 → 0.75, 0.32 → 0.57; ×1.62, 0.61, 0.47). Ustawienia domyślne trybu populacji bez zmian co do bitu; 20 testów przechodzi.
**Skrypt objaśniający metodę ECAI (2026-12-22):** `article/demo_ecai_metoda.py` → `article/demo_ecai/*.png` (poza gitem), ok. 30 s na CPU. Wyszło przy nim: L ma wagi obu znaków (ok. połowa ujemnych, czyli pobudzenie) — dopisane do Limitations (iii) draftu.
**Porządki (2026-12-20):** dokumenty historyczne w `archive/docs/`, linia LIF w `archive/lif_2026-07/`, skrypty powłoki E3 w `runners/`, niewysłane szkice maili w `korespondencja/archiwum/`.

### PLOS — stan 2026-12-20: draft zaktualizowany po P1–P6

Nowy tytuł „What pattern separation scores measure: activity, reliability and uneven inhibition…”. Teza: hamowanie fazowe o losowych połączeniach nie poprawia separacji przy wyrównanym odsetku aktywnych, a w sieci 2000 GC ją pogarsza przez nierówne hamowanie; pozorna poprawa pochodzi z ciszy albo z niepowtarzalnych odpowiedzi.
Doszły: fig. 9 (`make_plos_fig_scale.py`), miary informacyjne, oba warianty gabazyny (tekst, tabela, S2 Text), 5-punktowa lista raportowania, S1 Table. Usunięte: odesłanie do artykułu ML. Fig. 7c z blokiem 71% zrobiona; numery usunięte z obrazków. **Zostaje:** P7 (osobne publiczne repo, licencja, DOI), autorzy i finansowanie, szablon PLOS.

### ECAI — stan 2026-12-20: draft przebudowany

`ecai_draft.tex` napisany od nowa wokół przyspieszonego odtwarzania: tytuł „Analytic Continual Learning in a Hundred Steps…”, Theorem 1 (√κ, ograniczenie osiągane), tabela główna na 5 zbiorach, rys. 2 (`make_ecai_fig_acceleration.py`), ok. 2800 słów tekstu głównego; stare wątki w dodatkach A–E.
Autorzy zanonimizowani. Poprzednia wersja: commit `f274a06`. Dodatkowy wynik opisowy (`run_e67_curves.py`): gradienty sprzężone dochodzą do tej samej dokładności w tej samej liczbie kroków, ale potrzebują iloczynów skalarnych po całej warstwie.
**Zostaje:** (1) ~~kompilacja~~ zrobiona; (2) ~~przegląd literatury~~ zrobiony; (3) ~~test szumu wag E6.9~~ zrobiony; (4) opcjonalnie mniej komunikatów (kwant 0.03 + tłumienie), przyspieszenie z interneuronami; (5) ~~bibliografia~~ kompletna; (6) anonimowe repozytorium; (7) szablon ECAI, gdy wyjdzie.

### ECAI — nowa oś artykułu (2026-12-19, po E6.7)

**Proponowana teza:** lokalny obwód hebbowski dochodzi do analitycznego rozwiązania uczenia ciągłego w ok. 100 krokach wymiany krótkich impulsów, bo hamowanie zwrotne z jedną dodatkową zmienną na jednostkę (bezwładność) zbiega jak √κ, a dolną granicę widma zna z samej konstrukcji.
| filar | stan |
|---|---|
| Równoważność z regresją grzbietową (Prop. 1) | jest |
| Dokładne ograniczenie zbieżności √κ (nowe Prop. 2 zamiast Richardsona) | dowód jest, sprawdzony numerycznie |
| Impulsy stopniowane, 100 kroków = wynik dokładny, 5 zbiorów | **potwierdzone** (E6.7); wariant z ciaśniejszym twierdzeniem liczy się (E6.7h) |
| Wyższość nad metodami uczonymi lokalnie | liczy się (E6.8) |
| W pełni lokalna skala impulsu; wersja ±1 / LIF jako wariant ubogi sprzętowo | potwierdzone (E6.2, E6.2b) |
| Co nie pomaga: rzadkość; przełącznik trybu umiarkowanie | jest; skrócić |
**Wypada:** teza o 8 bitach i odporności, stare Prop. 2, rys. 2 (nowy: dokładność wobec liczby kroków dla trzech wersji). **Do zacytowania:** stacjonarna iteracja drugiego rzędu (Polyak; Golub i Varga), dopasowanie liniowe na Loihi 2 (arXiv 2508.09466), RLS dla SNN (Front. Neuroinform. 2023), F-OAL (arXiv 2403.15751) — sprawdzić w źródłach.

### Ocena repozytorium i publikacji (`OCENA_REPO_I_PUBLIKACJI.md`, 2026-12-19) — co przyjmujemy

| uwaga | rozstrzygnięcie |
|---|---|
| Abstract, Author Summary i „A prospective prediction” w PLOS sprzeczne z P2 | **słuszne, przeoczenie** — poprawić przy najbliższej edycji draftu (po lekturze użytkownika); wariant B także w tekście, `tab:slice` i fig. 7c |
| Publiczne repo dla PLOS odsłania ECAI | **słuszne co do zasady** — osobne repozytoria: publiczne dla PLOS, anonimowe dla ECAI. Pilniejsze niż w ocenie: obecne repo ma 121 plików ML na GitHubie; **sprawdzić, czy jest prywatne**. „Złamie recenzję” za mocne: ECAI nie wyklucza pracy za nieanonimowy preprint |
| Usunąć odesłanie do artykułu ML z Discussion PLOS | przyjęte, do czasu decyzji ECAI |
| 5-punktowa lista raportowania separacji w Discussion | **przyjęte**, dobry pomysł; dopisać punkt o skali i o nierównym hamowaniu (P5b) |
| P2 jako atut (model wskazuje rozstrzygający pomiar) | przyjęte |
| E6.6 jako „killer result” | **nieaktualne** — kontrole to obaliły (przerwana dynamika liniowa i dodatkowa przekątna równie dobre, W najodporniejsze). Zostaje węższe H-L3 |
| Kwantyzacja `quant()` jedną skalą | dotyczy R i W, nie A; wykryło nierówne traktowanie RLS → kontrola E6.2b |
| Skala kwantu z dokładnej odwrotności | **słuszne i ważne** („lokalna reguła” nie była w pełni lokalna) → kontrola E6.2b |
| Kompilacja LaTeX jak najwcześniej, budżet 7 stron | przyjęte; wymaga Overleafa (użytkownik) |
| TMLR jako plan B | tylko plan B po ewentualnym odrzuceniu; **użytkownik 2026-12-19: ECAI jest celem** |
| Praca w blokach, ECAI z priorytetem III–IV, PLOS w maju | przyjęte |
| Sprzątanie: plik `&1`, stare plany do archiwum | do zrobienia po zgodzie użytkownika |

### Plan podniesienia wartości artykułu ECAI — seria E6 (2026-12-18; decyzja użytkownika: ECAI i PLOS równolegle)

**Cel:** odpowiedzieć na „to jest RLS z historią”. Nie da się tego zrobić lepszą dokładnością (rozwiązanie jest to samo), więc szukamy własności, których postać z zapisaną odwrotnością (RLS/ACIL) nie ma,
i realizmu, o który zapyta recenzent SNN. Zasada jak dotąd: pilot na walidacji → kryteria w `prereg.md` → przebieg potwierdzający; wynik negatywny też raportujemy.

| # | eksperyment | co daje artykułowi | koszt | status |
|---|---|---|---|---|
| **E6.1** | **λ jako wzmocnienie hamowania przy odtwarzaniu.** L = C/λ, więc regularyzację można zmieniać bez ponownego uczenia (RLS ma λ wbudowane w odwrotność). Czy jedna homeostatyczna nastawa (bez etykiet) zastępuje strojenie λ na każdym zbiorze, N i etapie? Odniesienia: λ strojone, jedno λ dla wszystkich, GCV | kandydat na **nowy wynik główny**: trzeci czynnik jako wzmocnienie, brak strojenia na zbiór, brak załamania przy n ≈ N | 1–2 dni | pilot w kolejce |
| **E6.2** | **Neurony LIF** (przeciek) przy odtwarzaniu + opóźnienie hamowania, szum wag, kwantyzacja do 8/6/4 bitów | zamyka „to nie są neurony LIF” i „zbyt sterylny model”; kwantyzacja = argument sprzętowy | 1–2 dni | pilot w kolejce |
| **E6.3** | Kodowanie impulsami symulowanych LIF zamiast liczb Poissona; całość LIF od początku do końca (CIFAR-100, SHD) | „spiking” w tytule obronione w całości | 1 dzień | po E6.2 |
| **E6.4** | Rachunek kosztu: operacje synaptyczne i pamięć wobec RLS/RanPAC | recenzent o to zapyta; **wynik jest dla nas niekorzystny przy odtwarzaniu** i trzeba go podać samemu | pół dnia | szacunek niżej |
| **E6.5** | Weryfikacja liczb RanPAC bez fazy 1 w Tabeli 1 / A4 | zamienia lukę w argument | godzina | **zrobione 2026-12-18** (tekst od użytkownika), niżej |

**E6.4, szacunek (N = 10 000, C = 100, z istniejących wyników):** odtworzenie jednego obrazu to ok. 12 impulsów × 10⁴ jednostek × 10⁴ synaps ≈ 1.2·10⁹ operacji; gotowy klasyfikator ridge: N·C = 10⁶ mnożeń.
Uczenie na jednej próbce: N² = 10⁸ (tyle samo rzędu co aktualizacja RLS), bez odwracania macierzy (N³ = 10¹²). Obwód jest więc ok. 1000× droższy przy odtwarzaniu niż zapisany klasyfikator;
zysk to lokalność i brak odwrotności, nie energia. **Nie wolno pisać o „energooszczędności”.** Interneurony (k = 1000) zmniejszają liczbę synaps 5 razy.

**E6.5, wynik (Tabela 1 RanPAC, ACC końcowa, T = 10, M = 10 000; nasze: ViT IN-21k, N = 10 000):**

| | RanPAC pełny | RanPAC bez fazy 1 | nasz obwód | RanPAC bez projekcji i fazy 1 | nasz, N = 0 | NCM RanPAC / nasz |
|---|---|---|---|---|---|---|
| CIFAR-100 | 0.922 | 0.890 | **0.900** | 0.870 | 0.881 | 0.834 / 0.862 |
| ImageNet-R | 0.779 | 0.718 | 0.691 | 0.676 | 0.655 | 0.612 / 0.563 |
| CUB-200 (**inny podział**: 9430 / 2358 wobec naszych 5994 / 5794) | 0.903 | 0.887 (A4: 0.899) | 0.885 | 0.868 | 0.866 | 0.851 / 0.865 |

Luka na ImageNet-R jest już w samych cechach (NCM niżej o 0.05), nie w obwodzie. **Trzy rzeczy z tego artykułu osłabiają nasze roszczenia i są teraz w tekście:** RanPAC przechowuje te same sumy (G, C),
sam zauważa niezależność od kolejności i sam nazywa odwrotność dekorelacją prototypów. Dodatkowo: stałe λ = 100 daje u nich 0.888 (Tabela A5) wobec 0.890 ze strojeniem, więc „jedno λ wystarcza” (pilot E6.1) nie jest nową obserwacją;
a ponieważ RanPAC trzyma G, a nie odwrotność, λ może zmieniać przy odtwarzaniu — argument „λ bez ponownego uczenia” działa tylko wobec ACIL/RLS.

**Czego nie robimy i dlaczego:** odtwarzanie impulsowe z interneuronami (układ siodłowy, niepewna zbieżność); współczynnik zapominania (zmienia tezę); nowe zbiory DVS (wymagają wytrenowania sieci SNN jako ekstraktora; wrócić, jeśli E6.1 nie wyjdzie).

**Po pilotach (2026-12-18, `wyniki_szczegolowe.md` sek. 16):** E6.1 **odpada jako wynik główny** (jedno stałe λ = 316 lepsze od każdej reguły homeostatycznej; strata 0.0013 Ā do strojonego).
**E6.6 też odpadł (pilot kontrolny, 2026-12-18 wieczór):** przerwana dynamika liniowa i dodatkowa regularyzacja są tak samo odporne, a gotowy klasyfikator prawie nic nie traci. W kolejce przebieg potwierdzający LIF (prereg 8.14): realizm, nie nowa teza. **Artykuł ECAI nie ma więc na razie nowego wyniku głównego; szanse bez zmian (ok. 1/3–2/5).**
*(Zapis pierwotny:)* kandydat E6.6 — odporność odtwarzania impulsowego na błąd wag hamujących:** przy wagach 8-bitowych i N = 10 000 dokładne rozwiązanie spada do 0.02, sieć LIF ma 0.66; przy szumie 20% 0.01 wobec 0.63.
Warunek użycia: kontrole w `pilots/pilot_e63_robust.py` (dodatkowa przekątna, dynamika liniowa z przerwaniem i przeciekiem, zaszumiona odwrotność RLS, zaszumiony klasyfikator W). Potem prereg i potwierdzenie na zbiorze testowym.

**Bramka (pierwotna, rozstrzygnięta: E6.1 nie przechodzi):** po pilotach. Jeśli jedna nastawa traci ≤ 0.01 Ā do λ strojonego na zbiorach, na których jej nie dobierano → E6.1 do tekstu głównego i streszczenia. Jeśli nie → E6.1 w dodatku, a ciężar na E6.2–E6.3.

### Recenzja draftu ECAI „w stylu recenzenta” (wklejona przez użytkownika 2026-12-09) — ocena krytyczna

Ogólnie trafna; zgadza się z naszą recenzją wewnętrzną (dodatek R). Rozstrzygnięcia:

| punkt recenzji | ocena | co robimy | koszt | kiedy |
|---|---|---|---|---|
| „RLS/ACIL w biologicznym opakowaniu” | **trafne, główne ryzyko** | przepisać wstęp i Related Work: wkład = realizacja bez odwracania macierzy, lokalna reguła impulsowa z progiem homeostatycznym, testy hipotez (tryby vs rzadkość); Prop. 2 jako uwaga, nie „wynik” (to podręcznikowe oszacowanie) | 1–2 dni tekstu | styczeń |
| „Spiking Layer” w tytule obiecuje za dużo | trafne | zmiana tytułu na np. „…in a Dentate-Gyrus-Like Layer with Spiking Recall” — **decyzja użytkownika** | — | styczeń |
| K⁻¹ w interneuronach niewyjaśnione | trafne | akapit: K⁻¹ liczy rekurencyjne hamowanie między interneuronami (k × k zamiast N × N), uczciwie: to wciąż odwracanie, tylko mniejsze | pół dnia | styczeń |
| rozbieżności 2·10⁻³ (MNIST, CUB, ImageNet-R) | trafne, tanie | uwarunkowanie A i porównanie dwóch rozwiązań zamkniętych (Cholesky vs rozkład własny); jeśli różnica tego samego rzędu — jedno zdanie | pół dnia | styczeń |
| wiersz „bez hamowania” w tab. 1 ze starego λ | **nietrafne** | czytnik S = XᵀT nie zależy od λ (`run_e52.py:83`, `Hte @ S`), więc ten wiersz nie zależy od reguły wyboru λ — dopisać przypis | minuty | styczeń |
| 0.703 (10 ziaren) vs 0.704 (5 ziaren) | trafne, drobne | jasne oznaczenie „dokładne rozwiązanie na tych samych ziarnach” w tabelach impulsowych | minuty | styczeń |
| luka do RanPAC na IN-21k | **trafne i tanie do zamknięcia** | RanPAC podaje ablację „bez fazy 1” (bez adaptacji sieci). Wg streszczenia artykułu (**liczby niezweryfikowane — sprawdzić Tabelę 1 i A4 w PDF**): ACC końcowa CIFAR-100 0.890, ImageNet-R 0.718, CUB 0.887 (albo 0.899 w A4); bez projekcji: 0.870 / 0.676 / 0.868. Nasze (E5.2f, N = 10 000 / bez ekspansji): 0.900 / 0.691 / 0.885 i 0.881 / 0.655 / 0.866. Jeśli się potwierdzi: na CIFAR-100 i CUB jesteśmy na poziomie RanPAC bez fazy 1, luka w Ā to adaptacja sieci; ImageNet-R 0.02–0.03 niżej (do wyjaśnienia: przetwarzanie obrazów, wybór λ po zadaniu). Uruchamianie kodu RanPAC niepotrzebne, a zgodność „do trzeciego miejsca” jest nierealna (inne przetwarzanie obrazów) | godzina | styczeń |
| za mało wykresów | trafne, ale **limit 7 stron** | jeden wykres zbieżności (ACC i błąd stanu vs T, ograniczenie z Prop. 2, impulsy na jednostkę) **zamiast** tabeli impulsowej, nie obok niej; dane już są (E5.4b, E5.7) | 1 dzień | luty, po kompilacji i pomiarze długości |
| higiena formalna, anonimizacja | trafne | było w planie | — | luty–marzec |
| odporność: szum w L, opóźnienie hamowania o 1 krok | rozsądne, drugorzędne | mały eksperyment z prereg, jeśli zostanie czas | 1–2 dni | luty |
| odtwarzanie impulsowe z interneuronami | **ostrożnie** | układ jednostki + interneurony z K⁻¹ to układ siodłowy, nie dodatnio określony — lokalna reguła strzelania nie ma gwarancji zbieżności; to problem badawczy z niepewnym wynikiem | kilka dni, ryzyko | tylko jeśli luty–marzec pozwolą |
| współczynnik zapominania | poza zakresem | zostaje w ograniczeniach | — | — |

Recenzja pomija dwie rzeczy: **limit 7 stron** (draft po dodaniu rysunku jest raczej dłuższy — trzeba zmierzyć po kompilacji, zanim dodamy cokolwiek) i to, że **wszystkie poprawki ECAI mieszczą się w styczniu–lutym**, więc nie kolidują z P1–P3 do artykułu PLOS (grudzień).

---

## 0. Najważniejsze ustalenia tej analizy

1. **Termin ECAI 2027: abstrakt 26 kwietnia, artykuł 30 kwietnia 2027** (aktualizacja 2026-12-09 wg ecai2027.org/calls/main-track.html; w listopadzie strona podawała 14 kwietnia). Ateny, 2–7 października 2027.
   W styczniu są inne terminy: IJCAI 2027 (abstrakt 4 stycznia, artykuł 11 stycznia) i ICML 2027 (oficjalnego ogłoszenia jeszcze nie ma;
   serwisy z terminami podają 22–29 stycznia). Mamy więc 5 miesięcy na ECAI, a styczeń jest terminem tylko dla wariantu ICML.
2. **Dotychczasowa linia ML („sterowanie rzadkością sygnałem nowości”) nie da artykułu pozytywnego.** Po kontroli momentu (E4.1b, E4.1c)
   nie ma spójnego efektu nowości, a zasadę kierunku z E3 wycofaliśmy.
3. **Na naszych cechach CIFAR-100 metody, które z konstrukcji nie zapominają, biją wszystko z E4.0** (pilot, sek. 3.2):
   prototypy 0.56, SLDA 0.64, losowa ekspansja + ridge 0.70, wobec BiC 0.56 i ER 0.54 z buforem. Dalsze poprawianie czytników
   uczonych gradientowo nie ma sensu jako teza artykułu.
4. **Samo rozrzedzenie kodu nic nie daje prototypom** (0.55–0.56, tyle co bez ekspansji), **a dekorelacja cech daje 8–14 pp.**
   To wskazuje, która część „separacji wzorców” jest użyteczna.
5. **Dekorelację da się uczyć lokalnie i ciągle** (pilot, sek. 3.2): hamowanie boczne z regułą anty-hebbowską, bez etykiet, jedno przejście,
   plus prototypy hebbowskie daje 0.639 wobec 0.558 bez dekorelacji i 0.649 dla dokładnego SLDA. W literaturze nie znalazłem tego połączenia
   w uczeniu ciągłym; praca o SNN na Loihi 2 (CLP-SNN) sama podaje stratę 6.2 pp do SLDA.
6. **Artykuł biologiczny ma 8 zastrzeżeń z recenzji wewnętrznej; 5 z nich da się zamknąć obliczeniami na klastrze** (sek. 2.3), bez czekania na dane zespołu prof. Błasiak.

Punkty 3–5 pochodzą z pilotaży eksploracyjnych z 2026-11-12 (jedno ziarno, η wybrane na zbiorze testowym). To przesłanki do planu, nie wyniki.

---

## 1. Co jest w repozytorium

| wątek | stan | wartość dla publikacji |
|---|---|---|
| Model DG (`dg_core`, Brian2; 200 GC, 20 FS, 10 HMC) i aplikacja `interactive_dg.py` | działa, 20 testów | rdzeń artykułu biologicznego |
| E1, E1′, E1″, E1‴, E2, 1A (reżim z tłem) | zamknięte | wyniki metodologiczne: optimum podąża za progiem analizy, kontrole zawodzą w przeciwne strony, atrybucja motywów mierzy aktywność |
| Kalibracja ex vivo v1–v4 (dane Madara, 110 GC, 20 FS, 18 HMC) | zrobiona | kontrola dopasowana; efekt gabazyny tylko z blokiem tonicznym; przewidywanie zapisane 2026-10-27 |
| E1x, E1xs2 (reżim skrawka) | zrobione | „separacja przez szum”; test przestrzenny nierozstrzygający |
| E3.0–E3.22 (rzadkość jako trzeci czynnik) | zamknięte | wynik negatywny + pułapki ewaluacji |
| E4.0 (Split-CIFAR-100, 11 metod odniesienia) | test poprawności 5/5 | środowisko do artykułu ML |
| E4.1, E4.1b, E4.1c (zasada kierunku, kontrola momentu) | zamknięte | zasada kierunku wycofana jako efekt nowości; czwarta pułapka |
| Drafty | `plos_cb_draft.tex` (nigdy nie kompilowany), `ecai_draft.tex` (nowy) | — |

Braki formalne repozytorium pod PLOS: brak pliku licencji, brak instrukcji instalacji i odtworzenia figur jednym poleceniem, brak depozytu z DOI.

---

## 2. Artykuł biologiczny (PLOS Computational Biology)

### 2.1 Typ artykułu — rekomendacja: Research Article

Wymagania sprawdzone na stronie czasopisma:

| typ | wymagania | ocena dla nas |
|---|---|---|
| **Research Article** | oryginalny wkład; bez limitu długości; streszczenie ≤ 300 słów, Author summary 150–200 słów | **rekomendacja** — mamy wyniki, nie tylko program |
| Software | < 3500 słów; oprogramowanie „szeroko przyjęte albo z dużą szansą na przyjęcie”; licencja OSI, dokumentacja, dane testowe, archiwum < 100 MB | ryzykowne: narzędzie nie ma użytkowników, a 3500 słów nie pomieści kalibracji i wyników |
| Methods | metoda „o wyjątkowym znaczeniu” | za mocne kryterium |

Narzędzie zostaje jednym z trzech wkładów artykułu badawczego. Wymogi kodu (licencja, dokumentacja, DOI) i tak obowiązują każdy typ.

### 2.2 Teza i wkłady

> **To, co trzymamy stałe, decyduje o tym, co „robi” hamowanie: analiza separacji wzorców z kontrolą aktywności w modelu DG skalibrowanym do skrawka.**

Nowe względem literatury (Bird i in. 2024 pokazali, że miary nagradzają rzadkość; tego nie powtarzamy jako wyniku głównego):
1. **Wyrównanie odsetka aktywnych komórek i wyrównanie częstotliwości to różne kontrole** i dają różne wnioski o hamowaniu fazowym.
2. **Separacja przez szum:** w miarach czasowych indeks separacji rośnie, gdy odpowiedzi stają się nierzetelne.
3. **Dwie naturalne kontrole (permutacja, losowa projekcja) zawodzą w przeciwne strony**, a kontrola permutacyjna nie zmienia wartości Shapleya.
4. **Kalibracja do skrawka wiąże bilans hamowania tonicznego i fazowego** i daje przewidywanie zapisane przed analizą nowych danych.
5. **Otwarte narzędzie** dzielące implementację z warstwą wsadową, która ustawia aktywność przez kalibrację.

### 2.3 Eksperymenty do zrobienia (P1–P8)

Kryteria każdego eksperymentu zapisujemy w `experiments/calib_exvivo/README.md` przed uruchomieniem, jak dotąd.

| # | eksperyment | które zastrzeżenie recenzji zamyka | koszt | zależy od |
|---|---|---|---|---|
| **P1** | **Walidacja poza próbą na wszystkich nagraniach Madara** (110 GC, 20 FS, 18 HMC): model skalibrowany na 7 komórkach przy R_in = 0.76 przewiduje R_w i R_b dla pozostałych nagrań (inne zestawy wejść; R_in w danych: mediana 0.76, rozstęp ćwiartkowy 0.65–0.88) i przedziałów 10, 20, 50 ms, bez dodatkowego dopasowania; osobno FS i HMC | „model skrawka nie separuje — czy to w ogóle model separacji?”; kalibracja na 7 komórkach | 2–3 dni | dane są w `dataset/` |
| **P2** | **Identyfikowalność wniosku o bloku tonicznym:** profil straty po udziale bloku tonicznego (0–0.5), z ponowną optymalizacją pozostałych parametrów; wariant „silne hamowanie fazowe + blok tylko fazowy 71%” (Stell i Mody); bootstrap po 7 komórkach | „więcej stopni swobody niż celów” | 3–4 dni klastra | — |
| **P3** | **Reżim skrawka przy wyrównanym odsetku aktywnych** (i przy obu wyrównaniach jednocześnie: dwa pokrętła, K i amplituda salwy) | „dwa reżimy, jedna historia”; nierozstrzygający E1xs2 | 2–3 dni | — |
| **P4** | **Miary informacyjne Birda i in.** (informacja wzajemna, transfer entropii, redundancja) dla E1, E1′, kontroli i reżimu skrawka | „wynik zerowy opiera się na jednej mierze” | 4–5 dni (implementacja + przeliczenie) | definicje z artykułu Birda |
| **P5** | **Skala:** kluczowe porównanie przy wyrównanej aktywności i dwie kontrole przy N_GC = 2000 i realistycznych proporcjach komórek | „200 komórek” | 3 dni klastra | — |
| **P6** | **Drugi model neuronu** (LIF albo AdEx dla GC): trzy główne wyniki metodologiczne | odporność na wybór modelu | 2–3 dni | — |
| **P7** | **Oprogramowanie:** licencja BSD-3, instrukcja instalacji, `make figures` odtwarzające wszystkie figury, kontener, depozyt Zenodo z DOI, krótki samouczek dla eksperymentatora | wymogi PLOS | 3–4 dni | decyzja o upublicznieniu repo |
| **P8** | **Tabela wszystkich testów z kryteriami zapisanymi z góry** (w tym nieważny pierwszy test przestrzenny); sekcja o zapłonie do materiałów dodatkowych | statystyka; sekcja eksploracyjna | 1 dzień | — |

Poza naszą kontrolą: dane gabazynowe zespołu prof. Błasiak. Artykuł piszemy tak, żeby ich nie wymagał: przewidywanie jako
zarejestrowane, z jawnym kryterium falsyfikacji. Jeśli dane przyjdą przed wysłaniem, dochodzi porównanie.
**Mail z przewidywaniem nadal nie jest wysłany; ma wartość tylko przed analizą tych danych.**

### 2.4 Kolejność i harmonogram

| kiedy | co |
|---|---|
| listopad | P1, P3 (zmieniają twierdzenia, więc najpierw), P8 |
| grudzień | P2, P4 |
| styczeń | P5, P6; przepisanie Results pod nową tezę |
| luty | P7; kompilacja na szablonie PLOS; uwagi promotora i współautorów |
| marzec 2027 | wysłanie |

### 2.5 Ocena szans

„Bezproblemowo” nie mogę obiecać: recenzja wewnętrzna dała „major revision, bliżej odrzucenia”. Po P1–P5 główne zastrzeżenia są zamknięte
i artykuł ma realistyczną ścieżkę (typowo: major revision → akceptacja). Największe ryzyka:
- P1 może pokazać, że model nie odtwarza zależności od R_in. Wtedy sekcja o skrawku ogranicza się do jednego punktu kalibracji.
- P3 może dać inny wniosek niż E1′. To też wynik (wzmacnia wkład nr 1), ale wymaga przepisania narracji.

---

## 3. Artykuł ML (ECAI 2027; ICML 2027 warunkowo)

### 3.1 Co pokazał research

| praca | co robi | znaczenie dla nas |
|---|---|---|
| RanPAC (NeurIPS 2023) | zamrożony model + losowa projekcja z nieliniowością + prototypy z dekorelacją (macierz Grama) | główna metoda odniesienia; dekorelacja jest tam kluczowa |
| Fly-CL (ICLR 2026) | rzadka losowa ekspansja (10 000), top-k (30%), ridge strumieniowy; ResNet-50 na CIFAR-100: 84.6 wobec 82.7 RanPAC | najbliższy konkurent „inspirowany biologią”; poziom kodowania 30%, czyli gęsto |
| FlyPrompt (ICLR 2026) | losowo rozszerzony router analityczny + eksperci | pokazuje, że wątek jest aktywny |
| SLDA (Hayes i Kanan 2020) | średnie klas + wspólna kowariancja, strumieniowo | dekorelacja = odwrócenie kowariancji (operacja nielokalna) |
| CLP-SNN na Loihi 2 (arXiv 2511.01553) | prototypy w SNN, reguła lokalna | **6.2 pp poniżej SLDA przy 25 przykładach** — luka, w którą celujemy |
| PS-SNN (Sci Rep 2026) | „separacja wzorców” jako ortogonalne środki klas w rozszerzalnej SNN | używa nazwy, nie mechanizmu obwodu |
| Spi-Fly (2026), Zou i in. 2025 | impulsowy model obwodu muszki; optymalny poziom kodowania | rzadka ekspansja w SNN jest już zajęta |
| Pehlevan i Chklovskii 2015; Duong i in. 2023; Földiák 1990 | wybielanie regułami lokalnymi (hamowanie boczne, interneurony) | mechanizm, którego użyjemy; nikt nie połączył go z uczeniem ciągłym na prototypach |
| Cha i Cho (TMLR 2025); „The Lie of the Average” (ICLR 2026) | krytyka protokołów ewaluacji CL | kontekst dla naszych pułapek |

Wniosek: rzadka ekspansja + czytnik analityczny to pole zajęte i mocne. Wolne miejsce: **dekorelacja liczona lokalnie, w obwodzie
z hamowaniem, zamiast odwracania macierzy** — i odpowiedź na pytanie, która część separacji wzorców w ogóle pomaga.

### 3.2 Pilotaże z 2026-11-12 (eksploracyjne)

Skrypty: `experiments/e3_sparsity_third_factor/pilots/`. Cechy ResNet-18 (ImageNet), CIFAR-100, dokładność końcowa class-IL.

**Pilot A i B — która miara kodu idzie za dokładnością (MNIST, kody DG z E3.1, sieci 0–4):**
- Dekorelacja wzorców jest idealnie przeciwna dyskryminowalności (Spearman −1.00) i najwyższa przy f = 1%, gdzie dokładność jest najniższa.
- Dyskryminowalność (podobieństwo wewnątrz klasy minus między klasami) idzie za dokładnością (0.85–0.94), ale nie wskazuje optimum: rośnie do f = 50%, a dokładność jest najwyższa przy 17–30%.
- Efektywna wymiarowość kodu wskazuje optimum dla neuronów Izhikevicha, dla LIF nie. **Miary wybierającej rzadkość bez etykiet nie mamy.**

**Pilot C — metody analityczne na naszych cechach:**

| metoda | bufor | ACC |
|---|---|---|
| losowa ekspansja 10 000 + ReLU + ridge (typu RanPAC) | nie | 0.702 |
| joint, MLP (E4.0) | — | 0.688 |
| rzadka ekspansja 10 000, top-1000 + ridge (typu Fly-CL) | nie | 0.658 |
| SLDA | nie | 0.639 |
| ridge na cechach | nie | 0.622 |
| BiC (E4.0) | 2000 | 0.558 |
| NCM (prototypy) | nie | 0.558 |
| rzadki kod binarny (top-1% do 30% z 10 000) + prototypy (typu FlyModel) | nie | 0.551–0.564 |
| ER (E4.0) | 2000 | 0.535 |
| CE maskowana (E4.0) | nie | 0.519 |

**Pilot D — dekorelacja uczona lokalnie** (Split-CIFAR-100, 10 zadań, jedno przejście, prototypy hebbowskie):

| dekorelator | ACC |
|---|---|
| brak (NCM) | 0.558 |
| dokładne wybielanie z całych danych (= SLDA) | 0.649 |
| dokładne wybielanie tylko z zadania 1, potem zamrożone | 0.626 |
| **hamowanie boczne, reguła anty-hebbowska, uczone cały czas** (η = 0.001) | **0.639** |
| to samo, plastyczność wyłączona po zadaniu 1 | 0.600 |

Zastrzeżenia: jedno ziarno; η wybrane z trzech wartości na zbiorze testowym (0.585–0.639); wersja częstotliwościowa, stan ustalony
liczony odwróceniem macierzy, nie dynamiką sieci impulsowej.

### 3.3 Teza

> **Dekorelacja, nie rozrzedzenie: co warstwa typu zakrętu zębatego daje uczeniu ciągłemu w sieciach impulsowych.**
> Separacja wzorców ma dwa składniki: rozrzedzenie (kto jest aktywny) i dekorelację (usunięcie wspólnych składowych przez hamowanie).
> Pokazujemy, że (1) rozrzedzenie — stałe ani sterowane nowością — nie chroni pamięci, gdy zastosować właściwe kontrole;
> (2) dekorelacja uczona lokalną plastycznością hamowania zamyka większość luki między prototypami hebbowskimi a metodami analitycznymi,
> bez bufora, bez etykiet zadań i bez odwracania macierzy; (3) działa to w sieci impulsowej.

Dlaczego to jest spójne z artykułem biologicznym: tam hamowanie globalne ustawia aktywność, ale nie separację. Tu pomaga dopiero hamowanie
ustrukturyzowane, uczone. To samo rozróżnienie, dwie strony.

### 3.4 Eksperymenty (E5.0–E5.6)

Kryteria do `experiments/e3_sparsity_third_factor/prereg.md` przed każdym uruchomieniem. Strojenie na sieci 99 z walidacją, potwierdzenie na sieciach 0–9.

| # | eksperyment | po co | koszt |
|---|---|---|---|
| **E5.0** | **Metody odniesienia analityczne w `cl_bench.py`:** NCM, SLDA, ridge, RanPAC, Fly-CL, FlyModel. Zbiory: CIFAR-100 (ResNet-18, ResNet-50), CUB-200 i ImageNet-R (ViT-B/16). Test poprawności: odtworzenie liczb Fly-CL i RanPAC z ich artykułów w granicach 2 pp | bez tego recenzent odrzuci | 1 tydzień (pobranie zbiorów i wag) |
| **E5.1** | **Lokalna dekorelacja, wersja częstotliwościowa:** hamowanie boczne z regułą anty-hebbowską + prototypy. Warunki: brak, dokładne wybielanie, lokalne uczone cały czas, lokalne zamrożone po zadaniu 1, hamowanie globalne (tylko odjęcie średniej — odpowiednik hamowania nieustrukturyzowanego). 10 sieci × 2 kolejności klas | główny wynik pozytywny | 3–4 dni |
| **E5.2** | **Wersja impulsowa:** warstwa pobudzająco-hamująca (LIF), plastyczność synaps hamujących zależna od impulsów (typu Vogels i in. 2011), prototypy uczone regułą lokalną. Porównanie z wersją częstotliwościową; opcjonalnie dane zdarzeniowe (N-MNIST, SHD) | „w SNN” w tytule musi być prawdą | 2 tygodnie |
| **E5.3** | **Która część separacji pomaga — plan czynnikowy:** ekspansja (tak/nie) × rozrzedzenie (poziom k) × dekorelacja (brak / globalna / uczona) × czytnik (prototypy, delta, rgate). Do tego miary kodu (dekorelacja wzorców, dekorelacja kanałów, dyskryminowalność) względem dokładności. Wyniki E3–E4.1c wchodzą jako ramię „rozrzedzenie sterowane nowością” | odpowiedź na pytanie z tytułu | 1 tydzień |
| **E5.4** | **Stabilność:** kolejność klas według nadklas (kowariancja zmienia się między zadaniami), strumień bez granic zadań, długie strumienie; dryf prototypów; rozdzielenie skal czasu (szybkie prototypy, wolne hamowanie) | główne ryzyko metody | 1 tydzień |
| **E5.5** | **Koszt i skala:** hamowanie przez małą populację interneuronów (macierz niskiego rzędu) zamiast połączeń każdy-z-każdym; ile interneuronów wystarcza; liczba operacji i pamięć względem RanPAC i Fly-CL przy ekspansji do 10 000 | zaleta praktyczna; związek z biologią (mało interneuronów w DG) | 1 tydzień |
| **E5.6** | **Teoria:** punkt stały reguły = wybielanie, więc prototypy + dekorelacja = SLDA; ograniczenie dryfu prototypów przy wolnej plastyczności; błąd przybliżenia niskiego rzędu | głębia, którą cenią recenzenci | 1–2 tygodnie |

Audyt pułapek na metodach opublikowanych (dawne E4.2) schodzi do roli opcjonalnej. Cztery pułapki zostają w artykule jako sekcja o rozrzedzeniu.

### 3.5 Bramki decyzyjne

| bramka | kiedy | warunek | jeśli nie |
|---|---|---|---|
| **G1** | ok. 6 grudnia | E5.1 na CIFAR-100, 20 przebiegów, η strojone na walidacji: lokalna dekorelacja ≥ NCM + 0.05 i ≥ SLDA − 0.02 | wracamy do tezy metodologicznej (cztery pułapki + E4.2), ECAI albo TMLR |
| **G2** | ok. 10 stycznia | G1 oraz: to samo na co najmniej 2 dodatkowych zbiorach; wersja impulsowa w granicach 2 pp od częstotliwościowej; z ekspansją wynik ≥ Fly-CL − 2 pp | ECAI 14 kwietnia, bez ICML |
| **ICML** | termin ok. 22–29 stycznia (do potwierdzenia na icml.cc) | G2 spełnione w całości i gotowy tekst do 15 stycznia | ECAI |

### 3.6 Ocena szans

- **ECAI:** przy przejściu G1 i G2 oceniam szanse jako umiarkowane do dobrych (subiektywnie 35–45%). Przy samej tezie metodologicznej 20–30%.
- **ICML:** nawet po G2 nisko (rząd 10%). RanPAC i Fly-CL mają wyższą dokładność; naszą przewagą byłaby lokalność i implementacja impulsowa, nie liczby.
- **Główne ryzyka:**
  - Pilot D to jedno ziarno z η wybranym na teście. Efekt może się skurczyć po uczciwym strojeniu.
  - Nowość: wybielanie regułami lokalnymi jest znane (Pehlevan, Duong). Nowe byłoby zastosowanie w uczeniu ciągłym i analiza dryfu. Recenzent może uznać to za połączenie znanych elementów.
  - Wersja impulsowa może zgubić część zysku (szum, dyskretyzacja).
  - Zysk może zależeć od założenia wspólnej kowariancji klas; E5.4 to sprawdza.

### 3.7 Harmonogram

| kiedy | co |
|---|---|
| 13–22.11 | decyzja o tezie z promotorem; E5.0 (metody odniesienia, zbiory); prereg E5.1 |
| 23.11–6.12 | E5.1; **bramka G1**; start E5.2 |
| 7.12–10.01 | E5.2, E5.3, E5.4; **bramka G2** |
| 11–25.01 | wariant ICML: pisanie i wysłanie; inaczej E5.5, E5.6 |
| luty–marzec | E5.5, E5.6, figury, pełny tekst; uwagi promotora |
| 14.04.2027 | ECAI |

### 3.8 Ujęcie trójczynnikowe i „adaptive encoding” (dodane 2026-11-12 po rozmowie)

Cel pozostaje ten z początku projektu: mechanizm separacji wzorców jako element uczenia trójczynnikowego albo adaptacyjnego kodowania w SNN.
Po E3–E4 wiemy, gdzie trzeci czynnik **nie** działa; research wskazuje trzy miejsca, w których może działać.

| gdzie działa trzeci czynnik | status | eksperyment |
|---|---|---|
| ~~na rzadkość kodu~~ (nowość → ile jednostek jest aktywnych) | **obalone** po kontroli momentu (E4.1b, E4.1c) | — |
| **A. na plastyczność synaps hamujących kodera** (nowość → kiedy koder się przestraja): ΔL = η·M(t)·(yyᵀ − I) | w toku | E5.1 część B, z kontrolą momentu i kontrolą budżetu plastyczności |
| **B. koder dekorelujący jako podłoże dla czytników trójczynnikowych** (rgate, R-STDP): reguły z nagrodą uczą się źle na skorelowanych wejściach | w toku; test wstępny na 3 zadaniach: R-STDP 0.25 → 0.46, delta 0.44 → 0.61, rgate bez zmiany | E5.1 część C |
| **C. na wzmocnienia interneuronów** (szybka modulacja) przy wolnej plastyczności synaps: kontekst wybiera jedną z rodziny dekorelacji | pomysł; najbliżej prac Duonga i in. 2023 | po bramce G1, jako E5.7 |

Dlaczego to jest „adaptive encoding”: koder (warstwa typu DG) sam dopasowuje swoje hamowanie do statystyki wejść, lokalną regułą i bez etykiet;
czytnik uczy się regułą trójczynnikową; trzeci czynnik może dodatkowo decydować, kiedy koder ma się przestrajać.

Oparcie w biologii (do wstępu artykułu):
- nowość depolaryzuje komórki ziarniste DG przez receptory muskarynowe (Gómez-Ocádiz i in., bioRxiv 2021);
- acetylocholina przestraja obwody hamujące DG w stronę sprzyjającą plastyczności (Cell Reports 2021);
- plastyczność synaps hamujących równoważy i dekoreluje sieci rekurencyjne (Vogels i in. 2011).

Oparcie w literaturze ML: przegląd uczenia trójczynnikowego w SNN (Mazurek, Caputa, Argasiński, Wielgosz; Patterns 2025) —
artykuł naturalnie kontynuuje tę linię: trzeci czynnik działający na koder, a nie tylko na czytnik.

**Która wersja trafia do tytułu, zależy od E5.1:**
- przejdą A i B → „trójczynnikowe uczenie z koderem dekorelującym”: pełne ujęcie, o które chodzi;
- przejdzie tylko B → „dekorelujący koder umożliwia uczenie trójczynnikowe w skali”; bramkowanie jako wynik zerowy z kontrolą momentu;
- nie przejdzie żadne, ale przejdzie część A z E5.1 (prototypy) → teza „dekorelacja, nie rozrzedzenie” bez wątku trójczynnikowego;
- nic → teza metodologiczna.

### 3.9 Wyniki E5.1 i mocniejsze ujęcie: „ucz bez hamowania, odtwarzaj z hamowaniem” (2026-11-12)

**E5.1, T10, 20 przebiegów (wyniki_szczegolowe.md sek. 15b):**
- **Bramka G1 przeszła.** Lokalna dekorelacja + prototypy: 0.631 wobec 0.558 (20/20), 0.019 poniżej dokładnego wybielania. Hamowanie nieustrukturyzowane daje tylko 0.571.
- **Nowość bramkująca plastyczność hamowania nie pomaga** (0.618; gorzej od każdej kontroli, 0/20). Wariant A z sek. 3.8 odpada.
- **Czytniki z samą nagrodą zyskują mało** (rgate +0.008, R-STDP +0.029); reguła delta dużo (+0.112). Wariant B z sek. 3.8 w wersji „nagroda” jest słaby.

**Nowe ujęcie (pilot, wyniki_szczegolowe.md sek. 15c).** Trzeci czynnik nie steruje rzadkością ani tempem uczenia, tylko **trybem pracy**: kodowanie albo odtwarzanie.
- Kodowanie (hamowanie zwrotne stłumione): dwie reguły hebbowskie na pobudzeniu x — synapsy hamujące ΔL = xxᵀ/λ i czytnik ΔS = xtᵀ.
- Odtwarzanie (hamowanie włączone): sieć ustala się w y = x − Ly, wynik = Sᵀy.
- **To jest dokładnie regresja grzbietowa na wszystkich danych widzianych do tej pory** (sprawdzone: różnica 3·10⁻¹⁴), czyli rozwiązanie metod analitycznych
  (RanPAC, ACIL, Fly-CL): brak zapominania, niezależność od kolejności zadań, jedno przejście, bez bufora. Z losową ekspansją 2000: 0.661; oczekiwane 0.706 przy 10 000.
- **Przełącznik trybu jest konieczny:** bez niego 0.07–0.08. To jest mierzalna rola trzeciego czynnika.
- Zgodność z biologią: teoria Hasselmo (acetylocholina tłumi sprzężenie zwrotne przy kodowaniu), nowość → acetylocholina w DG, FS odpalające przed GC.

**Co jest znane, a co byłoby nasze:**
- Znane: matematyka (rekurencyjne najmniejsze kwadraty; ACIL 2022), pseudoodwrotność z macierzą hamowania (Tapson i van Schaik), tryby Hasselmo, sieci impulsowe w równowadze rozwiązujące najmniejsze kwadraty (Boerlin i in. 2013).
- Nasze: połączenie w jeden obwód typu DG dla uczenia ciągłego; pokazanie, że sama rzadkość nie pomaga, a dekorelacja tak; rola przełącznika trybu jako trzeciego czynnika z testem ablacyjnym; wersja impulsowa; analiza przybliżeń.

**Słabe punkty widoczne już w pilocie:**
- Ustalanie się sieci jest wolne (1000–10 000 kroków), bo hamowanie jest bardzo silne. Wersja impulsowa będzie trudna.
- Hamowanie przez kilka–kilkaset interneuronów (niski rząd) nie działa w najprostszej postaci.
- Dokładność równa się istniejącym metodom analitycznym, nie przewyższa ich. Wkład jest koncepcyjny i implementacyjny.

**Proponowane eksperymenty (zastępują E5.2–E5.6 w tej kolejności):**

| # | eksperyment | pytanie |
|---|---|---|
| E5.2 | potwierdzenie z prereg: tryb kodowanie/odtwarzanie z ekspansją 2000–10 000, 3 zbiory, ablacje przełącznika (4 kombinacje: która reguła widzi x, a która y) | czy wynik dokładny trzyma się w skali i czy przełącznik jest konieczny dla obu reguł |
| E5.3 | przybliżenia biologiczne: skończony czas ustalania, współczynnik zapominania (wersja z η z E5.1 jako przypadek graniczny), rzadkie połączenia hamujące, szum synaps, interneurony uczone regułą lokalną | jak daleko od dokładności można odejść |
| E5.4 | wersja impulsowa (sieć pobudzająco-hamująca w równowadze) na cechach i na danych zdarzeniowych | „w SNN” |
| E5.5 | ramię negatywne w jednej tabeli: rzadkość stała i sterowana nowością (E3–E4.1c, część B z E5.1) | co nie działa i dlaczego |
| E5.6 | teoria: twierdzenie o równoważności; błąd przy skończonym czasie ustalania i przy zapominaniu | głębia |

### 3.10 Wynik E5.2 (2026-11-13) i co z niego wynika dla tezy

- **Równoważność z regresją grzbietową potwierdzona** (różnice rzędu 10⁻¹⁶ na 3 z 4 zbiorów; na MNIST bez ekspansji 0.002, prawdopodobnie numeryka).
- **Poziom potwierdzony:** CIFAR-100, ekspansja 10 000: 0.704 — nad joint MLP (0.688), SLDA (0.639) i metodami z buforem (≤ 0.558).
- **Przełącznik trybu pomaga zawsze (20/20 w każdej komórce), ale o 3–8 pp, nie o rząd wielkości.** Kryterium „≥ 0.05 na 2 z 3 zbiorów dodatkowych” nie jest spełnione
  (CIFAR-10: 0.036–0.043; MNIST bez ekspansji: 0.028). Warianty bez przełącznika ratują się prawie całkowitym wyłączeniem hamowania.
- **Konsekwencja:** w artykule nie piszemy „przełącznik jest konieczny”, tylko „przełącznik daje dokładne rozwiązanie; bez niego najlepsze, co obwód potrafi, to osłabić hamowanie i stracić 3–8 pp”.
  Rdzeniem pozostaje równoważność i jej implementacja w obwodzie; przełącznik jest wynikiem wspierającym.

**Następne kroki:** E5.3 (przybliżenia biologiczne), E5.4 (wersja impulsowa), przepisanie `ecai_draft.tex` pod to ujęcie, dodatkowe zbiory z cechami ViT (CUB-200, ImageNet-R).

### 3.11 Wynik E5.4 (2026-11-13): odtwarzanie w sieci impulsowej

- Przeszły wszystkie trzy hipotezy z prereg 8.3: sieć par neuronów integrate-and-fire dochodzi do wyniku dokładnego (strata 0.001 bez ekspansji, 0.006 przy N = 2000 po 1000 krokach; 0.009–0.012 po 300 krokach).
- Potrzebny jest próg homeostatyczny (odejmowanie średniej jednostki): bez niego przy N = 2000 wynik 0.31 wobec 0.65.
- **Ograniczenie:** przy N = 10 000 te same parametry nie działają (0.44 wobec 0.706). Do zrobienia: skalowanie prawdopodobieństwa impulsu z N.
- `ecai_draft.tex` przepisany pod tezę „ucz bez hamowania, odtwarzaj z hamowaniem” (2026-11-13), z wynikami E5.0–E5.4 i nową surową recenzją.

**Następne kroki:** (1) skala sieci impulsowej (N = 5000–10 000); (2) E5.3 — rzadkie połączenia hamujące / interneurony, zapominanie, szum; (3) dane zdarzeniowe;
(4) cechy ViT dla CUB-200 i ImageNet-R; (5) ograniczenie błędu po k krokach ustalania.

### 3.12 Wyniki E5.4b i E5.2b (2026-11-13)

- **Sieć impulsowa skaluje się do 10 000 jednostek** (prereg 8.4, obie hipotezy przeszły): 0.701 wobec dokładnego 0.704, przy 8 impulsach na jednostkę i obraz.
  Warunek: prawdopodobieństwo impulsu odwrotnie proporcjonalne do siły sprzężenia ρ (dziś liczonej globalnie — do zastąpienia oszacowaniem lokalnym).
- **Sześć par zbiór × sieć cech** (CIFAR-100, CUB-200, ImageNet-R × ResNet-50, ViT-B/16): obwód daje +0.05 do +0.17 nad prototypami na każdej (hipoteza przeszła).
- **Dwie hipotezy nie przeszły:** dokładna równoważność na ImageNet-R (różnica do 0.002; prawdopodobnie numeryka) i zgodność Ā z literaturą (0.725 wobec 0.827 ± 0.04).
  Przyczyna drugiej znaleziona: λ wybrane po dokładności końcowej załamuje wczesne zadania; przy λ = 100–1000 Ā = 0.81.
- **Do zrobienia przed pisaniem wersji końcowej:** przeliczyć tabele główne z λ wybieranym dla wszystkich etapów strumienia i raportować Ā obok ACC końcowej (z kryteriami w prereg).

**Następne kroki:** (1) przeliczenie z poprawnym wyborem λ; (2) lokalne oszacowanie ρ; (3) rzadkie połączenia hamujące / interneurony; (4) dane zdarzeniowe; (5) wagi ViT z ImageNet-21k do porównania z literaturą.

### 3.13 Wyniki E5.2c, E5.2d, E5.3 (2026-11-13, wieczór)

- **Poprawny wybór λ (E5.2c):** dokładności końcowe bez zmian (15/16 komórek w ±0.004; CUB-200 × ResNet-50 lepiej o 0.015), brak załamań, zgodność z literaturą (Ā = 0.813 wobec 0.827 ± 0.04).
- **Dane zdarzeniowe (E5.2d, SHD):** obwód 0.837 wobec 0.579 dla prototypów.
- **Lokalna reguła strzelania (E5.3 B):** sieć impulsowa do 10 000 jednostek bez wielkości globalnej, strata ≤ 0.005.
- **Interneurony (E5.3 A):** przy 10 000 jednostek 1000 interneuronów daje 0.700 wobec 0.704 (5 razy mniej synaps); przy 2000 jednostek potrzeba 20%. Kryterium „10% przy obu rozmiarach” nie przeszło.
- **Nie działa:** przycinanie najsłabszych synaps hamujących; grupy lokalne nie są lepsze od mniejszej pełnej warstwy.

**Bilans materiału na ECAI:** twierdzenie + potwierdzenie na 8 zestawach cech (w tym zdarzeniowe) + wersja impulsowa do 10 000 jednostek z regułą lokalną + interneurony + ablacja przełącznika + wyniki negatywne o rzadkości.
**Zostaje:** (1) interneurony uczone regułą lokalną; (2) impulsowe odtwarzanie na SHD i impulsowe kodowanie; (3) ablacja przełącznika przy nowym wyborze λ; (4) ograniczenie błędu po k krokach; (5) wagi ViT z ImageNet-21k.

### 3.14 Wyniki z 2026-11-14: E5.2e, E5.5, E5.2f, E5.6 (pięć kierunków z sek. 3.13 zamknięte)

Szczegóły: `wyniki_szczegolowe.md` sek. 15j–15m; kryteria: `prereg.md` sek. 8.9–8.12.

| kierunek | wynik | kryterium |
|---|---|---|
| (3) ablacja przełącznika przy λ po Ā (E5.2e) | jak E5.2: przewaga 0.03–0.08, 20/20 przebiegów | **nie przeszło** (1 z 3 zbiorów dodatkowych) |
| (2) odtwarzanie impulsowe bez strojenia (E5.5 A) | strata 0.004 (SHD), 0.001 (CIFAR-100 × ViT), 0.006 (CUB-200 × ViT) | przeszło (≤ 0.01) |
| (2) kodowanie z impulsów Poissona (E5.5 B) | przy 10 impulsach na jednostkę strata 0.003–0.005; przy 1 impulsie 0.02 | przeszło (≤ 0.02) |
| (5) cechy ViT z ImageNet-21k (E5.2f) | Ā: CIFAR-100 0.936 (RanPAC 0.942), CUB-200 0.907 (RanPAC 0.927), ImageNet-R 0.755 | przeszło (≥ 0.90 / ≥ 0.87) |
| (1) interneurony bez składowych głównych (E5.6) | wagi losowe, 20%, N = 10 000: 0.691 wobec 0.704; uczone na pierwszym zadaniu: 0.692 | strata ≤ 0.015 przeszła; „uczone lepsze od losowych” **nie przeszło** |
| (4) ograniczenie błędu po k krokach | twierdzenie 2 w drafcie; w pilocie (N = 2000, jedno ziarno) pomiar zawsze poniżej ograniczenia | pilot, bez kryterium |

**Co to zmienia w artykule:** wersja impulsowa działa na danych zdarzeniowych i przenosi się bez strojenia; kodowanie też może iść z impulsów; tabela z cechami ImageNet-21k daje porównanie z literaturą.
**Słabe punkty do ujawnienia:** przełącznik trybu „pomaga, ale nie jest konieczny”; interneurony w jednym przejściu kosztują 0.013 i nie umiemy ich uczyć lepiej niż losowo; luka 0.02–0.03 do literatury na CUB-200 niewyjaśniona;
na CUB-200 z cechami ImageNet-21k zysk nad prototypami to tylko 0.011 w Ā.
**Zostaje (ML):** kodowanie i odtwarzanie impulsowe w jednym przebiegu; twierdzenie 2 na ziarnach testowych; lokalna reguła dla podprzestrzeni głównej w jednym przejściu; tabela 1 przy λ po Ā;
przybliżenia (współczynnik zapominania, szum synaptyczny); kompilacja LaTeX-a poza Atheną.

### 3.15 E5.7 (2026-11-14) — koniec serii eksperymentów ML

- **Impulsy od początku do końca** (uczenie z impulsów Poissona + odtwarzanie siecią impulsową + test z impulsów): CIFAR-100 0.694 wobec 0.704, SHD 0.830 wobec 0.840; strata 0.010, kryterium (≤ 0.02) przeszło.
- **Twierdzenie o zbieżności:** 0 naruszeń w 50 komórkach; przy 2000 jednostek po 1000 krokach strata ≤ 0.002 (przeszło). Przy 10 000 jednostek stan po 3000 krokach ma 23% błędu, a dokładność traci 0.005 — ograniczenie jest zachowawcze.
- Szczegóły: `wyniki_szczegolowe.md` sek. 15n; `prereg.md` sek. 8.13.

**Stan: eksperymenty ML wstrzymane (uzgodnione z użytkownikiem 2026-11-14); następny etap to praca nad tekstami.** Lista rzeczy niezrobionych, do decyzji przy redakcji, a nie do liczenia teraz:
tabela 1 przy λ po Ā; lokalna reguła dla podprzestrzeni głównej w jednym przejściu; współczynnik zapominania i szum synaptyczny; neuron impulsowy w kodowaniu zamiast liczb Poissona; kompilacja LaTeX-a poza Atheną.

### 3.16 Redakcja draftów (2026-11-14/15) — stan przekazany użytkownikowi do iteracji

**`ecai_draft.tex`:**
- Tytuł zmieniony na „Hebbian Plasticity and Feedback Inhibition Compute Ridge Regression: Exact Continual Learning in a Dentate-Gyrus-Like Spiking Layer” (oparty na równoważności; poprzedni tytuł i dwa warianty są w komentarzu nad `\title`).
- Streszczenie, wkład pracy, ustawienia eksperymentów i ograniczenia przepisane po E5.2e–E5.7; przełącznik trybu opisany jako „pomaga, ale nie jest konieczny”.
- Wyniki negatywne o rzadkości skrócone do jednego akapitu i jednej tabeli; szczegóły w dodatku A.
- Tabela 1 przy λ po Ā: N = 10 000 → 0.703 (10 ziaren, E5.2g; wyniki sek. 15o), N = 5000 → 0.685. W porównaniach z siecią impulsową zostaje 0.704 (ziarna 0–4).
- Dodatek R: stan każdego zarzutu recenzji wewnętrznej.
- Rysunek 1 (obwód w trybie kodowania i odtwarzania): `figures/ecai-fig1-circuit.pdf`, skrypt `make_ecai_fig_circuit.py` (dodany 2026-11-15).
- Do zrobienia przy redakcji: 12 znaczników TODO (autorzy, adres repozytorium, bibliografia, dwa miejsca o uwarunkowaniu numerycznym), szablon ECAI i limit stron, kompilacja (na Athenie brak LaTeX-a).

**`plos_cb_draft.tex`:** bez nowych wyników biologicznych od 2026-11-12. Zmienione: akapit dyskusji o hamowaniu strukturalnym odwołuje się teraz do artykułu ML (do decyzji, czy zostaje) i data w otwartych kwestiach.
Analizy P1–P8 nie są zaczęte — to warunek wysyłki; kolejność i koszty w sek. 2.

**Następny ruch należy do użytkownika** (iteracja nad tekstami, rozmowa z promotorem). Eksperymenty ML wstrzymane; kolejka pusta.

---

## 4. Decyzje dla Ciebie i promotora

| # | decyzja | moja rekomendacja |
|---|---|---|
| 1 | Termin: potwierdzić, że celujemy w ECAI 14 kwietnia (a nie w IJCAI 11 stycznia) | **zatwierdzone 2026-11-12:** ECAI główny cel, ICML przy bardzo dobrym materiale |
| 2 | Teza ML: „dekorelacja, nie rozrzedzenie” (sek. 3.3) zamiast tezy czysto metodologicznej | **zatwierdzone 2026-11-12**, z ujęciem trójczynnikowym (sek. 3.8) |
| 3 | Typ artykułu w PLOS CB | **zatwierdzone 2026-11-12:** Research Article |
| 4 | Licencja (BSD-3) i porządki w repozytorium | **odłożone** (2026-11-12) |
| 5 | Mail do prof. Błasiak z przewidywaniem | **wstrzymane** (2026-11-12); odpowiedź gotowa: `korespondencja/2026-11-12_mail_blasiak_draft.md` |

## 5. Pierwsze kroki, które mogę uruchomić od razu

1. **E5.0 + E5.1** (artykuł ML): kryteria do prereg, metody analityczne w `cl_bench.py`, lokalna dekorelacja na 20 przebiegach. Wynik w ciągu kilku dni; rozstrzyga bramkę G1.
2. **P1** (artykuł biologiczny): walidacja modelu skrawka na wszystkich nagraniach Madara.
3. **P3:** reżim skrawka przy wyrównanym odsetku aktywnych.

## 6. Źródła

- Terminy: [ECAI 2027](https://ecai2027.org/), [IJCAI 2027](https://2027.ijcai.org/), ICML 2027 — tylko serwisy nieoficjalne ([opencurious](https://www.opencurious.com/ai-conference-deadlines/icml-2027), [researchtheta](https://researchtheta.com/conferences/icml-2027/)).
- PLOS CB: [Submission guidelines](https://journals.plos.org/ploscompbiol/s/submission-guidelines), [Materials, software and code sharing](https://journals.plos.org/ploscompbiol/s/materials-software-and-code-sharing).
- Miary separacji: [Bird, Cuntz, Jedlicka 2024, PLOS CB](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10906873/); [Wang i Singh 2024, Entropy](https://www.mdpi.com/1099-4300/26/9/737).
- Modele DG: [Saini i Narayanan 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12448464/).
- Uczenie ciągłe na zamrożonych cechach: [RanPAC](https://arxiv.org/abs/2307.02251), [Fly-CL](https://arxiv.org/html/2510.16877v2), [FlyPrompt](https://arxiv.org/abs/2602.01976), [FlyModel](https://arxiv.org/abs/2107.07617v1).
- SNN: [CLP-SNN na Loihi 2](https://arxiv.org/abs/2511.01553), [PS-SNN](https://www.nature.com/articles/s41598-026-42970-6), [Zou i in. 2025](https://arxiv.org/abs/2502.01427), [Shi i in. 2026](https://arxiv.org/abs/2605.10178).
- Wybielanie regułami lokalnymi: [Pehlevan i Chklovskii 2015](https://arxiv.org/pdf/1511.09468), [Duong i in. 2023](https://ar5iv.labs.arxiv.org/html/2301.11955).
- Ewaluacja CL: [Cha i Cho, TMLR 2025](https://arxiv.org/html/2403.09066v5), [The Lie of the Average, ICLR 2026](https://iclr.cc/virtual/2026/poster/10011857).
