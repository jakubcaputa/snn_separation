"""
article/build_presentation_blasiak.py — prezentacja dla prof. Anny Błasiak
i jej doktorantek (Oli i Kingi): główne wyniki artykułu PLOS Computational Biology,
kalibracja do skrawków, przewidywania dla gabazyny (Wariant A vs B) i aplikacja.

Uruchomienie:
    python article/build_presentation_blasiak.py

Wynik:
    article/prezentacja_blasiak_plos.pptx
"""
from __future__ import annotations

from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).parent
FIG = HERE / "figures"
OUT = HERE / "prezentacja_blasiak_plos.pptx"

# Paleta spójna z figurami artykułu (Okabe-Ito + Navy)
NAVY = RGBColor(0x1B, 0x2A, 0x41)
DARK_SLATE = RGBColor(0x28, 0x3C, 0x56)
INK = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x5B, 0x6B, 0x7B)
LIGHT = RGBColor(0xF4, 0xF6, 0xF9)
BORDER = RGBColor(0xD8, 0xE0, 0xEA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0xD5, 0x5E, 0x00)      # cynober
BLUE = RGBColor(0x00, 0x72, 0xB2)
GREEN = RGBColor(0x00, 0x9E, 0x73)
SOFT_ACC = RGBColor(0xFC, 0xEE, 0xE3)
SOFT_BLUE = RGBColor(0xE8, 0xF3, 0xFA)
SOFT_GREEN = RGBColor(0xE6, 0xF6, 0xF0)

HEAD = "Cambria"
BODY = "Calibri"
W, H = Inches(13.333), Inches(7.5)


def _bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _bullet(p):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Emu(Inches(0.24))))
    pPr.set("indent", str(-Emu(Inches(0.24))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    bu = etree.SubElement(pPr, qn("a:buChar"))
    bu.set("char", "•")


def _text(slide, x, y, w, h, runs, *, size=15, color=INK, font=BODY, bold=False,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.04,
          line_spacing=1.15, bullets=False, space_after=5):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    m = Inches(margin)
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = m
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        if line_spacing:
            p.line_spacing = line_spacing
        if bullets:
            _bullet(p)
        pieces = para if isinstance(para, list) else [(para, {})]
        for item in pieces:
            txt, opt = item if isinstance(item, tuple) else (item, {})
            r = p.add_run()
            r.text = txt
            f = r.font
            f.name = opt.get("font", font)
            f.size = Pt(opt.get("size", size))
            f.bold = opt.get("bold", bold)
            f.italic = opt.get("italic", False)
            f.color.rgb = opt.get("color", color)
    return tb


def _box(slide, x, y, w, h, fill, *, line=None, line_w=1.0, radius=0.05):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shp.adjustments[0] = radius
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    return shp


def _rect(slide, x, y, w, h, fill):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    return shp


def _pic_fit(slide, path: Path, x, y, max_w, max_h):
    im_w, im_h = Image.open(path).size
    aspect = im_w / im_h
    box_aspect = max_w / max_h
    if aspect > box_aspect:
        w = max_w
        h = max_w / aspect
    else:
        h = max_h
        w = max_h * aspect
    dx = (max_w - w) / 2
    dy = (max_h - h) / 2
    return slide.shapes.add_picture(str(path), int(x + dx), int(y + dy), width=int(w), height=int(h))


def _header(slide, kicker, title, slide_num, total):
    _bg(slide, WHITE)
    _rect(slide, Inches(0), Inches(0), W, Inches(0.08), NAVY)
    _text(slide, Inches(0.55), Inches(0.22), Inches(10.5), Inches(0.30),
          kicker.upper(), size=10.5, bold=True, color=GREEN, margin=0, space_after=0)
    _text(slide, Inches(0.55), Inches(0.48), Inches(12.2), Inches(0.62),
          title, size=23.5, font=HEAD, bold=True, color=NAVY, margin=0, space_after=0)
    _rect(slide, Inches(0.55), Inches(1.12), Inches(12.23), Inches(0.02), BORDER)
    _text(slide, Inches(0.55), Inches(7.12), Inches(9.5), Inches(0.28),
          "Model zakrętu zębatego (DG) · Wyniki do artykułu PLOS Computational Biology · grudzień 2026",
          size=9.5, color=MUTED, margin=0, space_after=0)
    _text(slide, Inches(11.6), Inches(7.12), Inches(1.18), Inches(0.28),
          f"{slide_num} / {total}", size=9.5, bold=True, color=MUTED,
          align=PP_ALIGN.RIGHT, margin=0, space_after=0)


def _notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def _table(slide, x, y, w, h, headers, rows, col_widths, *, font_size=12, highlight_cols=()):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), x, y, w, h)
    tbl = tbl_shape.table
    for j, cw in enumerate(col_widths):
        tbl.columns[j].width = cw

    for j, h_txt in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_txt
        r.font.name = BODY
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for i, row in enumerate(rows):
        bg = LIGHT if i % 2 == 1 else WHITE
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            if j in highlight_cols:
                cell.fill.fore_color.rgb = SOFT_ACC if j == highlight_cols[-1] else SOFT_BLUE
            else:
                cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = BODY
            r.font.size = Pt(font_size)
            r.font.bold = (j == 0 or j in highlight_cols)
            r.font.color.rgb = NAVY if j in highlight_cols else INK
    return tbl_shape


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]
    TOTAL = 10

    # ── SLAJD 1: Tytułowy ─────────────────────────────────────────────────────
    s = prs.slides.add_slide(blank)
    _bg(s, NAVY)
    _rect(s, Inches(0), Inches(0), Inches(0.28), H, GREEN)
    _text(s, Inches(0.95), Inches(1.25), Inches(11.2), Inches(0.45),
          "SPOTKANIE Z ZESPOŁEM PROF. ANNY BŁASIAK · WYNIKI DO ARTYKUŁU PLOS CB",
          size=12.5, bold=True, color=RGBColor(0x56, 0xD6, 0xAE), margin=0)
    _text(s, Inches(0.95), Inches(1.85), Inches(11.4), Inches(2.00),
          "Co naprawdę mierzą wskaźniki\nseparacji wzorców w zakręcie zębatym?",
          size=38, font=HEAD, bold=True, color=WHITE, margin=0, line_spacing=1.12)
    _rect(s, Inches(0.95), Inches(4.02), Inches(3.2), Inches(0.05), GREEN)
    _text(s, Inches(0.95), Inches(4.28), Inches(11.0), Inches(1.25),
          "Model sieci spajkującej DG skalibrowany do nagrań ze skrawków (Madar i in. 2019),\n"
          "wpływ aktywności, rzetelności i nierównego hamowania, przewidywania dla gabazyny\n"
          "oraz otwarte narzędzie interaktywne dla eksperymentatorów.",
          size=17, color=RGBColor(0xD8, 0xE2, 0xEE), margin=0, line_spacing=1.25)
    _text(s, Inches(0.95), Inches(6.55), Inches(11.4), Inches(0.45),
          "Jakub Caputa  ·  grudzień 2026  ·  przygotowanie manuskryptu do PLOS Computational Biology",
          size=12.5, color=RGBColor(0xA6, 0xB7, 0xCC), margin=0)
    _notes(s, "Prezentacja przygotowana dla prof. Anny Błasiak oraz Oli i Kingi: pokazuje, jak ich uwagi z października przekształciły model w wersję skrawkową, jakie są główne wnioski artykułu PLOS CB i jak ich dane gabazynowe mogą rozstrzygnąć dwa warianty przewidywań.")

    # ── SLAJD 2: Pytanie i architektura obwodu ────────────────────────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Kontekst i model", "Mikroobwód zakrętu zębatego z rozdzielonym hamowaniem", 2, TOTAL)

    _pic_fit(s, FIG / "fig2-circuit.png", Inches(0.55), Inches(1.32), Inches(6.25), Inches(5.35))

    _box(s, Inches(7.00), Inches(1.35), Inches(5.78), Inches(2.60), SOFT_BLUE, line=BLUE, line_w=1.2)
    _text(s, Inches(7.22), Inches(1.48), Inches(5.35), Inches(0.35),
          "Główne pytanie artykułu:", size=14.5, bold=True, color=NAVY, margin=0)
    _text(s, Inches(7.22), Inches(1.88), Inches(5.35), Inches(1.95), [
        [("Gdy mierzymy separację wzorców jako spadek korelacji (", {}),
         ("R_in − R_out", {"bold": True}),
         ("), ile z tego wyniku daje samo hamowanie w obwodzie, a ile pochodzi z tego, ", {}),
         ("ile komórek strzela, jak często i jak powtarzalnie?", {"bold": True, "color": ACCENT})],
        [("Metoda: ", {"bold": True, "color": NAVY}),
         ("najpierw bisekcją wyrównujemy poziom aktywności (frakcję aktywnych GC lub ich częstotliwość), a dopiero potem zmieniamy hamowanie fazowe.")],
    ], size=13, margin=0, space_after=8)

    _box(s, Inches(7.00), Inches(4.15), Inches(5.78), Inches(2.70), LIGHT, line=BORDER)
    _text(s, Inches(7.22), Inches(4.28), Inches(5.35), Inches(0.35),
          "Co zmieniliśmy po Pani uwagach z 22 października:", size=13.5, bold=True, color=GREEN, margin=0)
    _text(s, Inches(7.22), Inches(4.68), Inches(5.35), Inches(2.05), [
        "Przeszliśmy z samego ciągłego tła na reżim skrawka: salwy wejściowe jak w protokołach Madara (zsumowane EPSP 40 włókien z zawodnością synaptyczną p_rel).",
        "Dodaliśmy kanały FS→FS i FS→HMC oraz sprawdziliśmy skalowanie do 2000 GC i drugi model neuronu (LIF).",
        "Wszędzie raportujemy powtarzalność odpowiedzi R_w obok separacji.",
    ], size=12.5, bullets=True, margin=0, space_after=6)
    _notes(s, "Rozdzielenie hamowania tonicznego (K_GC) i fazowego (W_FS→GC) pozwala bezpośrednio badać, co robi każdy składnik, także w kontekście dysocjacji receptorów α5 vs α2 (Engin i in. 2015).")

    # ── SLAJD 3: Zakotwiczenie punktu pracy w danych patch-clamp ──────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Zakotwiczenie w danych", "Punkt pracy modelu wynika z nagrań patch-clamp (Madar i in. 2019)", 3, TOTAL)

    _pic_fit(s, FIG / "fig3-operating-point.png", Inches(0.55), Inches(1.28), Inches(12.23), Inches(4.25))

    _box(s, Inches(0.55), Inches(5.68), Inches(3.90), Inches(1.22), LIGHT, line=BORDER)
    _text(s, Inches(0.72), Inches(5.78), Inches(3.55), Inches(1.02), [
        [("Reżim fluktuacyjny (panel a)", {"bold": True, "color": NAVY, "size": 13})],
        [("Średni napęd PP (8 mV) leży poniżej progu odpalenia G_crit = 4 + K_GC → komórki strzelają na fluktuacjach (kod rzadki).", {"size": 11.8})],
    ], margin=0, space_after=3)

    _box(s, Inches(4.71), Inches(5.68), Inches(3.90), Inches(1.22), LIGHT, line=BORDER)
    _text(s, Inches(4.88), Inches(5.78), Inches(3.55), Inches(1.02), [
        [("V_rest zgodne z danymi (panel b)", {"bold": True, "color": GREEN, "size": 13})],
        [("42 nagrane GC: mediana −76 mV (IQR −81…−70 mV). Ogranicza to K_GC do zakresu 0–13.6 (w skrawku: K_GC = 6.24 → −76 mV).", {"size": 11.8})],
    ], margin=0, space_after=3)

    _box(s, Inches(8.88), Inches(5.68), Inches(3.90), Inches(1.22), LIGHT, line=BORDER)
    _text(s, Inches(9.05), Inches(5.78), Inches(3.55), Inches(1.02), [
        [("Zróżnicowanie komórek", {"bold": True, "color": ACCENT, "size": 13})],
        [("Rozrzut pobudliwości między GC (K_sd = 2.5) odtwarza obserwowaną zmienność odpowiedzi między komórkami w skrawku.", {"size": 11.8})],
    ], margin=0, space_after=3)
    _notes(s, "Dane z BioStudies S-BSST219 (po deduplikacji po ID komórki) dają medianę V_rest = -76 mV dla 42 komórek GC. Warto zwrócić uwagę na otwartą rozbieżność τ_m (~3 ms w adnotacjach Madara).")

    # ── SLAJD 4: Pułapki pomiaru w reżimie z tłem ─────────────────────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Wynik 1 · Pułapki pomiaru", "Bez kontroli aktywności wskaźniki mierzą głównie ciszę, nie obwód", 4, TOTAL)

    _pic_fit(s, FIG / "fig4-findings.png", Inches(0.45), Inches(1.30), Inches(12.43), Inches(3.65))

    cards = [
        ("(a) „Optimum” = próg analizy",
         "Separacja rośnie monotonicznie, gdy sieć cichnie. Pozorne maksimum zawsze ląduje tuż nad progiem odrzucania cichych punktów (2% → 20%).", ACCENT),
        ("(b) Nulle biorą obwód w kleszcze",
         "Permutacja wyjścia niszczy całą informację (r_out ≈ 0), a losowa projekcja prawie nie dekoreluje. 61% przewagi DG daje już sam próg neuronu.", BLUE),
        ("(c) Shapley bez kontroli = aktywność",
         "W analizie lezji motywów (FF/FB/MC) udział motywów koreluje z odsetkiem aktywnych GC w r = −0.97; permutacja w ogóle nie zmienia Shapleya.", GREEN),
        ("(d) Dekoder liniowy nie zyskuje",
         "Klasyfikator liniowy rozpoznaje zaszumione wzorce lepiej z surowego wejścia (94%) niż z wyjścia DG (88.5%).", NAVY),
    ]
    x = Inches(0.55)
    cw = Inches(2.90)
    gap = Inches(0.21)
    for title_c, desc_c, col in cards:
        _box(s, x, Inches(5.12), cw, Inches(1.82), LIGHT, line=col, line_w=1.1)
        _text(s, x + Inches(0.14), Inches(5.22), cw - Inches(0.28), Inches(1.62), [
            [(title_c, {"bold": True, "size": 12.2, "color": col})],
            [(desc_c, {"size": 11.3, "color": INK})],
        ], margin=0, space_after=4)
        x += cw + gap
    _notes(s, "Cztery niezależne obserwacje pokazują, że klasyczny indeks dekorelacji bez kontroli aktywności przypisuje zasługę obwodowi za to, co jest po prostu spadkiem aktywności.")

    # ── SLAJD 5: Kluczowy wynik mechanistyczny — skala i nierówne hamowanie ──
    s = prs.slides.add_slide(blank)
    _header(s, "Wynik 2 · Skala i mechanizm", "Przy wyrównanej aktywności hamowanie fazowe NIE poprawia separacji", 5, TOTAL)

    _pic_fit(s, FIG / "fig9-scale.png", Inches(0.55), Inches(1.28), Inches(12.23), Inches(4.05))

    _box(s, Inches(0.55), Inches(5.48), Inches(6.00), Inches(1.45), SOFT_ACC, line=ACCENT, line_w=1.3)
    _text(s, Inches(0.75), Inches(5.58), Inches(5.60), Inches(1.25), [
        [("W większej sieci (2000 GC) hamowanie fazowe POGARSZA separację:", {"bold": True, "color": ACCENT, "size": 13.5})],
        [("Przy tym samym odsetku aktywnych GC (5%, 10%, 20%): w 200 GC brak efektu, ale w 2000 GC separacja spada o ", {"size": 12.2}),
         ("−0.10 do −0.18 (p < 10⁻⁵)", {"bold": True, "size": 12.2}),
         (". W reżimie skrawka kierunek jest ten sam, ale efekt słabszy (2 z 18 testów).", {"size": 12.2})],
    ], margin=0, space_after=4)

    _box(s, Inches(6.78), Inches(5.48), Inches(6.00), Inches(1.45), SOFT_BLUE, line=BLUE, line_w=1.3)
    _text(s, Inches(6.98), Inches(5.58), Inches(5.60), Inches(1.25), [
        [("Dlaczego? Mechanizm nierównego hamowania (P5b):", {"bold": True, "color": BLUE, "size": 13.5})],
        [("W 2000 GC rzadkie losowe połączenia FS→GC (5%) hamują część komórek trwale słabiej niż inne, więc te same GC odpowiadają na różne wzorce. ", {"size": 12.2}),
         ("Wyrównanie hamowania (niebieska krzywa)", {"bold": True, "color": BLUE, "size": 12.2}),
         (" całkowicie usuwa ten spadek.", {"size": 12.2})],
    ], margin=0, space_after=4)
    _notes(s, "To najważniejszy wynik mechanistyczny pracy: w sieci 2000 GC z rzadkim, losowym okablowaniem hamującym (bardziej realistycznym niż 50% w sieci 200 GC) nieustrukturyzowane hamowanie fazowe wprowadza nierównomierność między komórkami, co obniża separację. Zgodne też z Engin i in. (2015) o tonicznym vs fazowym hamowaniu.")

    # ── SLAJD 6: Reżim skrawka — „separacja przez szum” i informacja ──────────
    s = prs.slides.add_slide(blank)
    _header(s, "Wynik 3 · Reżim skrawka", "„Separacja przez szum” i porównanie z miarami informacyjnymi", 6, TOTAL)

    _pic_fit(s, FIG / "fig8-slice-separation.png", Inches(0.45), Inches(1.26), Inches(12.43), Inches(3.48))

    _box(s, Inches(0.55), Inches(4.88), Inches(6.00), Inches(2.06), SOFT_ACC, line=ACCENT, line_w=1.2)
    _text(s, Inches(0.75), Inches(4.98), Inches(5.60), Inches(1.88), [
        [("Separacja czasowa (panele a–b): potwierdzenie Pani ostrzeżenia", {"bold": True, "color": ACCENT, "size": 12.5})],
        [("Przy niskiej aktywności (1.5 Hz) silniejsze hamowanie podnosi indeks R_in − R_b (z 0.24 do 0.57), bo gwałtownie spada powtarzalność odpowiedzi R_w (0.75 → 0.24). Dyskryminowalność R_w − R_b przy tym SPADA.", {"size": 11.5})],
        [("Ten sam efekt pojawia się w sieci 2000 GC oraz w modelu LIF (P5/P6).", {"bold": True, "size": 11.4, "color": NAVY})],
    ], margin=0, space_after=4)

    _box(s, Inches(6.78), Inches(4.88), Inches(6.00), Inches(2.06), SOFT_GREEN, line=GREEN, line_w=1.2)
    _text(s, Inches(6.98), Inches(4.98), Inches(5.60), Inches(1.88), [
        [("Test z miarami informacyjnymi Birda i in. (2024) (P4b / P4c):", {"bold": True, "color": GREEN, "size": 12.5})],
        [("Przetasowanie czasów impulsów (niszczące >99.8% informacji I) PODNOSI indeks R_in − R_b w 30/30 warunków.", {"size": 11.5})],
        [("Na bodźcu Poissona przy 3 Hz informacja I spada w 5/5 sieci wraz z R_w, podczas gdy R_in − R_b rośnie — ale przy 1.5 i 6 Hz miary potrafią iść w przeciwne strony.", {"size": 11.5})],
    ], margin=0, space_after=4)
    _notes(s, "Panele c i d pokazują też, jak ważny jest wybór zmiennej kontrolowanej: w reżimie skrawka przy wyrównanej częstotliwości hamowanie fazowe podnosi frakcję aktywnych GC (panel d), co sztucznie obniża dekorelację przestrzenną.")

    # ── SLAJD 7: Kalibracja do skrawków Madara i walidacja na 110 GC ──────────
    s = prs.slides.add_slide(blank)
    _header(s, "Wynik 4 · Kalibracja do skrawka", "Dopasowanie do danych Madara i walidacja poza próbą (110 GC)", 7, TOTAL)

    _pic_fit(s, FIG / "fig7-slice.png", Inches(0.50), Inches(1.26), Inches(12.33), Inches(3.52))

    _box(s, Inches(0.55), Inches(4.90), Inches(6.00), Inches(2.04), LIGHT, line=BLUE, line_w=1.2)
    _text(s, Inches(0.75), Inches(5.00), Inches(5.60), Inches(1.86), [
        [("Walidacja poza próbą na 110 GC Madara (P1, bez dopasowania):", {"bold": True, "color": BLUE, "size": 12.2})],
        [("Kolejność 10 protokołów wg R_b: ", {"bold": True}), ("Spearman ρ = 0.79 (kryterium ≥ 0.70 ✓).")],
        [("Kierunek separacji (R_in − R_b > 0): ", {"bold": True}), ("zgadza się w 9/9 protokołów (✓).")],
        [("Ograniczenie: ", {"bold": True, "color": ACCENT}), ("poziom R_w w modelu mało zmienia się między protokołami (3/10 w ±0.10); brak burstów po gabazynie.")],
    ], size=11.3, margin=0, space_after=3)

    _box(s, Inches(6.78), Inches(4.90), Inches(6.00), Inches(2.04), SOFT_ACC, line=ACCENT, line_w=1.2)
    _text(s, Inches(6.98), Inches(5.00), Inches(5.60), Inches(1.86), [
        [("Kluczowy wniosek z panelu (c) — identyfikowalność gabazyny (P2):", {"bold": True, "color": ACCENT, "size": 12.2})],
        [("Siedem par komórek przed/po 100 nM gabazyny u Madara NIE rozstrzyga między dwoma mechanizmami:", {"size": 11.4})],
        [("• Wariant A: blok ~30% fazowego + ~30% tonicznego (×1.77 vs dane ×1.6)", {"bold": True, "size": 11.3})],
        [("• Wariant B: blok ~71% fazowego (Stell & Mody), toniczne bez zmian (×1.59)", {"bold": True, "size": 11.3})],
    ], margin=0, space_after=3)
    _notes(s, "Zwróć uwagę na panel (c): po poprawce P2 uczciwie pokazujemy oba mechanizmy gabazyny — zarówno blok mieszany (A), jak i silniejszy blok czysto fazowy 71% (B) mieszczą się w IQR danych Madara.")

    # ── SLAJD 8: Prospektywne przewidywanie dla danych Oli i Kingi ────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Przewidywanie dla eksperymentu", "Jak dane Oli i Kingi mogą rozstrzygnąć Wariant A vs Wariant B", 8, TOTAL)

    _text(s, Inches(0.55), Inches(1.26), Inches(12.23), Inches(0.56),
          "Przewidywania zapisane w repozytorium PRZED jakimkolwiek wglądem w nowe dane "
          "(Wariant A: 27.10.2026; Wariant B: 10.12.2026). Protokół: R_in = 0.75, 10 Hz, 5 powtórzeń, bin 10 ms.",
          size=12.5, color=INK, margin=0)

    _table(
        s, Inches(0.55), Inches(1.90), Inches(12.23), Inches(2.90),
        ["Miara (mediana po GC)", "Kontrola\n(model)", "Wariant A\nfazowe −30%, toniczne −30%", "Wariant B\nfazowe −71%, toniczne 0%"],
        [
            ["Częstotliwość GC (zmiana)", "3.2 Hz", "×1.82  (+2.3 Hz)", "×1.62  (+1.8 Hz)"],
            ["Powtarzalność R_w", "0.42", "0.75  (+0.33)", "0.61  (+0.19)"],
            ["Podobieństwo wyjść R_b", "0.32", "0.57  (+0.25)", "0.47  (+0.15)"],
            ["Separacja  R_in − R_b", "0.44", "0.19  (−0.25)", "0.29  (−0.15)"],
        ],
        [Inches(3.43), Inches(1.80), Inches(3.50), Inches(3.50)],
        font_size=13, highlight_cols=(2, 3),
    )

    _box(s, Inches(0.55), Inches(5.05), Inches(5.95), Inches(1.85), SOFT_BLUE, line=BLUE, line_w=1.2)
    _text(s, Inches(0.75), Inches(5.18), Inches(5.55), Inches(1.62), [
        [("Co łączy oba warianty (kryterium falsyfikacji):", {"bold": True, "color": BLUE, "size": 13.5})],
        [("W obu wariantach gabazyna podnosi częstotliwość GC, podnosi R_w oraz R_b, i obniża separację R_in − R_b. Odwrócenie któregokolwiek z tych czterech kierunków falsyfikuje model.", {"size": 12.3})],
    ], margin=0, space_after=5)

    _box(s, Inches(6.83), Inches(5.05), Inches(5.95), Inches(1.85), SOFT_GREEN, line=GREEN, line_w=1.2)
    _text(s, Inches(7.03), Inches(5.18), Inches(5.55), Inches(1.62), [
        [("Co je wyraźnie rozdziela:", {"bold": True, "color": GREEN, "size": 13.5})],
        [("Skala skoku R_w (0.75 vs 0.61) i R_b (0.57 vs 0.47) oraz bezpośrednia informacja farmakologiczna: czy używane stężenie gabazyny obniża też prąd toniczny i jaki % fazowych IPSC blokuje.", {"size": 12.3})],
    ], margin=0, space_after=5)
    _notes(s, "To jest bezpośredni punkt styku między modelem a eksperymentami Oli i Kingi: model nie tylko opisuje stare dane Madara, ale daje konkretny, ilościowy test rozróżniający dwa mechanizmy działania gabazyny.")

    # ── SLAJD 9: Nowa aplikacja interaktywna + checklista raportowania ────────
    s = prs.slides.add_slide(blank)
    _header(s, "Narzędzie i standard raportowania", "Nowy tryb „Skrawek: gabazyna” w aplikacji + 5 zasad raportowania", 9, TOTAL)

    # Lewa karta: aplikacja
    _box(s, Inches(0.55), Inches(1.35), Inches(5.95), Inches(5.55), LIGHT, line=BLUE, line_w=1.4)
    _rect(s, Inches(0.55), Inches(1.35), Inches(5.95), Inches(0.46), BLUE)
    _text(s, Inches(0.75), Inches(1.42), Inches(5.55), Inches(0.34),
          "NOWA WERSJA APLIKACJI (gotowa paczka ZIP)", size=13, bold=True, color=WHITE, margin=0)
    _text(s, Inches(0.75), Inches(1.94), Inches(5.55), Inches(4.80), [
        [("Nowy 3. tryb: „Skrawek: gabazyna (jak Madar)”", {"bold": True, "color": NAVY, "size": 14})],
        "Te same komórki i te same pociągi 10 Hz przed gabazyną i po niej (model wprost z dg_core — jedna implementacja z artykułem).",
        "Gotowy wybór: Wariant A (−30%/−30%), Wariant B (−71%/0%), tylko fazowe −30% albo własne suwaki bloku fazowego i tonicznego.",
        "Wykresy par komórek na tle danych Madara (mediana + IQR) oraz raster pojedynczej wybranej komórki (kontrola vs gabazyna).",
        [("Nowości w trybie populacji DG:", {"bold": True, "color": NAVY, "size": 13.5})],
        "Suwaki W FS→FS (hamowanie między interneuronami) i W FS→HMC (hamulec pętli mossy cells) + zaktualizowana tabela bilansu hamowania tonicznego vs fazowego.",
        [("Łatwe uruchomienie: ", {"bold": True, "color": GREEN}), ("osobna paczka dg_app_2026-12-20.zip z instrukcją CZYTAJ.txt (1–2 min na 5 powtórzeń).")],
    ], size=12.4, bullets=True, margin=0, space_after=7)

    # Prawa karta: 5-punktowa checklista
    _box(s, Inches(6.83), Inches(1.35), Inches(5.95), Inches(5.55), LIGHT, line=GREEN, line_w=1.4)
    _rect(s, Inches(6.83), Inches(1.35), Inches(5.95), Inches(0.46), GREEN)
    _text(s, Inches(7.03), Inches(1.42), Inches(5.55), Inches(0.34),
          "5 ZASAD RAPORTOWANIA SEPARACJI (z artykułu PLOS CB)", size=13, bold=True, color=WHITE, margin=0)
    rules = [
        ("1. Aktywność dwiema liczbami", "Podawać zarówno odsetek aktywnych komórek, jak i średnią częstotliwość (FR) — to nie są równoważne kontrole."),
        ("2. Powtarzalność R_w obok R_b", "W miarach czasowych zawsze pokazywać R_w (lub R_w − R_b), aby odróżnić prawdziwą separację od szumu."),
        ("3. Jawna zmienna wyrównywana", "Przy porównywaniu manipulacji obwodowych jasno wskazać, czy wyrównywano frakcję aktywnych, czy częstotliwość."),
        ("4. Miara informacyjna obok korelacji", "Dodawać miarę informacyjną (np. Bird i in. 2024) — korelacja i informacja potrafią wskazywać przeciwne kierunki."),
        ("5. Uwaga na nulle i skalę sieci", "Permutacja nie kontroluje atrybucji Shapleya, a mała gęsta sieć (200 GC) ukrywa efekt nierównego hamowania z sieci 2000 GC."),
    ]
    ry = Inches(1.96)
    for r_head, r_body in rules:
        _text(s, Inches(7.03), ry, Inches(5.55), Inches(0.92), [
            [(r_head, {"bold": True, "size": 12.8, "color": NAVY})],
            [(r_body, {"size": 11.7, "color": INK})],
        ], margin=0, space_after=1)
        ry += Inches(0.95)
    _notes(s, "Aplikację można pokazać na żywo na spotkaniu albo wysłać w paczce ZIP — w trybie skrawka zmiana dawki gabazyny korzysta z cache kontroli, więc porównanie Wariantu A i B jest szybkie.")

    # ── SLAJD 10: Pytania do dyskusji i współpraca ────────────────────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Dyskusja i współpraca", "Pytania do zespołu i dalsze kroki przy artykule", 10, TOTAL)

    qs = [
        ("1", "Działanie gabazyny w Państwa stężeniu",
         "Czy przy stężeniu stosowanym w eksperymentach Oli i Kingi gabazyna obniża też prąd toniczny komórek ziarnistych, oraz jaką część fazowych IPSC blokuje?"),
        ("2", "Szczegóły protokołu eksperymentalnego",
         "Jakie dokładnie parametry zostały użyte: liczba powtórzeń (5 vs 10), wartości R_in, stężenie gabazyny, czy te same pociągi 10 Hz co u Madara (2019)?"),
        ("3", "Kotwica dla drogi mossy cells → GC",
         "Czy w literaturze lub danych zespołu jest konkretny pomiar (np. amplituda EPSP lub wpływ na FR GC), na którym można oprzeć siłę połączenia HMC → GC?"),
    ]
    y = Inches(1.42)
    for num, head, body in qs:
        _box(s, Inches(0.55), y, Inches(12.23), Inches(1.22), LIGHT, line=BORDER)
        _box(s, Inches(0.72), y + Inches(0.24), Inches(0.68), Inches(0.68), GREEN, radius=0.18)
        _text(s, Inches(0.72), y + Inches(0.24), Inches(0.68), Inches(0.68),
              num, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margin=0, space_after=0)
        _text(s, Inches(1.60), y + Inches(0.14), Inches(10.95), Inches(0.96), [
            [(head, {"bold": True, "size": 15, "color": NAVY})],
            [(body, {"size": 13.2, "color": INK})],
        ], margin=0, space_after=3)
        y += Inches(1.38)

    _box(s, Inches(0.55), Inches(5.65), Inches(12.23), Inches(1.25), SOFT_BLUE, line=NAVY, line_w=1.3)
    _text(s, Inches(0.78), Inches(5.78), Inches(11.8), Inches(1.00), [
        [("Propozycja współpracy (artykuł do PLOS Computational Biology):", {"bold": True, "color": NAVY, "size": 14.5})],
        [("Porównanie zarejestrowanych przewidywań (Wariant A i B) z nagraniami Oli i Kingi jako prospektywna walidacja modelu w artykule + omówienie wspólnego autorstwa na spotkaniu w styczniu.", {"size": 13, "color": INK})],
    ], margin=0, space_after=4)
    _notes(s, "Na zakończenie: otwarta propozycja rozmowy w styczniu o porównaniu z danymi Oli i Kingi i ewentualnym wspólnym dokończeniu części eksperymentalnej artykułu do PLOS CB.")

    prs.save(str(OUT))
    print(f"Saved: {OUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
