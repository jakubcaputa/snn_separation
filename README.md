# snn_separation — separacja wzorców w zakręcie zębatym (DG)

Model sieci spajkującej zakrętu zębatego (komórki ziarniste GC, interneurony FS,
mossy cells HMC) w Brian2, z interaktywnym narzędziem Streamlit. Służy do badania,
**co utrzymuje sieć w reżimie, w którym separuje wzorce** — i czy da się tym
sterować automatycznie.

Model jest ograniczany danymi patch-clamp Madara, Ewella i Jonesa (BioStudies
S-BSST219): te same bodźce wejściowe, cztery typy komórek, eksperyment
farmakologiczny przed/po gabazynie.

**Dokumentacja.** Zacznij od [article/PLAN_PUBLIKACJI.md](article/PLAN_PUBLIKACJI.md), sekcja „Plan od 2026-12-20”:
tam jest aktualny stan obu artykułów i dalsze kroki.

| plik | pytanie |
|---|---|
| [article/PLAN_PUBLIKACJI.md](article/PLAN_PUBLIKACJI.md) | **gdzie jesteśmy i co dalej** (artykuły PLOS CB i ECAI) |
| [STATUS.md](STATUS.md) | wyniki E1–E2 i stan do listopada 2026 (kod odsyła do numerów sekcji) |
| [experiments/e3_sparsity_third_factor/README.md](experiments/e3_sparsity_third_factor/README.md) | E3 — rzadkość jako trzeci czynnik uczenia (wyniki, mechanizm, dalsze kroki) |
| [experiments/calib_exvivo/README.md](experiments/calib_exvivo/README.md) | kalibracja do skrawka, R_w, przewidywanie dla gabazyny |
| `README.md` (ten) | jak zainstalować, uruchomić, gdzie co leży |
| [PLAN_BADAWCZY.md](archive/docs/PLAN_BADAWCZY.md) | hipotezy H1–H5 i plan E1–E7 — ⚠️ historyczny |
| [ml_paper.md](archive/docs/ml_paper.md) | pierwotny pomysł na artykuł ML (realizowany jako E3) — ⚠️ historyczny |
| [article/](article/) | drafty `plos_cb_draft.tex` i `ecai_draft.tex`, figury, prezentacja i jej notatki |

---

## Instalacja

Wymagany Python 3.11+.

```bash
git clone <repo> snn_separation
cd snn_separation

python -m venv snn_sep_venv
snn_sep_venv/Scripts/activate        # Windows
# source snn_sep_venv/bin/activate   # Linux/macOS

pip install -r requirements.txt
```

Główne zależności: Brian2 2.10, numpy 2.4, scipy, matplotlib 3.10, scikit-learn,
neo 0.14 (odczyt Axographu), streamlit 1.57, pytest.

Dane (`dataset/`) i PDF-y prac (`papers/`) są poza gitem. Dane pobierz
z BioStudies **S-BSST219** i rozpakuj do `dataset/`.

---

## Uruchamianie

```bash
# narzędzie interaktywne (główny produkt)
snn_sep_venv/Scripts/python.exe -m streamlit run interactive_dg.py

# kalibracja punktu pracy
cd experiments
python -m dg_core.calibrate --preset madar
python -m dg_core.madar_intrinsics          # wymaga dataset/

# eksperymenty — każdy ma --preset quick (minuty) i --preset full
cd e1_regime_map        && python run_regime_map.py --preset quick
python analyze_regime_map.py            # E1  — figura + werdykt H1
python run_matched_activity.py --preset quick   # E1′ — wersja poprawiona
python analyze_matched_activity.py      # E1′ — figura + werdykt H1′
python run_matched_activity.py --preset wide   # E1″ — szerszy sweep (1280 pkt)
python analyze_matched_activity_wide.py        # E1″ — figury + test zapisany z góry
python run_runaway_confirm.py --preset full --jobs 16   # E1‴ — test potwierdzający ucieczki
python run_runaway_confirm.py --preset full --analyze   # E1‴ — figura + werdykt
cd ../e2_motif_attribution
python run_lesion_grid.py --preset quick
python analyze_motifs.py --in results/lesion_grid_quick.npz
```

Na HPC (Athena/PLGrid) — skrypty `hpc/athena_*.sbatch`:

```bash
cd experiments/hpc
sbatch athena_e1_matched_activity.sbatch        # E1′ — aktualny, ~40 min
# E1″ — na plgrid-now (limit 16 CPU / 1 h / jedno zadanie), 3 shardy po kolei:
sbatch --export=ALL,SHARD=0,N_SHARDS=3 athena_e1_matched_activity_wide.sbatch
sbatch athena_e1_regime_map.sbatch              # E1 stary (wynik negatywny, sek. 3.2)
sbatch --array=0-7 athena_e2_attribution.sbatch
sbatch --array=0-7 athena_readout.sbatch classification
```

Venv na Athenie (raz, przed pierwszym sbatchem) — Brian2 2.10 i numpy 2.4
wymagają Pythona ≥3.11, a moduł `Python/3.10.4` jest za stary, więc interpreter
bierzemy z Miniconzy:

```bash
module load Miniconda3/25.7.0-2
python -m venv $SCRATCH/venvs/snn_sep_venv
$SCRATCH/venvs/snn_sep_venv/bin/pip install -r requirements.txt joblib scipy scikit-learn pytest
```

Każdy skrypt wspiera `--shard i --n-shards N` → job array SLURM; analiza scala
shardy po globie. Grant jest już wpisany (`plgdyplomanci8-gpu-a100; grant 7 wygasł 2026-10-27`).

⚠️ **Athena nie ma partycji CPU-only.** `plgrid-gpu-a100` wymaga `--gpus`, więc
joby alokują 1 GPU, którego Brian2 nie używa, i **rozliczają się w godzinach GPU**
(`gpu=1`, `cpu=0.0625`). Dlatego liczba tasków w arrayu jest tu dobierana do
kosztu, a nie do dostępnych rdzeni: E1 (`full` = 450 punktów ≈ 2 h rdzenia) mieści
się w JEDNYM tasku na 16 CPU, a 20-taskowy array z wersji na Aresa kosztowałby
20 godzin GPU zamiast jednej. 16 CPU jest „darmowe" — mieści się w rozliczeniu
tego jednego GPU.

⚠️ O cache'u Brian2 dwie rzeczy, bo komentarze w skryptach na Aresa myliły w obie
strony. Po pierwsze **`BRIAN2_CACHE_DIR` nie istnieje** — Brian2 bierze katalog
z Cythona (`CYTHON_CACHE_DIR`, domyślnie `$HOME/.cython`), więc tamto ustawienie
było bezskuteczne. Po drugie **w tym projekcie i tak nic się nie kompiluje**:
`dg_core/circuit.py` ustawia `prefs.codegen.target = 'numpy'`, więc cache zostaje
pusty i ostrzeżenie o „losowo padającym jobie" nie dotyczy tej konfiguracji.
Skrypty ustawiają `CYTHON_CACHE_DIR` na task jako zabezpieczenie na wypadek
przełączenia targetu na `cython`.

### Testy

```bash
snn_sep_venv/Scripts/python.exe -m pytest tests/ -q
```

20 testów: regresja modelu, zgodność warstwy E3 (torch) z Brian2 (domyślna konfiguracja musi zostawać bit-w-bit
identyczna) i poprawność kalibracji.

---

## Struktura repozytorium

```
interactive_dg.py          narzędzie Streamlit: pojedynczy neuron (LIF), sieć (Izhikevich)
slice_mode.py              i tryb skrawka z gabazyną (model wprost z experiments/dg_core)
dg_params.py               jedyne źródło prawdy dla częstotliwości wejścia PP
                           (40 włókien × 10 Hz = 400 Hz aggregate)

experiments/               łańcuch eksperymentalny bez GUI — z linii poleceń,
  dg_core/                 z shardingiem pod HPC
  e1_regime_map/
  e2_motif_attribution/
  e3_sparsity_third_factor/   (PyTorch, nie Brian2)
  calib_exvivo/            kalibracja do skrawka (dane Madara)
  readout_deferred/
  hpc/

article/                   drafty (plos_cb_draft.tex, ecai_draft.tex), plan publikacji, figury,
                           skrypty figur, prezentacja .pptx
korespondencja/            maile z prof. Błasiak (archiwum/ — szkice niewysłane)

tests/                     regresja modelu i kalibracji
archive/                   skrypty i dokumenty, które zrobiły swoje — patrz archive/README.md
dataset/                   dane Madara (poza gitem)
papers/                    literatura w PDF (poza gitem)
```

`interactive_dg.py` jest do **oglądania** obwodu (suwaki, wykresy); `experiments/`
do **liczenia**.

### `experiments/dg_core/` — jedno źródło modelu

Headless port obwodu z `interactive_dg.py`: te same równania Izhikevicza, te same
kanały synaptyczne, kanon częstotliwości z `dg_params.py`.

| plik | zawartość |
|---|---|
| `params.py` | `DGConfig` — pełna konfiguracja (zamrożona dataclass, nadaje się na klucz cache) |
| `circuit.py` | `simulate()` — jedna próba obwodu GC/FS/HMC |
| `patterns.py` | wzorce o zadanym R_in, klasy z zaszumionymi próbami, spajki PP |
| `metrics.py` | dekorelacja, rzadkość, Shapley, bateria metryk informacyjnych |
| `calibrate.py` | kalibracja do zadanego **punktu pracy** (błona, P(AP), bilans hamowania) |
| `madar_intrinsics.py` | właściwości błony wyciągnięte wprost z adnotacji Madara |
| `viz.py` | wspólna paleta (Okabe–Ito) i styl figur |

⚠️ **`dg_core/` i `interactive_dg.py` muszą trzymać ten sam model.** Zmiana
w obwodzie ma trafić w oba miejsca — inaczej powstaje drugie źródło prawdy
i wyniki eksperymentów przestają odpowiadać temu, co widać w narzędziu.

Dwa kanały istnieją, ale są **domyślnie wyłączone**, więc obwód bez nich jest
numerycznie identyczny z wersją sprzed ich dodania: `W_FS_HMC` — hamowanie mossy
cells (zmienna hipotezy H2), `W_FS_FS` — wzajemne hamowanie interneuronów, bez
którego FS nie mają żadnego hamowania synaptycznego.

### Foldery eksperymentów

Nazwy folderów odpowiadają eksperymentom E1–E7 z planu badawczego, żeby nie trzeba
było tłumaczyć numeracji. **Każdy folder odpowiada na jedno pytanie.**

| folder | pytanie | testuje |
|---|---|---|
| `e1_regime_map/` | **ile** hamowania jest optymalne — czy istnieje okno funkcjonalne | H1, H2 |
| `e2_motif_attribution/` | **który** motyw hamowania niesie separację | który motyw tworzy okno |
| `e3_sparsity_third_factor/` | czy sterowanie rzadkością sygnałem nowości zmniejsza zapominanie (Split-MNIST, zadanie separacji) | H-E3a…e, E3.4–E3.9h |
| `calib_exvivo/` | kalibracja modelu do skrawka, R_w, przewidywanie dla gabazyny | uwaga B1 prof. Błasiak |
| `readout_deferred/` | czy DG pomaga odbiorcy downstream | 1A zamknięte, 1B odłożone |
| `hpc/` | skrypty SLURM na Athenie (PLGrid); łańcuch E3 `e3_driver.sh` + `e3_queue.txt` | — |

Statusy i wyniki: [STATUS.md](STATUS.md) sek. 3. Eksperymenty jeszcze niezbudowane
(E3-S, E4–E7) i pełne brzmienie hipotez: [PLAN_BADAWCZY.md](archive/docs/PLAN_BADAWCZY.md).
E3 i kalibracja mają własne README w folderach. Kod E3 jest osobną bazą kodu od
`snn_stdp_vs_surrogate_gradient` (to repo najwyżej importujemy, nie modyfikujemy).

---

## Artykuł i prezentacja

```bash
python article/make_article_figures.py   # figury artykułu + figury slajdów (article/figures/slides/)
python article/build_presentation.py     # article/prezentacja_stan_prac.pptx
```

Oba drafty kompilują się na Overleafie (`pdflatex`, dwa przebiegi, bez bibtexa — bibliografia jest inline)
i lokalnie przez `tectonic`. Objaśnienie prezentacji slajd po slajdzie: [article/prezentacja_notatki.md](article/prezentacja_notatki.md).

Figury i deck są **generowane, nie wklejane** — liczby biorą się z
`experiments/*/results/*.npz` albo z jawnie oznaczonych wartości zapisanych w STATUS.
Po przeliczeniu sweepów wystarczy uruchomić oba skrypty ponownie.

⚠️ `.gitignore`: figury artykułu (`article/figures/*.png`) są wyjątkiem i trafiają do
repo, bo Overleaf bierze je z gita. Figury slajdów i plik `.pptx` są ignorowane jak
reszta `*.png`/`*.pptx` — odtwarza się je dwoma poleceniami wyżej.

---

## ⚠️ Zanim uruchomisz nowy sweep

Cztery pułapki, z których **każda już raz cicho zepsuła wynik**: skalowanie sieci
przez `scaled(N)` · dwa reżimy mossy cells · separacja czy wyciszenie · potrójna
rola `K_GC`. Opis i konsekwencje: [PLAN_BADAWCZY.md](archive/docs/PLAN_BADAWCZY.md) sek. 3.5.
Przeczytaj, zanim dopiszesz nową siatkę — nie po tym, jak wyniki wyjdą dziwne.

---

## Odtwarzalność

Parametry dodane we wrześniu 2026 mają wartości neutralne (`p_rel = 1.0`,
`delay_jitter_ms = 0.0`, `W_FS_FS = 0.0`, `b_gc = 0.2`), a przy `p_rel ≥ 1.0` kod
bierze gałąź, która nie zużywa ani jednej liczby losowej. Hash spajków domyślnej
konfiguracji jest identyczny ze stanem sprzed tych zmian — **żaden wcześniejszy
wynik nie wymaga przeliczenia.** Pilnują tego testy w [tests/](tests/).

Standard odtwarzalności docelowy dla publikacji (determinizm przebiegów, YAML-e
konfiguracji, warstwy danych na Zenodo, kontener):
[PLAN_BADAWCZY.md](archive/docs/PLAN_BADAWCZY.md) sek. 7.3.

---

## Licencja i atrybucja

Kod: BSD-3-Clause (planowane przy publikacji repo). Dane wejściowe pochodzą
z Madar, Ewell & Jones, *PLOS Computational Biology* 2019 — kod referencyjny na
licencji MIT, nagrania na BioStudies S-BSST219. Surowych nagrań nie
redystrybuujemy.
