"""
article/build_presentation_promotor.py — krótka prezentacja dla promotora:
status dwóch publikacji (PLOS Computational Biology + ECAI 2027), 16:9.

Uruchomienie:
    python article/build_presentation_promotor.py

Wynik:
    article/prezentacja_promotor_status.pptx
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
OUT = HERE / "prezentacja_promotor_status.pptx"

# Paleta spójna z build_presentation.py i figurami (Okabe-Ito + Navy)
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
          italic=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.04,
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
            f.italic = opt.get("italic", italic)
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
    """Wstawia obraz z zachowaniem proporcji, wycentrowany w prostokącie (x, y, max_w, max_h)."""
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
          kicker.upper(), size=10.5, bold=True, color=ACCENT, margin=0, space_after=0)
    _text(slide, Inches(0.55), Inches(0.48), Inches(12.2), Inches(0.62),
          title, size=24, font=HEAD, bold=True, color=NAVY, margin=0, space_after=0)
    _rect(slide, Inches(0.55), Inches(1.12), Inches(12.23), Inches(0.02), BORDER)
    # stopka
    _text(slide, Inches(0.55), Inches(7.12), Inches(9.0), Inches(0.28),
          "Status publikacji doktorskich · PLOS CB & ECAI 2027 · grudzień 2026",
          size=9.5, color=MUTED, margin=0, space_after=0)
    _text(slide, Inches(11.6), Inches(7.12), Inches(1.18), Inches(0.28),
          f"{slide_num} / {total}", size=9.5, bold=True, color=MUTED,
          align=PP_ALIGN.RIGHT, margin=0, space_after=0)


def _notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def _table(slide, x, y, w, h, headers, rows, col_widths, *, font_size=11.5, highlight_col=None):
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
            if highlight_col is not None and j == highlight_col:
                cell.fill.fore_color.rgb = SOFT_BLUE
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
            r.font.bold = (j == 0 or (highlight_col is not None and j == highlight_col))
            r.font.color.rgb = NAVY if (highlight_col is not None and j == highlight_col) else INK
    return tbl_shape


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]
    TOTAL = 8

    # ── SLAJD 1: Tytułowy ─────────────────────────────────────────────────────
    s = prs.slides.add_slide(blank)
    _bg(s, NAVY)
    _rect(s, Inches(0), Inches(0), Inches(0.28), H, ACCENT)
    _text(s, Inches(0.95), Inches(1.35), Inches(11.2), Inches(0.45),
          "SPOTKANIE Z PROMOTOREM · STATUS BADAŃ I PUBLIKACJI",
          size=13, bold=True, color=ACCENT, margin=0)
    _text(s, Inches(0.95), Inches(1.95), Inches(11.4), Inches(1.85),
          "Dwie publikacje z projektu DG / SNN:\nstan prac, główne wyniki i plan wysyłek",
          size=38, font=HEAD, bold=True, color=WHITE, margin=0, line_spacing=1.12)
    _rect(s, Inches(0.95), Inches(4.05), Inches(3.2), Inches(0.05), ACCENT)

    # Dwa kafelki na slajdzie tytułowym
    _box(s, Inches(0.95), Inches(4.45), Inches(5.4), Inches(1.65), DARK_SLATE, line=BLUE, line_w=1.2)
    _text(s, Inches(1.2), Inches(4.62), Inches(4.9), Inches(1.35), [
        [("1. Artykuł biologiczno-metodologiczny", {"bold": True, "size": 15, "color": WHITE})],
        [("PLOS Computational Biology", {"bold": True, "size": 13, "color": RGBColor(0x7F, 0xC8, 0xF8)})],
        [("Eksperymenty P1–P6 zamknięte · draft skompilowany (18 str.)", {"size": 12.5, "color": RGBColor(0xD8, 0xE2, 0xEE)})],
    ], margin=0, space_after=4)

    _box(s, Inches(6.65), Inches(4.45), Inches(5.4), Inches(1.65), DARK_SLATE, line=ACCENT, line_w=1.2)
    _text(s, Inches(6.9), Inches(4.62), Inches(4.9), Inches(1.35), [
        [("2. Artykuł ML / SNN (uczenie ciągłe)", {"bold": True, "size": 15, "color": WHITE})],
        [("ECAI 2027 (abstrakt 26.04, pełny tekst 30.04)", {"bold": True, "size": 13, "color": RGBColor(0xFF, 0xB0, 0x7C)})],
        [("Nowa oś E6.7 (100 kroków) · eksperymenty zamrożone · 4.5 + 1.6 str.", {"size": 12.5, "color": RGBColor(0xD8, 0xE2, 0xEE)})],
    ], margin=0, space_after=4)

    _text(s, Inches(0.95), Inches(6.65), Inches(11.4), Inches(0.4),
          "Jakub Caputa  ·  20 grudnia 2026  ·  repozytorium snn_separation (commit f1ff735)",
          size=12, color=RGBColor(0xA6, 0xB7, 0xCC), margin=0)
    _notes(s, "Krótki przegląd stanu obu artykułów po grudniowym sprincie: oba mają już zamrożone główne eksperymenty i skompilowane drafty LaTeX.")

    # ── SLAJD 2: Mapa dwóch publikacji i oś doktoratu ─────────────────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Przegląd całości", "Dwie komplementarne publikacje — jedna oś doktoratu", 2, TOTAL)

    # Karta PLOS
    _box(s, Inches(0.55), Inches(1.35), Inches(5.95), Inches(4.35), LIGHT, line=BLUE, line_w=1.5)
    _rect(s, Inches(0.55), Inches(1.35), Inches(5.95), Inches(0.46), BLUE)
    _text(s, Inches(0.75), Inches(1.42), Inches(5.55), Inches(0.36),
          "PUBLIKACJA 1  ·  PLOS Computational Biology (Research Article)",
          size=11.8, bold=True, color=WHITE, margin=0)
    _text(s, Inches(0.75), Inches(1.92), Inches(5.55), Inches(3.65), [
        [("Nowy tytuł: ", {"bold": True, "color": NAVY}),
         ("„What pattern separation scores measure: activity, reliability and uneven inhibition in a spiking model of the dentate gyrus”", {"italic": True})],
        [("Główna teza: ", {"bold": True, "color": NAVY}),
         ("nieustrukturyzowane (losowe) hamowanie fazowe nie poprawia separacji przy wyrównanej aktywności, a w sieci 2000 GC ją pogarsza przez nierówne hamowanie komórek; pozorne zyski pochodzą z ciszy lub szumu.")],
        [("Stan: ", {"bold": True, "color": GREEN}),
         ("P1–P6 zamknięte, draft po przebudowie i kompilacji (18 str.), nowa aplikacja ze skrawkiem gotowa dla prof. Błasiak.")],
        [("Zostało: ", {"bold": True, "color": ACCENT}),
         ("P7 (osobne publiczne repo + BSD-3 + Zenodo DOI), współautorzy/finansowanie, szablon PLOS.")],
    ], size=13.5, margin=0, space_after=8)

    # Karta ECAI
    _box(s, Inches(6.83), Inches(1.35), Inches(5.95), Inches(4.35), LIGHT, line=ACCENT, line_w=1.5)
    _rect(s, Inches(6.83), Inches(1.35), Inches(5.95), Inches(0.46), ACCENT)
    _text(s, Inches(7.03), Inches(1.42), Inches(5.55), Inches(0.36),
          "PUBLIKACJA 2  ·  ECAI 2027 (Main Track, double-blind)",
          size=11.8, bold=True, color=WHITE, margin=0)
    _text(s, Inches(7.03), Inches(1.92), Inches(5.55), Inches(3.65), [
        [("Nowy tytuł: ", {"bold": True, "color": NAVY}),
         ("„Analytic Continual Learning in a Hundred Steps: Hebbian Storage and Accelerated Feedback Inhibition in a Spiking Layer”", {"italic": True})],
        [("Główna teza: ", {"bold": True, "color": NAVY}),
         ("ustrukturyzowane hamowanie hebbowskie + jedna lokalna zmienna bezwładności przyspiesza odtwarzanie z O(κ) do O(√κ) — 100 kroków impulsów stopniowanych daje dokładne rozwiązanie analityczne bez bufora.")],
        [("Stan: ", {"bold": True, "color": GREEN}),
         ("E6.2–E6.9 zamknięte i zamrożone, draft przepisany i skompilowany (~4.5 str. tekstu + 1.6 str. bibliografii wobec limitu 7 + 2 str.).")],
        [("Zostało: ", {"bold": True, "color": ACCENT}),
         ("uwagi promotora, szablon ECAI (po 14.02), anonimowe repozytorium; wysyłka 26/30.04.2027.")],
    ], size=13.5, margin=0, space_after=8)

    # Wspólna klamra na dole
    _box(s, Inches(0.55), Inches(5.90), Inches(12.23), Inches(1.02), SOFT_BLUE, line=NAVY, line_w=1.0)
    _text(s, Inches(0.78), Inches(6.02), Inches(11.8), Inches(0.80), [
        [("Wspólna oś doktoratu: ", {"bold": True, "color": NAVY, "size": 14}),
         ("Praca 1 pokazuje, że sama rzadkość i nieustrukturyzowane hamowanie w modelu DG nie dają prawdziwej separacji. ", {"size": 13.5}),
         ("Praca 2 pokazuje konstruktywną odpowiedź w SNN: ", {"bold": True, "color": ACCENT, "size": 13.5}),
         ("pracę wykonuje ustrukturyzowane, uczone hamowanie zwrotne (dekorelacja), a dynamika drugiego rzędu czyni je szybkim (100 kroków).", {"size": 13.5})],
    ], margin=0, space_after=0)
    _notes(s, "Oba artykuły tworzą logiczny ciąg: negatywny/metodologiczny wynik biologiczny w PLOS CB bezpośrednio motywuje konstruktywne rozwiązanie w SNN dla ECAI 2027.")

    # ── SLAJD 3: Publikacja 1 (PLOS CB) — Wyniki P1–P6 ────────────────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Publikacja 1 · PLOS Computational Biology", "Nowy wynik mechanistyczny (P5/P5b) i domknięcie P1–P6", 3, TOTAL)

    _pic_fit(s, FIG / "fig9-scale.png", Inches(0.50), Inches(1.30), Inches(7.75), Inches(3.85))
    _text(s, Inches(0.55), Inches(5.22), Inches(7.65), Inches(1.70), [
        [("Fig. 9 (nowa): ", {"bold": True, "color": NAVY}),
         ("Przy 200 GC hamowanie fazowe nie zmienia separacji. Przy ", {}),
         ("2000 GC", {"bold": True, "color": ACCENT}),
         (" obniża ją o −0.10 do −0.18 (p < 10⁻⁵). Powód (P5b): rzadkie losowe połączenia (5%) hamują część komórek słabiej niż inne. Wyrównanie hamowania między komórkami (", {}),
         ("niebieska krzywa", {"bold": True, "color": BLUE}),
         (") całkowicie usuwa spadek (H-M1 przeszło).")],
    ], size=13, margin=0)

    # Prawa kolumna: synteza P1-P6
    _box(s, Inches(8.45), Inches(1.30), Inches(4.33), Inches(5.60), LIGHT, line=BORDER)
    _text(s, Inches(8.65), Inches(1.45), Inches(3.95), Inches(0.35),
          "Co domknęły analizy P1–P6:", size=14.5, bold=True, color=NAVY, margin=0)
    _text(s, Inches(8.65), Inches(1.88), Inches(3.95), Inches(4.90), [
        [("P1 (110 GC Madara): ", {"bold": True, "color": NAVY}),
         ("model bez dopasowania odtwarza kolejność protokołów (ρ = 0.79) i znak separacji (9/9), słabiej poziom R_w (3/10).")],
        [("P2 (gabazyna): ", {"bold": True, "color": NAVY}),
         ("7 par nie rozstrzyga między blokiem faz.+ton. (A: −30%/−30%) a silnym fazowym (B: −71%). Oba warianty są w tekście i na Fig. 7c.")],
        [("P3c (skrawek, 2000 GC): ", {"bold": True, "color": NAVY}),
         ("ujemny wpływ hamowania fazowego wraca przy obu wyrównaniach.")],
        [("P4b/P4c (miary Birda 2024): ", {"bold": True, "color": NAVY}),
         ("tasowanie impulsów podnosi R_in−R_b w 30/30, a informacja I spada < 0.2%. Przy 3 Hz potwierdzona „separacja przez szum” (5/5).")],
        [("P6 (LIF): ", {"bold": True, "color": NAVY}),
         ("nulle i separacja przez szum odporne na zamianę Izhikevicha na LIF.")],
    ], size=12.5, bullets=True, margin=0, space_after=7)
    _notes(s, "Największy postęp ostatnich 48h w PLOS CB: P5 i P5b dały mocny, nowy wynik mechanistyczny (uneven inhibition w sieci 2000 GC), który nadaje pracy dużo wyższą wartość naukową.")

    # ── SLAJD 4: Publikacja 1 (PLOS CB) — Gotowość i szanse ───────────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Publikacja 1 · PLOS Computational Biology", "Gotowość manuskryptu, szanse i pozostałe kroki", 4, TOTAL)

    _table(
        s, Inches(0.55), Inches(1.38), Inches(7.75), Inches(3.85),
        ["Element PLOS CB", "Status", "Uwagi"],
        [
            ["Eksperymenty P1–P6 + P8", "GOTOWE", "Wszystkie kryteria i wyniki w S1 Table"],
            ["Tekst + figury 1–9", "GOTOWE", "Skompilowane (18 str.), 5-pkt lista raportowania"],
            ["Rozjazd Abstract/P2 & link ML", "NAPRAWIONE", "Oba warianty A/B spójne; brak odesłania do ECAI"],
            ["Aplikacja (tryb skrawka)", "GOTOWE", "slice_mode.py + dist/dg_app_*.zip dla prof. Błasiak"],
            ["P7 (osobne repo + BSD-3 + DOI)", "DO ZROBIENIA", "Wydzielić czyste repo bez plików ML + Zenodo"],
            ["Szablon PLOS, autorzy, granty", "DO ZROBIENIA", "Po decyzji o współautorstwie i spotkaniu z Błasiak"],
        ],
        [Inches(2.65), Inches(1.55), Inches(3.55)],
        font_size=12,
    )

    # Prawa strona: Ocena szans
    _box(s, Inches(8.55), Inches(1.38), Inches(4.23), Inches(2.55), SOFT_GREEN, line=GREEN, line_w=1.4)
    _text(s, Inches(8.75), Inches(1.52), Inches(3.85), Inches(0.35),
          "Szacowane szanse w PLOS CB", size=14.5, bold=True, color=GREEN, margin=0)
    _text(s, Inches(8.75), Inches(1.92), Inches(3.85), Inches(1.90), [
        [("Po domknięciu P1–P6:  ", {"bold": True}), ("~60–70%", {"bold": True, "size": 19, "color": NAVY})],
        [("Wszystkie główne zarzuty z recenzji wewnętrznej (skala, LIF, miary Birda, 7 komórek) zostały zamknięte; doszedł wynik o nierównym hamowaniu.", {"size": 12})],
        [("Z danymi prof. Błasiak:  ", {"bold": True}), ("~75–85%", {"bold": True, "size": 16, "color": GREEN})],
    ], size=13, margin=0, space_after=6)

    _box(s, Inches(8.55), Inches(4.12), Inches(4.23), Inches(2.75), SOFT_ACC, line=ACCENT, line_w=1.2)
    _text(s, Inches(8.75), Inches(4.24), Inches(3.85), Inches(0.40),
          "Otwarte ograniczenia (uczciwe w tekście)", size=12.5, bold=True, color=ACCENT, margin=0)
    _text(s, Inches(8.75), Inches(4.65), Inches(3.85), Inches(2.15), [
        "Przewidywanie gabazyny policzone dla 200 GC (nie powtarzane dla 2000 GC).",
        "Model GC nie generuje burstów po gabazynie; siła HMC→GC niezakotwiczona w danych.",
        "Artykuł stoi samodzielnie bez danych Oli i Kingi — ale ich dodanie mocno go wzmocni.",
    ], size=12, bullets=True, margin=0, space_after=6)

    # Dolna belka
    _box(s, Inches(0.55), Inches(5.45), Inches(7.75), Inches(1.42), LIGHT, line=BORDER)
    _text(s, Inches(0.75), Inches(5.58), Inches(7.35), Inches(1.20), [
        [("Mail do prof. Anny Błasiak gotowy do wysłania: ", {"bold": True, "color": NAVY})],
        [("Zawiera oba zarejestrowane przewidywania (A i B), nowy wykres Fig. 7c oraz gotową paczkę aplikacji z nowym trybem „Skrawek: gabazyna”, plus prośbę o rozmowę w styczniu.", {"size": 12.5})],
    ], size=13, margin=0, space_after=4)
    _notes(s, "Po zamknięciu P1–P6 praca PLOS CB przeskoczyła z poziomu „major revision blisko odrzucenia” do solidnego, kompletnego manuskryptu badawczego.")

    # ── SLAJD 5: Publikacja 2 (ECAI 2027) — Nowa oś: 100 kroków ───────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Publikacja 2 · ECAI 2027", "Nowa oś artykułu: odtwarzanie analityczne w 100 krokach (E6.7)", 5, TOTAL)

    # Lewa: schemat + twierdzenie
    _pic_fit(s, FIG / "ecai-fig1-circuit.png", Inches(0.55), Inches(1.30), Inches(6.45), Inches(2.35))
    _box(s, Inches(0.55), Inches(3.80), Inches(6.45), Inches(3.08), LIGHT, line=NAVY, line_w=1.2)
    _text(s, Inches(0.75), Inches(3.92), Inches(6.05), Inches(0.40),
          "Dlaczego to zmienia wartość artykułu (odpowiedź na „to tylko RLS”):",
          size=12.2, bold=True, color=NAVY, margin=0)
    _text(s, Inches(0.75), Inches(4.32), Inches(6.05), Inches(2.45), [
        [("Problem wcześniej: ", {"bold": True, "color": ACCENT}),
         ("zwykła dynamika hamowania zbiega jak O(κ) — dla N = 10 000 wymagała ~3000 kroków (wciąż wolno i kosztownie).")],
        [("Rozwiązanie (Theorem 1): ", {"bold": True, "color": NAVY}),
         ("dodanie jednej lokalnej zmiennej na neuron (pamięć własnego stanu z_{k-1}) daje dynamikę drugiego rzędu o tempie O(√κ).")],
        [("Kluczowa własność: ", {"bold": True, "color": GREEN}),
         ("dla A = I + L dolna granica widma μ_min ≥ 1 jest znana z konstrukcji → parametry ω, β wynikają z jednego skalara μ; ograniczenie jest osiągane.")],
        [("Impulsy stopniowane (~7 bitów): ", {"bold": True, "color": NAVY}),
         ("100 kroków daje wynik w granicach ≤ 0.001 od zamkniętej regresji grzbietowej (zamiast 3000 kroków dla impulsów ±1).")],
    ], size=12.2, bullets=True, margin=0, space_after=5)

    # Prawa: figura przyspieszenia
    _pic_fit(s, FIG / "ecai-fig2-acceleration.png", Inches(7.20), Inches(1.26), Inches(5.55), Inches(5.12))
    _text(s, Inches(7.25), Inches(6.42), Inches(5.45), Inches(0.62),
          "Fig. 2: przyspieszone impulsy stopniowane (czerwone) dorównują gradientom sprzężonym (szare) w 100 krokach — bez globalnych iloczynów skalarnych.",
          size=10.5, italic=True, color=MUTED, margin=0, space_after=0)
    _notes(s, "Przebudowa artykułu ECAI wokół Theorem 1 i E6.7 rozwiązała główny problem z wcześniejszej recenzji („RLS z historią, wolne odtwarzanie w 3000 krokach”).")

    # ── SLAJD 6: Publikacja 2 (ECAI 2027) — Wyniki E6.7h, E6.8, ograniczenia ──
    s = prs.slides.add_slide(blank)
    _header(s, "Publikacja 2 · ECAI 2027", "Wyniki na 5 zbiorach (E6.7h / E6.8) oraz uczciwe granice metody", 6, TOTAL)

    _text(s, Inches(0.55), Inches(1.28), Inches(7.85), Inches(0.32),
          "Dokładność końcowa (N = 10 000, 1 przejście, bez bufora, 5 ziaren):",
          size=13, bold=True, color=NAVY, margin=0)

    _table(
        s, Inches(0.55), Inches(1.65), Inches(7.85), Inches(3.25),
        ["Zbiór (cechy)", "Dokładne", "100 kroków\n(impulsy)", "Najlepsza\nlokalna (12)", "Przewaga"],
        [
            ["CIFAR-100 (ResNet-18)", "0.704", "0.704", "0.590", "+0.114"],
            ["CIFAR-100 (ViT IN-21k)", "0.900", "0.900", "0.871", "+0.029"],
            ["CUB-200 (ViT IN-21k)", "0.885", "0.885", "0.865", "+0.020"],
            ["ImageNet-R (ViT IN-21k)", "0.693", "0.693", "0.634", "+0.057"],
            ["SHD (zdarzeniowe audio)", "0.841", "0.842", "0.629", "+0.209"],
        ],
        [Inches(2.55), Inches(1.25), Inches(1.45), Inches(1.45), Inches(1.15)],
        font_size=12, highlight_col=2,
    )

    _box(s, Inches(0.55), Inches(5.12), Inches(7.85), Inches(1.78), SOFT_GREEN, line=GREEN, line_w=1.2)
    _text(s, Inches(0.75), Inches(5.24), Inches(7.45), Inches(1.55), [
        [("Bilans techniczny ECAI (eksperymenty ZAMROŻONE 20.12):", {"bold": True, "color": GREEN, "size": 13.5})],
        [("Objętość: ", {"bold": True}), ("~4.5 str. tekstu + ~1.6 str. bibliografii (limit ECAI: 7 + 2 str. → ~2 str. bezpiecznego zapasu)."), ],
        [("Szanse: ", {"bold": True}), ("moja ocena, bez twardych danych: wyższe niż przed przebudową (100 zamiast 3000 kroków, dowód ograniczenia). Główne ryzyko: recenzent uzna metodę za znany RLS. TMLR jako plan B.")],
    ], size=12.5, margin=0, space_after=5)

    # Prawa kolumna: uczciwe ograniczenia i wycofane tropy
    _box(s, Inches(8.62), Inches(1.30), Inches(4.16), Inches(5.60), LIGHT, line=BORDER)
    _text(s, Inches(8.82), Inches(1.45), Inches(3.78), Inches(0.35),
          "Uczciwe granice (w tekście):", size=14, bold=True, color=NAVY, margin=0)
    _text(s, Inches(8.82), Inches(1.88), Inches(3.78), Inches(4.90), [
        [("Koszt operacji: ", {"bold": True, "color": ACCENT}),
         ("zysk to latencja (100 kroków), nie liczba FLOP-ów — wprost w abstrakcie i Limitations.")],
        [("Nie „w pełni lokalne”: ", {"bold": True, "color": NAVY}),
         ("ω i β zależą od jednego globalnego skalara μ (z iteracji potęgowej).")],
        [("Szum wag (E6.9): ", {"bold": True, "color": NAVY}),
         ("100 kroków bezpieczne przy szumie 2%; przy 5% strata do 0.13, przy 10% załamanie na 4 z 5 zbiorów (H-N1 nie przeszło; Limitations, Dodatek F).")],
        [("Literatura sprawdzona: ", {"bold": True, "color": NAVY}),
         ("dynamikę 2. rzędu w hamowaniu opisali Aitchison & Lengyel (2016) — nasze to zastosowanie w CL, ograniczenie ze znanym μ_min i impulsy stopniowane.")],
        [("Świadomie wycofane: ", {"bold": True, "color": MUTED}),
         ("homeostatyczne λ (E6.1), „odporność 8-bitowa jako zaleta impulsów” (E6.2b/E6.3).")],
    ], size=12, bullets=True, margin=0, space_after=6)
    _notes(s, "Zestawienie E6.7h i E6.8 pokazuje przewagę na wszystkich 5 benchmarkach (od +2 do +21 pp nad najlepszą z 12 metod lokalnych), przy zachowaniu pełnej uczciwości wobec ograniczeń.")

    # ── SLAJD 7: Harmonogram i bezpieczeństwo double-blind ────────────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Plan realizacji", "Harmonogram styczeń–maj 2027 i bezpieczeństwo double-blind", 7, TOTAL)

    _table(
        s, Inches(0.55), Inches(1.34), Inches(12.23), Inches(3.48),
        ["Okres", "ECAI 2027 (twardy deadline)", "PLOS Computational Biology (rolling)"],
        [
            ["Koniec grudnia 2026", "Eksperymenty zamrożone po E6.9; tekst gotowy do czytania", "Lektura draftu + wysłanie maila i aplikacji do prof. Błasiak"],
            ["Styczeń 2027", "Uwagi promotora; decyzja o ew. 1 tabeli z Dodatku A (wolnych stron nie zapychamy)", "Spotkanie z prof. Błasiak; P7: osobne czyste repo, licencja BSD-3, skrypty figur"],
            ["Luty – Marzec 2027", "Przeniesienie na szablon ECAI (system od 14.02); anonimowe repo + materiały dodatkowe", "Szablon PLOS, Zenodo DOI, współautorzy i finansowanie; ew. wpięcie danych gabazyny"],
            ["Kwiecień 2027", "ABSTRAKT: 26.04.2027 · PEŁNY ARTYKUŁ: 30.04.2027 (23:59 AoE)", "Ostatnie poprawki (bez kolizji z finałem ECAI)"],
            ["Maj – Lipiec 2027", "Decyzja ECAI: 16.07.2027 (Ateny, 2–7.10.2027)", "Wysyłka PLOS CB (marzec–maj, gdy gotowi współautorzy)"],
        ],
        [Inches(2.35), Inches(5.05), Inches(4.83)],
        font_size=11.5,
    )

    # Alert double-blind
    _box(s, Inches(0.55), Inches(5.00), Inches(12.23), Inches(1.94), SOFT_ACC, line=ACCENT, line_w=1.8)
    _text(s, Inches(0.78), Inches(5.10), Inches(11.8), Inches(1.78), [
        [("KRYTYCZNA ZASADA REPOZYTORIÓW (ochrona double-blind ECAI):", {"bold": True, "color": ACCENT, "size": 12.8})],
        [("1. ", {"bold": True}), ("snn_separation zostaje PRYWATNE do decyzji ECAI (16.07.2027) — sprawdzić status na GitHubie.", {"size": 11.4})],
        [("2. ", {"bold": True}), ("PLOS CB (P7): osobne publiczne repo (dg_core, interactive_dg, slice_mode, eksperymenty DG — zero plików ML).", {"size": 11.4})],
        [("3. ", {"bold": True}), ("ECAI 2027: osobne zanonimizowane repo (bez nazwisk, ścieżek /net/tscratch/people/... i nazw grantów).", {"size": 11.4})],
    ], margin=0, space_after=3)
    _notes(s, "Najważniejsza rzecz operacyjna: oba artykuły mają zamrożone eksperymenty, więc w Q1 2027 nie ma wyścigu obliczeniowego — głównym zadaniem jest czysta redakcja, szablon ECAI i rozdzielenie repozytoriów.")

    # ── SLAJD 8: Decyzje do ustalenia z promotorem ────────────────────────────
    s = prs.slides.add_slide(blank)
    _header(s, "Agendy i decyzje", "Pięć decyzji do potwierdzenia na dzisiejszym spotkaniu", 8, TOTAL)

    decisions = [
        ("1", "Nowa oś i tytuł ECAI + zamrożenie eksperymentów",
         "Czy zatwierdzamy tytuł „Analytic Continual Learning in a Hundred Steps…” i twardą zasadę: zero nowych eksperymentów po E6.9 (tylko redakcja)?"),
        ("2", "Zapas ~2 stron w ECAI (4.5 z 7 stron)",
         "Nie dopisywać na siłę — czy mimo to przenieść z Dodatku A zwięzłą tabelę „rzadkość a dekorelacja”, by wzmocnić kontrast główny?"),
        ("3", "Współautorzy, afiliacje i finansowanie obu prac",
         "Skład autorski dla ECAI (obowiązkowy już przy abstrakcie 26.04) oraz PLOS CB (w tym ewentualny udział zespołu prof. Błasiak)."),
        ("4", "Upublicznienie czystego repo PLOS CB (licencja BSD-3 + Zenodo)",
         "Zgoda na wydzielenie i upublicznienie kodu modelu biologicznego i aplikacji przed wysyłką do PLOS CB."),
        ("5", "Mail do prof. Błasiak + strategia ICML / TMLR",
         "Czy zostawić w mailu opcjonalny akapit o uczącym się hamowaniu (wątek ML)? Potwierdzenie: rezygnujemy z ICML (styczeń), TMLR jako plan B po ECAI."),
    ]

    y = Inches(1.38)
    for num, head, desc in decisions:
        _box(s, Inches(0.55), y, Inches(12.23), Inches(1.00), LIGHT, line=BORDER)
        _box(s, Inches(0.70), y + Inches(0.18), Inches(0.62), Inches(0.62), NAVY, radius=0.18)
        _text(s, Inches(0.70), y + Inches(0.18), Inches(0.62), Inches(0.62),
              num, size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margin=0, space_after=0)
        _text(s, Inches(1.50), y + Inches(0.10), Inches(11.1), Inches(0.82), [
            [(head, {"bold": True, "size": 14.5, "color": NAVY})],
            [(desc, {"size": 12.8, "color": INK})],
        ], margin=0, space_after=2)
        y += Inches(1.12)

    _notes(s, "Krótka checklista 5 konkretnych decyzji do zamknięcia na spotkaniu, żeby od stycznia płynnie wejść w fazę redakcji i przygotowania repozytoriów.")

    prs.save(str(OUT))
    print(f"Saved: {OUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
