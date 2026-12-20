# Mail do prof. Anny Błasiak — wersja krótka, do wysłania (2026-12-18)

*Skrót szkicu `archiwum/2026-12-09_mail_blasiak_draft.md` (tam: źródła liczb, pełne punkty 1–5). Załączniki: `PREDICTION_gabazine.md`, `PREDICTION_gabazine_wariantB.md`, `fig7-slice.png` (nowa wersja z 20.12, z oboma wariantami), aplikacja `dist/dg_app_2026-12-20.zip` (tworzy ją `./make_app_zip.sh`).*
*Akapit w nawiasach kwadratowych jest opcjonalny (ujawnia ideę artykułu ML) — zostawić bez nawiasów albo usunąć.*

---

**Temat:** Model DG po Pani uwagach — przewidywanie dla eksperymentu z gabazyną

Pani Profesor,

dziękuję za odpowiedź z 22 października i przepraszam za zwłokę. Pani uwagi zmieniły model, więc piszę, co z nich wyszło, i mam prośbę o rozmowę.

**Co się zmieniło.** Model jest teraz kalibrowany do skrawka: wejściem są salwy z protokołów Madara, a puls odpowiada zsumowanemu EPSP wielu synaps. Komórki ziarniste odpalają ok. 3 Hz, a R_w i R_b są blisko danych. Potwierdziło się też Pani ostrzeżenie: przy niskiej aktywności „separacja” potrafi rosnąć tylko dlatego, że odpowiedzi stają się niepowtarzalne, dlatego wszędzie podajemy R_w.

**Przewidywanie dla eksperymentu Oli i Kingi.** Nie widzieliśmy jeszcze żadnych danych z tych eksperymentów. Efekt gabazyny u Madara model odtwarza na dwa sposoby i siedem par komórek tego nie rozstrzyga:

- A: blok ok. 30% hamowania fazowego i ok. 30% tonicznego (przewidywanie zapisane 27 października),
- B: blok ok. 70% hamowania fazowego, toniczne bez zmian (zapisane 10 grudnia).

Dla R_in = 0.75 i 5 powtórzeń oba przewidują szybsze odpalanie komórek ziarnistych i gorszą separację, ale w różnej skali:

- A: częstotliwość ×1.8, R_w 0.42 → 0.75, R_b 0.32 → 0.57,
- B: częstotliwość ×1.6, R_w 0.42 → 0.61, R_b 0.32 → 0.47.

Państwa dane mogłyby więc pokazać, który wariant jest bliższy prawdy. Szczegóły są w załącznikach.

**Aplikacja.** Dołączam nową wersję. Są w niej suwaki hamowania FS→FS i FS→HMC oraz tryb „Skrawek: gabazyna”: ten sam protokół i te same komórki przed gabazyną i po niej, z R_w, R_b i separacją. Można w nim porównać warianty A i B albo ustawić własny blok. Instrukcja uruchomienia jest w pliku CZYTAJ.txt.

**Pytania:**

1. Czy gabazyna w stężeniu, którego Państwo używają, obniża też prąd toniczny komórek ziarnistych, i jaką część fazowych IPSC blokuje?
2. Jaki był protokół: liczba powtórzeń, R_in, stężenie, te same pociągi 10 Hz co u Madara?
3. Czy jest liczba, na której można oprzeć siłę drogi mossy cells → komórki ziarniste?

[Mam też pytanie szersze: czy w zakręcie zębatym są dane o plastyczności synaps między komórkami ziarnistymi a interneuronami zależnej od wspólnej aktywności, albo o wpływie acetylocholiny na to hamowanie? W modelach obliczeniowych takie uczące się hamowanie okazuje się bardzo użyteczne i chętnie sprawdziłbym, czy ma to sens biologiczny.]

Piszemy o modelu artykuł, z myślą o PLOS Computational Biology. Czy znalazłaby Pani pół godziny na rozmowę w styczniu, online albo w Instytucie? Chciałbym omówić porównanie z danymi Oli i Kingi oraz ewentualną współpracę przy tej części.

Z wyrazami szacunku,
Jakub Caputa
