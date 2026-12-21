# Skrypt demo — aplikacja DG (wersja z 2026-12-21)

Dla: prof. Anna Błasiak, Ola i Kinga. Czas: ok. 7 minut; wersja krótka (tylko część 2): 3–4 minuty.
Liczby poniżej pochodzą z aplikacji przy ustawieniach domyślnych (sieć 0, zestaw pociągów 0), więc na żywo powinny wyjść takie same albo bardzo bliskie.

**Główna myśl:** separacja może się zmienić dlatego, że zmieniła się aktywność albo powtarzalność odpowiedzi. Dlatego patrzymy na trzy liczby naraz.

## Przed spotkaniem (5 minut wcześniej)

1. `streamlit run interactive_dg.py`
2. Tryb **🧪 Skrawek: gabazyna (jak Madar)**, wariant **A**, **▶ Uruchom protokół** (1–2 min).
3. Zmień na wariant **B** i uruchom (ok. 1 min; kontrola jest już policzona).
4. Wróć do **A** i uruchom jeszcze raz. Oba wyniki są teraz w pamięci: po zmianie wariantu naciśnij ▶, a wykres pojawi się od razu.
5. Nie odświeżaj strony i nie zamykaj terminala.

---

## Część 1 · Populacja DG: skąd bierze się separacja (ok. 3 min)

Tryb **🌐 Populacja DG (Izhikevich)**. Każda zmiana suwaka sama uruchamia symulację (kilka sekund).
Pokazuj zawsze: **FR GC**, **R_in → R_out**, **Dekorelacja**.

| krok | co zrobić | FR GC | dekorelacja |
|---|---|---|---|
| 1 | nic, ustawienia domyślne | 0.75 Hz | +0.53 |
| 2 | odznacz **Feedforward** i **Feedback** | 1.7 Hz | +0.37 |
| 3 | przesuń **K_tonic GC** z 10 na **13** | 0.70 Hz | +0.58 |

- **Krok 1:** „Wejścia są podobne, odpowiedzi komórek ziarnistych już dużo mniej.”
- **Krok 2:** „Wyłączam hamowanie z interneuronów. Separacja spada, więc łatwo powiedzieć, że to ono rozdziela wzorce. Ale komórki odpalają też ponad dwa razy częściej.”
- **Krok 3:** „Interneurony nadal nie hamują. Przywracam tylko dawną aktywność hamowaniem tonicznym i separacja wraca, nawet trochę wyższa.”

**Puenta:** „W tej sieci hamowanie fazowe działa przez aktywność. Żeby ocenić jego własny wkład, trzeba ją wyrównać.”

> Jeśli padnie pytanie, czy to jeden przykład: tak, to pojedynczy przebieg jednej sieci. W artykule jest wiele sieci i testy zapisane z góry:
> przy 200 GC brak efektu, przy 2000 GC hamowanie fazowe obniża separację, bo dociera do komórek nierówno.

**Opcjonalnie, nowe suwaki** (najpierw przywróć Feedforward, Feedback i K_GC = 10):
- **W FS→FS** z 0 na **1**: interneurony zwalniają z 52 do ok. 40 Hz. To suwak, o który Pani pytała.
- **W GC→HMC** na **16**, potem **W FS→HMC** na **2**: mossy cells ruszają (ok. 7.6 Hz), a hamowanie je przycisza. Siły tej drogi nie umiemy oprzeć na danych, stąd pytanie w mailu.

---

## Część 2 · Skrawek i gabazyna (ok. 3–4 min)

Tryb **🧪 Skrawek: gabazyna (jak Madar)**.

1. **Protokół** (20 s): „Pięć pociągów po ok. 10 Hz, każdy powtórzony pięć razy. Te same komórki przed gabazyną i po niej, jak u Madara.”
2. **Wariant A** (fazowe −30%, toniczne −30%) i **wariant B** (fazowe −71%, toniczne bez zmian):

| mediana | kontrola | A | B |
|---|---|---|---|
| częstotliwość GC | 3.0 Hz | 5.3 Hz (×1.8) | 4.8 Hz (×1.6) |
| R_w | 0.34 | 0.66 | 0.52 |
| R_b | 0.24 | 0.45 | 0.37 |
| separacja R_in − R_b | 0.52 | 0.31 | 0.39 |

3. **Zielone punkty to dane Madara:** „Kierunek zgadza się w obu wariantach. Siedem par komórek nie wystarcza, żeby wybrać jeden.”
4. **Raster jednej komórki** (na dole): „Po gabazynie komórka odpala częściej i podobniej przy każdym powtórzeniu. Rośnie R_w, ale odpowiedzi na różne pociągi też są bardziej podobne, więc separacja spada.”

**Puenta:** „Państwa nagrania mogą pokazać, który wariant jest bliższy prawdy. Najbardziej pomogłaby informacja, czy gabazyna w Państwa stężeniu obniża prąd toniczny i jaką część fazowych IPSC blokuje.”

> Liczby różnią się od tych w mailu (R_w w kontroli 0.42, a tu 0.34), bo aplikacja losuje własne pociągi, a przewidywania liczyliśmy na protokołach Madara i trzech sieciach. Za wiążące uznajemy te z maila.

---

## Czego nie mówić

- „Hamowanie rozdziela wzorce” albo „to interneurony robią separację”: artykuł pokazuje, że bez wyrównania aktywności tego nie wiadomo.
- „Model odtwarza dane Madara”: odtwarza kierunki i efekt gabazyny, ale poziom R_w w innych protokołach słabo, a burstów wcale.
- „Gabazyna musi obniżać hamowanie toniczne”: wycofaliśmy tę tezę, wariant B działa bez tego.

## Gdy coś pójdzie nie tak

- Przebieg trwa za długo: ustaw 3 powtórzenia.
- Aplikacja nie wstaje: pokaż slajdy 8 i 9 i rysunek 7.
