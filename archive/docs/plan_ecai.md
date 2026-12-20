# Plan eksperymentów pod ECAI — HISTORYCZNY (E4.0–E4.1c)

> **2026-11-12: zastąpiony przez [article/PLAN_PUBLIKACJI.md](../../article/PLAN_PUBLIKACJI.md).** Termin ECAI 2027 to 14 kwietnia 2027 (nie 20 stycznia); nowa teza „dekorelacja, nie rozrzedzenie”, eksperymenty E5.0–E5.6.

## (dawny tytuł) Plan eksperymentów pod ECAI (termin 2027-01-20)

*Utworzono 2026-11-08. **E4.0 zakończone 2026-11-08 (test 5/5; wyniki_szczegolowe.md sek. 13a). E4.1 w toku od 2026-11-09 (prereg.md sek. 7.1): zmiana względem planu — test od razu na 20 przebiegach (sieci 0–9 × 2 kolejności), bo hipoteza jest ustalona z góry** (decyzja użytkownika). TinyImageNet odrzucony: cechy z ImageNet = wyciek; zamiast niego Split-CIFAR-100 w wariantach 10 × 10 i 20 × 5. Kryteria każdego eksperymentu zapisujemy w
prereg.md przed uruchomieniem, jak dotąd.*

## Teza, którą plan ma udźwignąć

> **„Sterowanie rzadkością sygnałem nowości w uczeniu ciągłym: kierunek zależy od reguły uczenia, mechanizm to równowaga
> stare/nowe klasy, a trzy pułapki ewaluacji potrafią odwrócić wnioski — także dla opublikowanych metod opartych na rzadkości.”**

Czego dziś brakuje do ECAI (wg recenzji wewnętrznej): (1) skala — tylko MNIST, Fashion-MNIST, cechy CIFAR-10; (2) metody odniesienia
w jednej tabeli; (3) wynik, który wychodzi poza nasz model; (4) wyjaśnienie, *dlaczego* kierunek zależy od reguły (Q-ML3).

## Eksperymenty, w kolejności

| # | eksperyment | po co | koszt | ryzyko |
|---|---|---|---|---|
| **E4.0** | **Wspólne środowisko na większą skalę**: Split-CIFAR-100 (10 zadań po 10 klas) i Split-TinyImageNet (cechy ResNet-18 z ImageNet, liczone raz); metody odniesienia w tym samym kodzie: fine-tuning, EWC, SI, LwF, ER, DER++, WA, BiC; miary ACC, `old_final`, `learn`; sprawdzenie liczb z literaturą | bez tego żaden wynik nie przejdzie u recenzenta | ~1 tydzień (głównie kod) | cechy z ImageNet na CIFAR-100 to znane uproszczenie (FlyModel tak robi) — trzeba je nazwać |
| **E4.1** | **Zasada kierunku na dużej skali**: k-WTA na cechach, czytnik bez osłabiania (rgate, CE maskowana) i z osłabianiem (delta, pełna CE), dawka g ∈ {−1, −0.5, 0, 0.5, 1}, kontrola tej samej średniej i tego samego poziomu oceny; eksploracja sieci 0–4, potwierdzenie 5–9 | główny wynik pozytywny artykułu na skali, której oczekuje ECAI | ~3–4 dni klastra | efekt może zniknąć na 10-klasowych zadaniach — wtedy to też wynik (granica stosowalności) |
| **E4.2** | **Audyt pułapek na metodach opublikowanych**: odtworzyć 2–3 metody oparte na rzadkości (SDM / top-k — Bricken i in. 2023; k-WTA + bramkowanie — Active Dendrites; modulacja progów jak Nm-SNN, tu sterowana nowością) i dla każdej policzyć wniosek z kontrolami i bez: ta sama średnia rzadkość, ten sam poziom oceny, rozbicie BWT | zamienia nasze wyniki negatywne w **ogólny wkład metodologiczny**: „oto jak często te pułapki zmieniają wnioski” | ~1–1.5 tygodnia | odtworzenie może nie dać liczb z oryginałów — raportujemy w tym samym środowisku, nie porównujemy z ich tabelami |
| **E4.3** | **Dlaczego kierunek zależy od reguły (Q-ML3)**: model analityczny czytnika liniowego — jak gęstość kodu zmienia oczekiwane przechylenie wyjść nowej klasy przy regule z osłabianiem i bez; przewidywania sprawdzone symulacją (sieci 0–4) | głębia teoretyczna, którą ECAI ceni; tłumaczy wynik zamiast go tylko pokazywać | ~4–5 dni (matematyka + symulacja) | analityka może nie dać zamkniętej postaci — wtedy przybliżenie dla dwóch klas |
| E4.4 *(opcjonalnie)* | Podsieci bez bufora na dużej skali względem EWC, SI, LwF i wersji typu SupSup | jedyna nasza przewaga metodyczna (brak bufora) | ~3 dni | idea znana (SupSup), więc tylko jako wątek poboczny |

## Aktualizacja tezy po E4.1 i E4.1b (2026-11-09) — do rozmowy z promotorem

Teza z nagłówka („kierunek zależy od reguły”) **nie przetrwała na Split-CIFAR-100**.
- Przy kontroli tej samej średniej i tego samego poziomu oceny (E4.1) nie przechodzi kryterium.
- Przy kontroli momentu, czyli tym samym przebiegu f przesuniętym o pół zadania (E4.1b), „rzadziej przy nowości” pomaga albo jest neutralne dla wszystkich reguł. Najsilniej dla delty: +0.065 `old_final`, 20/20.

**Kandydat na nową tezę:**

> „Moment sterowania rzadkością ma znaczenie: zmniejszenie liczby aktywnych jednostek w chwili nowości chroni stare klasy niezależnie od reguły
> uczenia. Wniosek ten wymaga kontroli momentu — kontrole tej samej średniej i tego samego poziomu oceny mierzą rozkład poziomów f
> i potrafią go odwrócić (cztery pułapki ewaluacji).”

**Aktualizacja po E4.1c (2026-11-09, ten sam dzień): powyższy kandydat też nie przetrwał.**
- Na Split-MNIST „rzadziej przy nowości” względem kontroli momentu szkodzi rgate (−0.004) i R-STDP (−0.13 do −0.15).
- Delta zyskuje tylko minimalnie (+0.002…+0.004).
- Efekt momentu zależy od zbioru i reguły, więc nie ma ogólnej zasady.
- Zasada kierunku z E3 była efektem zmienności f w czasie, nie sygnału nowości.

**Nowa propozycja tezy (metodologiczna, do rozmowy z promotorem):**

> „Bramkowanie rzadkości sygnałem nowości w uczeniu ciągłym: kontrole, które wydają się wystarczające (ta sama średnia rzadkość, ten sam poziom
> oceny), nie kontrolują zmienności rzadkości w czasie. Pokazujemy na 2 zbiorach, 4 regułach i 2 rodzinach modeli, że wniosek o kierunku
> korzystnego sterowania odwraca się zależnie od kontroli, i że po kontroli momentu spójnego efektu nowości nie ma. Proponujemy protokół
> czterech kontroli i stosujemy go do opublikowanych metod.”

- Tu wynik E4.2 przestaje być opcjonalny i staje się rdzeniem pracy: czy opublikowane metody z bramkowaniem lub modulacją rzadkości przetrwają kontrolę momentu.
- Siła pracy: sami pokazujemy, jak nasz własny wynik z 20 sieci i 6 architektur znika pod czystą kontrolą.

**Co rozstrzyga pierwotnego kandydata (historycznie):**
- **E4.1c** (w toku): czy na Split-MNIST, w ustawieniu E3.18, delta też zyskuje na „rzadziej” względem kontroli momentu. Jeśli tak, wniosek E3 był artefaktem wyboru kontroli.
- Potem **E4.3** (dlaczego rzadsze kodowanie w chwili nowości chroni stare klasy: mniej wspólnych aktywnych jednostek między zadaniami?) oraz porównanie z metodami z E4.0.

## Harmonogram

| tydzień | co |
|---|---|
| 9–15.11 | decyzja o tezie; E4.0 (środowisko, cechy, metody odniesienia, sprawdzenie z literaturą) |
| 16–22.11 | E4.1 eksploracja + kryteria; start E4.2 (implementacje) |
| 23–29.11 | E4.1 potwierdzenie; E4.2 przebiegi; E4.3 analityka |
| 30.11–6.12 | E4.3 symulacje; ewentualnie E4.4; zamrożenie wyników |
| 7.12–5.01 | pisanie, figury (z przerwą świąteczną) |
| 5–13.01 | uwagi promotora |
| 20.01 | wysłanie |

## Ocena szans

Z E4.0–E4.3 szanse na ECAI rosną z niskich do umiarkowanych (subiektywnie: z ok. 10–20% do ok. 25–35%). Najwięcej daje E4.2:
pokazuje, że pułapki ewaluacji zmieniają wnioski nie tylko w naszym modelu. Jeśli E4.1 na dużej skali nie powtórzy zasady
kierunku, artykuł nadal ma E4.2 i E4.3, ale tezę trzeba przesunąć w stronę ewaluacji. Droga rezerwowa: TMLR.

## Czego nie robić

- Nie szukać dalej „lepszej metody” w nowych wariantach — kilkaset porównań już za nami.
- Nie zmieniać kryteriów po obejrzeniu danych; każdą eksplorację potwierdzać na nowych sieciach.
- Nie mieszać do artykułu ML wyników biologicznych (osobny artykuł, PLOS CB).
