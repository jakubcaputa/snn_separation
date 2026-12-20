# Skrypt DEMO — interaktywna symulacja DG

Uruchomienie aplikacji:

```bash
snn_sep_venv/Scripts/streamlit run interactive_dg.py
```

Czas demo: ~4–5 min (resztę z 10 min zajmują slajdy 1–8 + dyskusja).
Każda zmiana suwaka auto-uruchamia symulację; w razie czego klikaj **▶ Uruchom symulację**.

Wybierz w panelu bocznym tryb **🌐 Populacja DG (Izhikevich)**.

> Wskazówka tempa: na każdy scenariusz ~45 s. Pokazuj zawsze TE SAME 3 miejsca:
> (1) metryki na górze (FR GC / FR FS / dekorelacja), (2) „budżet napięcia” GC,
> (3) raster / schemat obwodu. Dzięki temu widać zmianę „przed/po”.

---

## A · Punkt wyjścia — pełny obwód (wszystkie domyślne)

Ustawienia (domyślne — nie ruszaj nic poza upewnieniem się):

| Parametr | Wartość |
|---|---|
| Feedforward / Feedback / HMC | ✅ / ✅ / ✅ |
| W PP→GC | 4.0 |
| K_GC / K_FS / K_HMC | 10 / 5 / 10 |
| R_in / P_active / N_patterns | 0.75 / 0.25 / 3 |

**Co pokazać i powiedzieć:**
- **FR GC** rzadkie (~kilka Hz, flaga „rzadkie ✓”) — to jest reżim DG.
- **FR FS** w gammie (~50 Hz, flaga „gamma ✓”) — interneurony pracują szybko.
- **Dekorelacja > 0**: R_in 0.75 → R_out wyraźnie niżej.
- W „budżecie napięcia”: zielone (PP) pcha w górę, fioletowe (FS) ściąga w dół.

> To jest „zdrowy” punkt odniesienia. Teraz po kolei psujemy/zmieniamy mechanizmy.

---

## B · Rola hamowania — ablacja FF + FB

**Zmiana:** odznacz **Feedforward (PP→FS→GC)** i **Feedback (GC→FS→GC)**.

**Co się dzieje:**
- W budżecie napięcia **znika fioletowe pole** (brak g_in z FS).
- **FR GC rośnie** — GC strzelają gęsto (flaga może przejść w „za gęste ✗”).
- **Dekorelacja spada** (R_out rośnie, zbliża się do R_in).
- Na schemacie strzałki FS→GC robią się szare (nieaktywne).

**Puenta:** separacja nie bierze się z samego wejścia — to HAMOWANIE rozsuwa wzorce.
(Możesz włączyć z powrotem najpierw sam FF, potem FB, pokazując że oba dokładają.)

---

## C · Pobudliwość — parametr K_GC

Najpierw przywróć FF + FB (✅). Potem ruszaj **K_tonic GC**.

| Krok | K_GC | Efekt |
|---|---|---|
| 1 | 10 (domyślne) | rzadkie GC |
| 2 | **0** | próg G_crit=4 → GC bardzo gęste, FR skacze |
| 3 | **18** | próg ~22 → GC niemal milkną |

**Puenta:** jeden parametr (toniczne GABA) ustawia próg `G_crit = 4 + K`,
czyli „jak chętnie populacja strzela”. To samo, co liczyliśmy analitycznie (slajd 6).
Wróć do K_GC = 10.

---

## D · Mossy cells — ożywienie HMC

Domyślnie HMC są ciche (panel rastrów HMC pusty, „HMC nieaktywne (0 Hz)”).

**Zmiana:** rozwiń „Wagi Mossy Cells”, podnieś **W GC→HMC** z 1.0 → **14**.

**Co się dzieje:**
- **FR HMC** rośnie z 0 → kilka Hz (flaga „aktywne”).
- W budżecie napięcia rośnie **pomarańczowe pole** (re-ekscytacja HMC→GC).
- Panel „Rola Mossy Cells” interpretuje to liczbowo.
- (Opcjonalnie) odznacz/zaznacz **HMC** i porównaj R_out — netto efekt MC:
  re-ekscytacja GC (HMC→GC) kontra wzmocnienie hamowania (HMC→FS→GC).

**Puenta:** w domyślnym, rzadkim reżimie MC nie mają napędu; trzeba je świadomie
„zasilić”, by zobaczyć ich rolę. Wróć do W GC→HMC = 1.0.

---

## E · Drive wejścia — W PP→GC (czemu 400 Hz / W=4)

**Zmiana:** podnieś **W PP→GC** z 4.0 → **9**.

**Co się dzieje:**
- **FR GC** mocno rośnie (przesterowanie, „za gęste ✗”).
- **Dekorelacja spada** — gdy wszystkie GC strzelają, wzorce znów się nakładają.
- Budżet: zielone pole (PP) przebija G_crit prawie cały czas.

**Puenta:** punkt pracy z slajdu 5 (400 Hz, W=4 → GC ~6 Hz) nie jest przypadkowy —
zbyt mocny drive zabija separację tak samo jak brak hamowania. Wróć do W PP→GC = 4.

---

## (Opcjonalnie) tryb LIF — najprostsza intuicja

Przełącz tryb na **🧠 Pojedynczy neuron (LIF)**, ustaw **R_in ≈ 0.9**.
Pokaż wykres potencjału błonowego dwóch wzorców: mimo niemal identycznych
wejść, czasy spajków się różnią → R_out < R_in. To „separacja w pigułce”
na jednym neuronie, bez całego obwodu.

---

## Ściąga „co mówić przy każdej zmianie”

| Scenariusz | Jedno zdanie |
|---|---|
| A | „Tak wygląda zdrowy DG: rzadkie GC, FS w gammie, wzorce zdekorelowane.” |
| B | „Wyłączam hamowanie — separacja znika. To FS robi robotę.” |
| C | „Jeden parametr K = próg pobudzenia; stroi rzadkość kodu.” |
| D | „Mossy cells domyślnie śpią; po zasileniu re-ekscytują GC.” |
| E | „Za mocne wejście psuje separację tak samo jak brak hamowania.” |
