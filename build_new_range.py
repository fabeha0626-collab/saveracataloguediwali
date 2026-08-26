# -*- coding: utf-8 -*-
"""
Savera Handicrafts — New Gifting Range Catalogue
Data-driven build from the 8 recorded batches (votives, silverware, urlis,
gifting sets). Follows the approved brand system:
  - Landscape 1440x810pt, black cover / charcoal interior
  - Off-white text, Poppins fonts, logo locked to native aspect ratio
  - One product per page, full-grid tables stretching margin-to-margin
"""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image as PILImage
import os

FONT_DIR = "/home/claude/fonts"
IMG_DIR = "/home/claude/extracted"
UP = "/mnt/user-data/uploads"
OUT = "/mnt/user-data/outputs/Savera_Handicrafts_New_Range_Catalogue.pdf"

pdfmetrics.registerFont(TTFont("Poppins", f"{FONT_DIR}/Poppins-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Poppins-Bold", f"{FONT_DIR}/Poppins-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Poppins-SemiBold", f"{FONT_DIR}/Poppins-SemiBold.ttf"))
pdfmetrics.registerFont(TTFont("Poppins-Italic", f"{FONT_DIR}/Poppins-Italic.ttf"))

PAGE_W, PAGE_H = 1440, 810
CONTENT_MARGIN = 38
TABLE_WIDTH = PAGE_W - 2 * CONTENT_MARGIN

BLACK = HexColor("#000000")
CHARCOAL = HexColor("#171717")
OFFWHITE = HexColor("#DBDBDB")
WHITE = HexColor("#F5F5F5")
LINE_GREY = HexColor("#4A4A4A")
WARN = HexColor("#E0A339")

c = canvas.Canvas(OUT, pagesize=(PAGE_W, PAGE_H))

def fy_top(y_top, h):
    return PAGE_H - y_top - h

def bg(color):
    c.setFillColor(color)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

_native_cache = {}
def native_size(path):
    if path not in _native_cache:
        with PILImage.open(path) as im:
            _native_cache[path] = (im.width, im.height)
    return _native_cache[path]

def draw_asset(path, x, y_top, w=None, h=None):
    nw, nh = native_size(path)
    ratio = nw / nh
    if w and h:
        if w / h > ratio:
            w = h * ratio
        else:
            h = w / ratio
    elif w and not h:
        h = w / ratio
    elif h and not w:
        w = h * ratio
    img = ImageReader(path)
    c.drawImage(img, x, fy_top(y_top, h), width=w, height=h,
                preserveAspectRatio=True, mask='auto')
    return w, h

def header_logo():
    draw_asset(f"{IMG_DIR}/img_213.png", 27, 23, w=211.5, h=96.75)

def sku_code(text, y_top=145, size=28, color=WHITE):
    c.setFillColor(color)
    c.setFont("Poppins-Bold", size)
    c.drawString(27, fy_top(y_top, size), text)

def wrap_text(text, font, size, max_width):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(trial, font, size) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def centered_paragraph(lines, top_y, size=14.5, leading=24, font="Poppins",
                        color=OFFWHITE):
    c.setFont(font, size)
    c.setFillColor(color)
    y_top = top_y
    for ln in lines:
        c.drawCentredString(PAGE_W / 2, fy_top(y_top, size), ln)
        y_top += leading

def footnote(text, y_top, size=12.5, color=WHITE, font="Poppins-SemiBold",
             max_width=1300):
    lines = wrap_text(text, font, size, max_width)
    centered_paragraph(lines, y_top, size=size, leading=size + 6, font=font,
                        color=color)

def draw_table(x, y_top, col_widths, header, rows, row_h=40, header_h=32,
               font_size=11, stretch_to=None):
    if stretch_to:
        factor = stretch_to / sum(col_widths)
        col_widths = [w * factor for w in col_widths]
    total_w = sum(col_widths)
    n_rows = len(rows)
    table_h = header_h + row_h * n_rows
    c.setStrokeColor(LINE_GREY)
    c.setLineWidth(0.75)
    y_cursor_top = y_top
    hy = fy_top(y_cursor_top, header_h)
    c.setFillColor(WHITE)
    c.setFont("Poppins-SemiBold", font_size)
    cx = x
    for col_text, cw in zip(header, col_widths):
        c.drawString(cx + 10, hy + header_h / 2 - font_size / 2 + 2, col_text)
        cx += cw
    c.line(x, hy, x + total_w, hy)
    c.setFont("Poppins", font_size)
    y_cursor_top += header_h
    for row in rows:
        ry = fy_top(y_cursor_top, row_h)
        cx = x
        c.setFillColor(OFFWHITE)
        for val, cw in zip(row, col_widths):
            c.drawString(cx + 10, ry + row_h / 2 - font_size / 2 + 2, str(val))
            cx += cw
        c.line(x, ry, x + total_w, ry)
        y_cursor_top += row_h
    top_rule_y = fy_top(y_top, 0)
    bottom_rule_y = top_rule_y - table_h
    c.line(x, top_rule_y, x + total_w, top_rule_y)
    cx = x
    c.line(cx, top_rule_y, cx, bottom_rule_y)
    for cw in col_widths:
        cx += cw
        c.line(cx, top_rule_y, cx, bottom_rule_y)
    return table_h

SINGLE_IMG_BOX = (470, 20, 750, 540)

def product_page(sku, image_path, title, size, material, price_label,
                  price_value, moq="50-100 pcs", note=None, warn=None,
                  extra_note=None):
    bg(CHARCOAL)
    header_logo()
    sku_code(sku)

    if image_path:
        draw_asset(image_path, *SINGLE_IMG_BOX)
    else:
        c.setStrokeColor(LINE_GREY)
        c.setLineWidth(1)
        x, y_top, w, h = SINGLE_IMG_BOX
        c.rect(x, fy_top(y_top, h), w, h, fill=0, stroke=1)
        c.setFillColor(OFFWHITE)
        c.setFont("Poppins-Italic", 14)
        c.drawCentredString(x + w / 2, fy_top(y_top + h / 2, 14),
                             "Reference photo not on file")

    c.setFillColor(WHITE)
    c.setFont("Poppins-Bold", 20)
    title_lines = wrap_text(title, "Poppins-Bold", 20, 1000)
    ty = 560
    for ln in title_lines:
        c.drawString(38, fy_top(ty, 20), ln)
        ty += 26

    tx = CONTENT_MARGIN
    table_y_top = ty + 14
    header = ["Size", "Material", "MOQ", price_label]
    row = [size or "\u2014", material or "\u2014", moq, price_value]
    header_h, row_h = 34, 40
    draw_table(tx, table_y_top, [260, 260, 260, 364], header, [row],
               row_h=row_h, header_h=header_h, font_size=12.5,
               stretch_to=TABLE_WIDTH)

    y_after = table_y_top + header_h + row_h + 20
    if warn:
        c.setFillColor(WARN)
        c.setFont("Poppins-Bold", 12.5)
        wlines = wrap_text(warn, "Poppins-Bold", 12.5, TABLE_WIDTH - 20)
        for ln in wlines:
            c.drawCentredString(PAGE_W / 2, fy_top(y_after, 12.5), ln)
            y_after += 17
        y_after += 6
    if note:
        footnote(note, y_after, size=11, font="Poppins-Italic", color=OFFWHITE)
        y_after += 20
    if extra_note:
        footnote(extra_note, y_after, size=10.5, font="Poppins-Italic",
                 color=LINE_GREY)

# ==================================================================
# MASTER PRODUCT LIST
# ==================================================================
PRODUCTS = [
    # --- Batch 1: manufacturing cost only, NOT final sale price ---
    dict(sku="NR-001", title="Sunflower Brass Votive", size="3\"",
         material="Brass", price_value="\u20b9100 (mfg. cost)",
         img=f"/home/claude/compressed/8bb95021-7c8f-406e-9ecc-0a21161e1509.jpg",
         warn="MANUFACTURING COST ONLY \u2014 margin/packaging/GST not yet applied. Do not quote to customers.",
         note="4\" black box available, +\u20b930."),
    dict(sku="NR-002", title="Beautiful Brass Votive", size="3\"",
         material="Brass", price_value="\u20b9105 (mfg. cost)",
         img=None,
         warn="MANUFACTURING COST ONLY \u2014 margin/packaging/GST not yet applied. Do not quote to customers.",
         note="Reference photo not on file for this item. Box +\u20b930."),
    dict(sku="NR-003", title="Brass Leaf Votive \u2014 3\"", size="3\"",
         material="Brass", price_value="\u20b9105 (mfg. cost)",
         img=f"/home/claude/compressed/90afd723-2697-4874-906a-b8d38c3d356e.jpg",
         warn="MANUFACTURING COST ONLY \u2014 margin/packaging/GST not yet applied. Do not quote to customers.",
         note="Also available in 4\" at \u20b9115 mfg. cost. Box +\u20b930."),
    dict(sku="NR-004", title="Brass Plate (for murti or décor)", size="4\" (78g)",
         material="Brass", price_value="\u20b9200 (mfg. cost)",
         img=f"/home/claude/compressed/IMG_2669.jpg",
         warn="MANUFACTURING COST ONLY \u2014 margin/packaging/GST not yet applied. Do not quote to customers.",
         note="5\" laser-engraved version (120g) at \u20b9300 mfg. cost."),
    dict(sku="NR-005", title="Brass + Iron Votive", size="4\"",
         material="Brass + Iron", price_value="\u20b990/pc (mfg. cost)",
         img=f"/home/claude/compressed/bd8652d8-65b8-46a3-8be0-9bcdb61c9b46.jpg",
         warn="MANUFACTURING COST ONLY \u2014 margin/packaging/GST not yet applied. Do not quote to customers.",
         note="Set of 6 at \u20b9540 mfg. cost. Box +\u20b940."),
    dict(sku="NR-006", title="Brass Unique Votive", size="3x5",
         material="Brass", price_value="\u20b9140 (mfg. cost)",
         img=f"/home/claude/compressed/c2823eb5-9e1a-41b0-a10e-ffbbc95822f3.jpg",
         warn="MANUFACTURING COST ONLY \u2014 margin/packaging/GST not yet applied. Do not quote to customers.",
         note="Box +\u20b935."),

    # --- Batch 2 ---
    dict(sku="NR-007", title="3-Tier Brass Flower Stand", size="4\"-5\"",
         material="Brass", price_value="\u20b9195",
         img=f"/home/claude/compressed/5cd9aeab-7109-40ac-af96-8356506adee4.jpg",
         note="Black box extra, +\u20b935."),
    dict(sku="NR-008", title="German Silver Kalash", size="4.5\"-5\"",
         material="German Silver", price_value="\u20b9185",
         img=f"/home/claude/compressed/7e8da250-5c30-418b-9fbb-62be819d30d6.jpg",
         note="Includes velvet box."),
    dict(sku="NR-009", title="Shri Krishna Bansuri Art", size="3\"-5\"",
         material="German Silver", price_value="\u20b9250",
         img=f"/home/claude/compressed/81e976d7-ecb0-4b57-8ab7-bba4e4c7e7ed.jpg",
         note="Includes velvet box."),
    dict(sku="NR-010", title="German Silver Votive", size="3\"-4\"",
         material="German Silver", price_value="\u20b9170",
         img=f"/home/claude/compressed/IMG_2682.jpg",
         note="Includes velvet box."),
    dict(sku="NR-011", title="Turtle with Plate", size="3\" turtle + 6\" plate",
         material="German Silver", price_value="\u20b9250",
         img=f"/home/claude/compressed/795cfce4-d5a5-443c-af17-5e990b00cba3.jpg",
         note="Includes box (teal)."),
    dict(sku="NR-012", title="Turtle with Plate", size="3\" turtle + 6\" plate",
         material="German Silver", price_value="\u20b9250",
         img=f"/home/claude/compressed/439263b5-84c8-4c4b-9bfc-70d430b8b9f9.jpg",
         note="Includes box (red). Same item as NR-011 with a different box colour option."),
    dict(sku="NR-013", title="Glass Bottle + 2 Glasses Set", size=None,
         material="Glass + German Silver mesh sleeve", price_value="\u20b9470/set",
         img=f"/home/claude/compressed/ca9aa97f-b121-4d78-a4fc-7b1924841827.jpg",
         note="Includes velvet box."),

    # --- Batch 3 (image order matched positionally to Zen's product list order) ---
    dict(sku="NR-014", title="German Silver Cow", size="4\"",
         material="German Silver", price_value="\u20b9240",
         img=f"/home/claude/compressed/46392931-f585-4f96-adb5-10fe98be66a2.jpg",
         note="Includes velvet box."),
    dict(sku="NR-015", title="German Silver Décor Piece", size="6\"",
         material="German Silver", price_value="\u20b9300",
         img=f"/home/claude/compressed/c27bf29d-4f3b-45bd-99f9-7354f274fcf2.jpg",
         note="Includes velvet box.",
         extra_note="Image matched by position in Zen's list \u2014 please confirm this is the correct photo."),
    dict(sku="NR-016", title="German Silver Décor Piece", size="3\"",
         material="German Silver", price_value="\u20b9235",
         img=f"/home/claude/compressed/f3ce9782-f144-46aa-bfdf-5914aa10f925.jpg",
         note="Includes velvet box.",
         extra_note="Image matched by position in Zen's list \u2014 please confirm this is the correct photo."),
    dict(sku="NR-017", title="Gold Tone Sindoor Pot", size=None,
         material="Gold Tone", price_value="\u20b9240",
         img=f"/home/claude/compressed/1820dba7-d3b5-4426-8c51-a79fc90ab07f.jpg",
         note="Includes velvet box.",
         extra_note="Image matched by position in Zen's list \u2014 please confirm this is the correct photo."),
    dict(sku="NR-018", title="Table Top, German Silver", size="4\"-5\"",
         material="German Silver", price_value="\u20b9245",
         img=f"/home/claude/compressed/94b32598-6d64-4d27-b764-e88b489eff52.jpg",
         note="Includes velvet box.",
         extra_note="Image matched by position in Zen's list \u2014 please confirm this is the correct photo."),
    dict(sku="NR-019", title="Bell Puja Combo", size="7\"-8\"",
         material="German Silver", price_value="\u20b9350",
         img=f"/home/claude/compressed/a4482377-7c67-4b44-b013-6312de452cd9.jpg",
         note="Includes velvet box."),
    dict(sku="NR-020", title="Brass Colourful Votive Hamper of 6", size="4\"",
         material="Brass", price_value="\u20b9390",
         img=f"/home/claude/compressed/314260f6-a32d-49cc-a732-e26919be1b9a.jpg",
         note="Includes box."),

    # --- Batch 4 ---
    dict(sku="NR-021", title="German Silver Basket with White Iron Jar",
         size="6\" basket, 4\" jar", material="German Silver + Iron",
         price_value="\u20b9400",
         img=f"/home/claude/compressed/cbbed609-ecf7-4f5e-8005-7babc7a9bb70.jpg"),
    dict(sku="NR-022", title="German Silver Bowl Set",
         size="2 bowls (3.5\") + 2 spoons + 7\" tray", material="German Silver",
         price_value="\u20b9249",
         img=f"/home/claude/compressed/c15652e4-4752-432c-8cee-a87e8e081c3b.jpg",
         note="Includes velvet box."),
    dict(sku="NR-023", title="Golden Silver Bowl Set",
         size="3 bowls (3.5\") + 3 spoons + tray", material="Golden Silver",
         price_value="\u20b9299",
         img=f"/home/claude/compressed/5327be12-3433-4c93-a818-50dccd2e1060.jpg",
         note="Includes red velvet box."),
    dict(sku="NR-024", title="Metal Bowl Set",
         size="6 bowls (3\") + 6 spoons + tray", material="Metal",
         price_value="\u20b9799",
         img=f"/home/claude/compressed/31b92f2d-bb85-4138-972c-68035a0d4e54.jpg",
         note="Includes red velvet box."),
    dict(sku="NR-025", title="Wooden Tray + 3 Metal Jars + 1 Elephant",
         size=None, material="Wood + Brass", price_value="\u20b91750",
         img=f"/home/claude/compressed/a763043b-1da2-47f0-86fa-229d2f7b1975.jpg",
         note="Premium gifting section. Includes red velvet box."),
    dict(sku="NR-026", title="Mini Urli", size="9.5\"", material="Metal",
         price_value="\u20b9260",
         img=f"/home/claude/compressed/c7b2e836-3d2a-4275-b0ac-95fe236d1868.jpg"),
    dict(sku="NR-027", title="Unique Concept Jar + Basket",
         size="5\" jar + 6\" basket", material="German Silver",
         price_value="\u20b9450",
         img=f"/home/claude/compressed/393416c3-ced6-43ba-9e16-eaff95a689a4.jpg"),
    dict(sku="NR-028", title="Star Votive", size="6\"-7\"", material="Metal",
         price_value="\u20b9150",
         img=f"/home/claude/compressed/63ffe53a-ed5d-4ef4-befa-d1a05878de52.jpg"),
    dict(sku="NR-029", title="Metal Votive", size="6\"-7\"", material="Metal",
         price_value="\u20b9145",
         img=f"/home/claude/compressed/bd6525d3-0dd4-4164-9355-7f8e72e95075.jpg"),
    dict(sku="NR-030", title="Unique Concept Urli with Elephant Legs",
         size="8\" urli, 1.5\" elephant leg", material="Metal",
         price_value="\u20b9350", img=None),
    dict(sku="NR-031", title="Taj Urli", size="8\"", material="Metal",
         price_value="\u20b9210", img=None),

    # --- Batch 5 ---
    dict(sku="NR-032", title="Brass Premium Sprinkler Set of 3 (Meenakari work)",
         size="3\"-3.5\"", material="Brass", price_value="\u20b9150/pc (\u20b9450/set of 3)",
         img=f"/home/claude/compressed/22033c1b-ffa1-4b79-bdea-7a82bdb06cad.jpg",
         note="Combo of 3, white gift box, box charges +\u20b935."),
    dict(sku="NR-033", title="Premium Urli Set of 3 Combo (handwork)",
         size="12\", 14\", 16\"", material="Metal", price_value="\u20b92500",
         img=f"/home/claude/compressed/3779156c-7e2f-4ba1-ab27-7a3f94b854b3.jpg"),
    dict(sku="NR-034", title="Coffee Dabara Set", size="4\" glass, 5\" bowl",
         material="Pure Brass, 80-100g", price_value="\u20b9300/set",
         img=f"/home/claude/compressed/db33ffa4-fbd9-4bfa-92f5-8648910fc678.jpg",
         note="Premium black box, +\u20b9100. Health benefits, South Indian favourite."),
    dict(sku="NR-035", title="8\" Basket with 3 Elephant Legs",
         size="8\"", material="German Silver", price_value="\u20b9365",
         img=f"/home/claude/compressed/e23642c8-6beb-4822-aa65-f5f6310d6f78.jpg",
         note="Customisable printing available. White box."),

    # --- Batch 6 ---
    dict(sku="NR-036", title="Brass & Glass Lantern Candle Holder",
         size="6\" / 7\" / 8\" / 9\" / 12\" / 14\"", material="Brass + Glass",
         price_value="\u20b9285 / \u20b9335 / \u20b9440 / \u20b9520 / \u20b9730 / \u20b9940",
         img=f"/home/claude/compressed/40624b59-086f-4967-9dc8-44eebf5ca630.jpg",
         note="Weights: 80g / 110g / 160g / 210g / 325g / 430g respectively."),
    dict(sku="NR-037", title="German Silver 2 Jars + 1 Basket Set",
         size="4.5\"-5\" jars, 8\" basket", material="German Silver",
         price_value="\u20b9450/set",
         img=f"/home/claude/compressed/56a00de3-41eb-4f9d-9009-176e6de64945.jpg"),
    dict(sku="NR-038", title="Sindoor Pot with Velvet Box", size="4\"",
         material="Metal", price_value="\u20b9189", img=None,
         note="Premium gifting. Includes velvet box."),
    dict(sku="NR-039", title="Metal 3 Jars in 1 Basket Set",
         size="4\" jars, Tray 12x5x2\"", material="Metal, Golden & White",
         price_value="\u20b9600/set",
         img=f"/home/claude/compressed/2907e02dcc1cc92bf2e1fc0f372224491526b856.jpg",
         note="Very premium finish."),

    # --- Batch 7 ---
    dict(sku="NR-040", title="2 Printed Jars + 1 Printed Tray",
         size="jars 4\", tray 8\"", material="Metal", price_value="\u20b9295",
         img=f"/home/claude/compressed/IMG_2720.jpg"),
    dict(sku="NR-041", title="Meena Jar Printed (Dry Fruit Jar)",
         size="4\"-4.5\"", material="Metal", price_value="\u20b9120",
         img=f"/home/claude/compressed/IMG_2718.jpg",
         note="Customisable printing available."),
    dict(sku="NR-042", title="2 Jar + 1 Basket, Copper Colour",
         size="4\" jar, 8\" basket", material="Metal, copper-tone",
         price_value="\u20b9305",
         img=f"/home/claude/compressed/IMG_2717.jpg"),
    dict(sku="NR-043", title="Set of 3 Urli", size="8\", 10\", 12\"",
         material="Metal", price_value="\u20b9550",
         img=f"/home/claude/compressed/IMG_2715.jpg"),
    dict(sku="NR-044", title="3 Tea Light Stands", size="8\", 10\", 12\"",
         material="Metal", price_value="\u20b9400",
         img=f"/home/claude/compressed/IMG_2716.jpg"),

    # --- Batch 8 ---
    dict(sku="NR-045", title="Salt and Spices Sprinkler (Silver Plated)",
         size="2.5\"", material="Brass with Silver Plating",
         price_value="\u20b9200/pc",
         img=f"/home/claude/compressed/22033c1b-ffa1-4b79-bdea-7a82bdb06cad.jpg",
         note="Very unique and heritage product.",
         extra_note="Same reference photo as NR-032 (egg-shaped sprinklers) \u2014 confirm if same product line."),
]

# ============================================================ COVER =======
bg(BLACK)
c.setFillColor(WHITE)
c.setFont("Poppins-SemiBold", 15.5)
c.drawString(38, fy_top(46, 15.5), "New Gifting Range \u2014 Reference Catalogue")
c.setFont("Poppins", 13)
bullets = ["Packaging & GST as applicable", "Logistics calculated on dispatch",
           "Pricing in INR \u20b9"]
by = 76
for b in bullets:
    c.drawString(56, fy_top(by, 13), "\u2022 " + b)
    by += 22

draw_asset(f"{IMG_DIR}/img_29.png", 1296.3, 42.0, w=105.75, h=72.0)
draw_asset(f"{IMG_DIR}/img_35.png", 1300.7, 126.0, w=96.75, h=119.25)

lw, lh = 678, 309.75
lx = (PAGE_W - lw) / 2
draw_asset(f"{IMG_DIR}/img_23.png", lx, 186, w=lw, h=lh)

c.setFillColor(OFFWHITE)
c.setFont("Poppins-SemiBold", 15)
c.drawCentredString(PAGE_W / 2, fy_top(524, 15), "A UNIT OF COCO ENTERPRISES")
c.setFont("Poppins-SemiBold", 14)
c.drawCentredString(PAGE_W / 2, fy_top(546, 14),
                     "Handcrafted Metal D\u00e9cor & Gifting Since 1992")

c.setFillColor(WHITE)
c.setFont("Poppins-Bold", 40)
c.drawCentredString(PAGE_W / 2, fy_top(615, 40), "New Gifting Range Catalogue")
c.showPage()

# ==================================================================
# PRODUCT PAGES (1 per SKU)
# ==================================================================
for p in PRODUCTS:
    product_page(
        sku=p["sku"],
        image_path=p.get("img"),
        title=p["title"],
        size=p.get("size"),
        material=p.get("material"),
        price_label="Price",
        price_value=p["price_value"],
        moq="50-100 pcs",
        note=p.get("note"),
        warn=p.get("warn"),
        extra_note=p.get("extra_note"),
    )
    c.showPage()

# ==================================================================
# POLICY PAGE
# ==================================================================
bg(CHARCOAL)
header_logo()
c.setFillColor(WHITE)
c.setFont("Poppins-Bold", 26)
c.drawCentredString(PAGE_W / 2, fy_top(60, 26), "OUR POLICY")

policy_lines = [
    ("Payment Terms", [
        "70% advance taken on order confirmation.",
        "We are the manufacturer \u2014 your order will take 7\u201310 days to be ready, depending on quantity.",
        "Once ready, we do a video call to show all products before dispatch.",
        "Remaining 30% is then collected, and the order is packed and dispatched.",
    ]),
    ("Taxes & Shipping", [
        "5% GST applicable.",
        "Shipping charges will be declared once the products are packed in the master carton.",
    ]),
]

y = 140
for heading, lines in policy_lines:
    c.setFillColor(WHITE)
    c.setFont("Poppins-Bold", 16)
    c.drawString(CONTENT_MARGIN, fy_top(y, 16), heading)
    y += 26
    c.setFont("Poppins", 13)
    for ln in lines:
        c.setFillColor(OFFWHITE)
        wrapped = wrap_text("\u2022 " + ln, "Poppins", 13, TABLE_WIDTH - 20)
        for i, wl in enumerate(wrapped):
            c.drawString(CONTENT_MARGIN + (16 if i > 0 else 0), fy_top(y, 13), wl)
            y += 20
    y += 18

c.setStrokeColor(LINE_GREY)
c.setLineWidth(1)
c.line(CONTENT_MARGIN, fy_top(y, 0), PAGE_W - CONTENT_MARGIN, fy_top(y, 0))
y += 34
c.setFillColor(WHITE)
c.setFont("Poppins-Bold", 16)
c.drawCentredString(PAGE_W / 2, fy_top(y, 16), "For orders and queries, contact:")
y += 30
c.setFont("Poppins-Bold", 20)
c.drawCentredString(PAGE_W / 2, fy_top(y, 20), "9654860712    \u2022    7817973637")
c.showPage()

# ==================================================================
# REFERRAL / SOCIAL PAGE
# ==================================================================
bg(BLACK)
header_logo()
c.setFillColor(WHITE)
c.setFont("Poppins-Bold", 28)
cy = 260
lines1 = wrap_text("Share this catalogue with friends & family who are searching for gifting products!",
                    "Poppins-Bold", 28, 1200)
for ln in lines1:
    c.drawCentredString(PAGE_W / 2, fy_top(cy, 28), ln)
    cy += 38

cy += 20
c.setFillColor(OFFWHITE)
c.setFont("Poppins-SemiBold", 17)
lines2 = wrap_text("If your friend orders something from us, you get one product FREE.",
                    "Poppins-SemiBold", 17, 1100)
for ln in lines2:
    c.drawCentredString(PAGE_W / 2, fy_top(cy, 17), ln)
    cy += 24

cy += 16
c.setFillColor(WHITE)
c.setFont("Poppins-Bold", 17)
c.drawCentredString(PAGE_W / 2, fy_top(cy, 17), "10 lucky winners will be chosen.")
cy += 60

c.setFillColor(OFFWHITE)
c.setFont("Poppins-SemiBold", 15)
c.drawCentredString(PAGE_W / 2, fy_top(cy, 15),
                     "Follow us \u2014 Instagram \u2022 YouTube \u2022 Threads \u2022 Facebook")

c.showPage()

c.save()
print("Saved:", OUT)

