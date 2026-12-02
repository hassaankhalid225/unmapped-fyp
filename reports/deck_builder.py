"""
DeckBuilder: Design system, layout helpers, and visual component library
for Unmapped FYP Presentation (python-pptx).
"""

import collections.abc
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# ==============================================================================
# 1. COLOR PALETTE (Strict adherence to Section 1 of PPT-Agent-Prompt.md)
# ==============================================================================
PRIMARY = RGBColor(27, 67, 50)       # #1B4332 - Forest Green
DARK_GREEN = RGBColor(19, 53, 39)    # #133527 - Dark Green
MID_GREEN = RGBColor(45, 106, 79)    # #2D6A4F - Mid Green
SOFT_GREEN = RGBColor(82, 183, 136)  # #52B788 - Soft Green
MIST = RGBColor(234, 242, 237)       # #EAF2ED - Mist background
MARIGOLD = RGBColor(245, 158, 11)    # #F59E0B - Accent / Hidden spots / Highlights
INK = RGBColor(17, 24, 39)           # #111827 - Body text
MUTED = RGBColor(107, 114, 128)      # #6B7280 - Muted text / Subtitles
LIGHT_BG = RGBColor(248, 249, 250)   # #F8F9FA - Light slide background
WHITE = RGBColor(255, 255, 255)      # #FFFFFF - Pure White
BORDER_COLOR = RGBColor(229, 231, 235) # Light card border
DARK_CARD_BG = RGBColor(25, 60, 45) # Dark card fill on dark slides
SUCCESS_GREEN = RGBColor(22, 163, 74)
DANGER_RED = RGBColor(220, 38, 38)

FONT_HEADING = "Arial"
FONT_BODY = "Arial"

class DeckBuilder:
    def __init__(self):
        self.prs = pptx.Presentation()
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)
        self.blank_layout = self.prs.slide_layouts[6] # completely blank layout

    def create_slide(self, bg_color=LIGHT_BG):
        """Creates a blank slide with the specified background color."""
        slide = self.prs.slides.add_slide(self.blank_layout)
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = bg_color
        return slide

    def add_header(self, slide, title, category=None, subtitle=None, is_dark=False):
        """Standardized slide header zone."""
        # Top boundary: 0.4 inches
        top_pos = Inches(0.4)
        
        # Category tag
        if category:
            cat_box = slide.shapes.add_textbox(Inches(0.8), top_pos, Inches(11.733), Inches(0.3))
            tf = cat_box.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            p.text = category.upper()
            p.font.name = FONT_HEADING
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = MARIGOLD if is_dark else MID_GREEN
            top_pos += Inches(0.24)

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.8), top_pos, Inches(11.733), Inches(0.48))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_HEADING
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = WHITE if is_dark else PRIMARY
        top_pos += Inches(0.45)

        # Subtitle
        if subtitle:
            sub_box = slide.shapes.add_textbox(Inches(0.8), top_pos, Inches(11.733), Inches(0.3))
            tf = sub_box.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            p.text = subtitle
            p.font.name = FONT_BODY
            p.font.size = Pt(11.5)
            p.font.color.rgb = SOFT_GREEN if is_dark else MUTED

    def add_footer(self, slide, slide_num, total_slides=50, is_dark=False):
        """Standardized slide footer with branding and slide number."""
        # Thin divider line
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(7.0), Inches(11.733), Inches(0.01))
        line.fill.solid()
        line.fill.fore_color.rgb = DARK_CARD_BG if is_dark else BORDER_COLOR
        line.line.color.rgb = DARK_CARD_BG if is_dark else BORDER_COLOR

        # Footer text left
        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(9.0), Inches(0.3))
        tf = footer_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = "Unmapped · FYP 2026–27 | University of Sargodha · BS Software Engineering"
        p.font.name = FONT_BODY
        p.font.size = Pt(8.5)
        p.font.color.rgb = SOFT_GREEN if is_dark else MUTED

        # Slide number right
        num_box = slide.shapes.add_textbox(Inches(10.0), Inches(7.05), Inches(2.533), Inches(0.3))
        tf = num_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT
        p.text = f"Slide {slide_num} of {total_slides}"
        p.font.name = FONT_BODY
        p.font.size = Pt(8.5)
        p.font.bold = True
        p.font.color.rgb = MARIGOLD if is_dark else MID_GREEN

    def set_notes(self, slide, presenter, notes_text):
        """Attaches formatted speaker notes to the slide."""
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        full_text = f"PRESENTER: {presenter}\n\n{notes_text.strip()}"
        tf.text = full_text

    def add_card(self, slide, left, top, width, height, bg_color=WHITE, border_color=BORDER_COLOR, line_width_pt=1):
        """Adds a clean rounded card shape."""
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        if border_color:
            shape.line.color.rgb = border_color
            shape.line.width = Pt(line_width_pt)
        else:
            shape.line.fill.background()
        return shape

    def add_badge(self, slide, left, top, width, height, text, bg_color=MIST, text_color=PRIMARY, font_size=9, bold=True):
        """Adds a compact rounded badge pill."""
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        shape.line.fill.background()
        tf = shape.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = text
        p.font.name = FONT_HEADING
        p.font.size = Pt(font_size)
        p.font.bold = bold
        p.font.color.rgb = text_color
        return shape

    def add_stat_box(self, slide, left, top, width, height, number_str, label_str, subtext="", accent_color=MARIGOLD, bg_color=WHITE):
        """Big-number KPI statistic card."""
        card = self.add_card(slide, left, top, width, height, bg_color=bg_color, border_color=BORDER_COLOR)
        
        # Color accent strip at top
        strip = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent_color
        strip.line.fill.background()

        tb = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.12), width - Inches(0.3), height - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        # Number
        p1 = tf.paragraphs[0]
        p1.text = number_str
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(28)
        p1.font.bold = True
        p1.font.color.rgb = accent_color
        
        # Label
        p2 = tf.add_paragraph()
        p2.text = label_str
        p2.font.name = FONT_HEADING
        p2.font.size = Pt(11)
        p2.font.bold = True
        p2.font.color.rgb = PRIMARY
        
        # Subtext
        if subtext:
            p3 = tf.add_paragraph()
            p3.text = subtext
            p3.font.name = FONT_BODY
            p3.font.size = Pt(8.5)
            p3.font.color.rgb = MUTED

    def add_phone_mockup(self, slide, left, top, width, height, screen_name, caption="", callouts=[]):
        """
        Creates a phone mockup placeholder (frame + screen placeholder + callouts).
        All elements are editable shapes so team can easily paste real screenshots.
        """
        # Outer chassis (dark green / slate)
        chassis = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        chassis.fill.solid()
        chassis.fill.fore_color.rgb = DARK_GREEN
        chassis.line.color.rgb = MID_GREEN
        chassis.line.width = Pt(1.5)

        # Screen area (inner rectangle with light fill)
        margin_x = Inches(0.1)
        margin_y = Inches(0.18)
        screen_w = width - (margin_x * 2)
        screen_h = height - (margin_y * 2)
        screen = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            left + margin_x,
            top + margin_y,
            screen_w,
            screen_h
        )
        screen.fill.solid()
        screen.fill.fore_color.rgb = RGBColor(241, 245, 249) # light slate placeholder
        screen.line.color.rgb = BORDER_COLOR
        screen.line.width = Pt(1)

        # Camera notch / island
        notch_w = width * 0.35
        notch_h = Inches(0.1)
        notch = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            left + (width - notch_w) / 2,
            top + Inches(0.22),
            notch_w,
            notch_h
        )
        notch.fill.solid()
        notch.fill.fore_color.rgb = DARK_GREEN
        notch.line.fill.background()

        # Text inside screen placeholder
        tf = screen.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = f"SCREENSHOT:\n{screen_name}"
        p.font.name = FONT_HEADING
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = "[Replace with App UI]"
        p2.font.name = FONT_BODY
        p2.font.size = Pt(7.5)
        p2.font.color.rgb = MUTED

        # Bottom home indicator
        bar_w = width * 0.4
        bar_h = Inches(0.04)
        bar = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            left + (width - bar_w) / 2,
            top + height - Inches(0.28),
            bar_w,
            bar_h
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = MUTED
        bar.line.fill.background()

        # Caption underneath
        if caption:
            c_box = slide.shapes.add_textbox(left - Inches(0.2), top + height + Inches(0.06), width + Inches(0.4), Inches(0.35))
            c_tf = c_box.text_frame
            c_tf.word_wrap = True
            c_tf.margin_left = c_tf.margin_top = c_tf.margin_right = c_tf.margin_bottom = 0
            cp = c_tf.paragraphs[0]
            cp.alignment = PP_ALIGN.CENTER
            cp.text = caption
            cp.font.name = FONT_HEADING
            cp.font.size = Pt(9.5)
            cp.font.bold = True
            cp.font.color.rgb = PRIMARY

        # Callouts pointing to features
        if callouts:
            callout_top = top + Inches(0.3)
            for idx, callout in enumerate(callouts):
                cb = slide.shapes.add_shape(
                    MSO_SHAPE.ROUNDED_RECTANGLE,
                    left + width + Inches(0.12),
                    callout_top,
                    Inches(2.5),
                    Inches(0.65)
                )
                cb.fill.solid()
                cb.fill.fore_color.rgb = WHITE
                cb.line.color.rgb = SOFT_GREEN
                cb.line.width = Pt(1)
                
                cbtf = cb.text_frame
                cbtf.word_wrap = True
                cbtf.margin_left = Inches(0.08)
                cbtf.margin_top = Inches(0.06)
                cbtf.margin_right = Inches(0.08)
                cbtf.margin_bottom = Inches(0.06)
                
                cp1 = cbtf.paragraphs[0]
                cp1.text = f"• {callout['title']}"
                cp1.font.name = FONT_HEADING
                cp1.font.size = Pt(8.5)
                cp1.font.bold = True
                cp1.font.color.rgb = PRIMARY
                
                cp2 = cbtf.add_paragraph()
                cp2.text = callout['desc']
                cp2.font.name = FONT_BODY
                cp2.font.size = Pt(7.5)
                cp2.font.color.rgb = MUTED
                
                callout_top += Inches(0.75)

    def add_laptop_mockup(self, slide, left, top, width, height, screen_name, caption="", callouts=[]):
        """
        Creates a browser / laptop admin panel placeholder.
        """
        # Outer screen frame
        frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        frame.fill.solid()
        frame.fill.fore_color.rgb = DARK_GREEN
        frame.line.color.rgb = MID_GREEN
        frame.line.width = Pt(1)

        # Browser header bar
        header_h = Inches(0.3)
        b_header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left + Inches(0.04), top + Inches(0.04), width - Inches(0.08), header_h)
        b_header.fill.solid()
        b_header.fill.fore_color.rgb = RGBColor(229, 231, 235)
        b_header.line.fill.background()

        # URL bar pill inside header
        url_pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left + Inches(0.8), top + Inches(0.08), width - Inches(1.8), Inches(0.2))
        url_pill.fill.solid()
        url_pill.fill.fore_color.rgb = WHITE
        url_pill.line.fill.background()
        utf = url_pill.text_frame
        utf.margin_left = Inches(0.08)
        utf.margin_top = utf.margin_bottom = utf.margin_right = 0
        up = utf.paragraphs[0]
        up.text = "https://unmapped-admin.92-5-11-155.sslip.io"
        up.font.name = FONT_BODY
        up.font.size = Pt(7.5)
        up.font.color.rgb = MUTED

        # Main display viewport
        screen_h = height - header_h - Inches(0.12)
        screen = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left + Inches(0.04), top + header_h + Inches(0.04), width - Inches(0.08), screen_h)
        screen.fill.solid()
        screen.fill.fore_color.rgb = RGBColor(248, 250, 252)
        screen.line.fill.background()
        
        stf = screen.text_frame
        stf.vertical_anchor = MSO_ANCHOR.MIDDLE
        sp = stf.paragraphs[0]
        sp.alignment = PP_ALIGN.CENTER
        sp.text = f"SCREENSHOT: {screen_name}"
        sp.font.name = FONT_HEADING
        sp.font.size = Pt(12)
        sp.font.bold = True
        sp.font.color.rgb = PRIMARY
        
        sp2 = stf.add_paragraph()
        sp2.alignment = PP_ALIGN.CENTER
        sp2.text = "[Next.js 15 Admin Console · Click to replace image]"
        sp2.font.name = FONT_BODY
        sp2.font.size = Pt(8.5)
        sp2.font.color.rgb = MUTED

        # Caption
        if caption:
            c_box = slide.shapes.add_textbox(left, top + height + Inches(0.05), width, Inches(0.3))
            ctf = c_box.text_frame
            ctf.margin_left = ctf.margin_top = ctf.margin_right = ctf.margin_bottom = 0
            cp = ctf.paragraphs[0]
            cp.alignment = PP_ALIGN.CENTER
            cp.text = caption
            cp.font.name = FONT_HEADING
            cp.font.size = Pt(10)
            cp.font.bold = True
            cp.font.color.rgb = PRIMARY

        # Callouts to the right
        if callouts:
            c_top = top + Inches(0.2)
            for callout in callouts:
                cb = slide.shapes.add_shape(
                    MSO_SHAPE.ROUNDED_RECTANGLE,
                    left + width + Inches(0.2),
                    c_top,
                    Inches(3.8),
                    Inches(0.85)
                )
                cb.fill.solid()
                cb.fill.fore_color.rgb = WHITE
                cb.line.color.rgb = SOFT_GREEN
                cb.line.width = Pt(1)
                
                cbtf = cb.text_frame
                cbtf.word_wrap = True
                cbtf.margin_left = cbtf.margin_right = Inches(0.12)
                cbtf.margin_top = cbtf.margin_bottom = Inches(0.08)
                
                cp1 = cbtf.paragraphs[0]
                cp1.text = f"• {callout['title']}"
                cp1.font.name = FONT_HEADING
                cp1.font.size = Pt(9.5)
                cp1.font.bold = True
                cp1.font.color.rgb = PRIMARY
                
                cp2 = cbtf.add_paragraph()
                cp2.text = callout['desc']
                cp2.font.name = FONT_BODY
                cp2.font.size = Pt(8.5)
                cp2.font.color.rgb = MUTED
                
                c_top += Inches(0.95)

    def add_table(self, slide, left, top, width, height, headers, rows, col_widths=None, header_bg=PRIMARY, font_size=9.5):
        """Creates a beautifully styled native PowerPoint table."""
        num_rows = len(rows) + 1
        num_cols = len(headers)
        
        table_shape = slide.shapes.add_table(num_rows, num_cols, left, top, width, height)
        table = table_shape.table
        
        # Adjust column widths
        if col_widths:
            for i, w in enumerate(col_widths):
                table.columns[i].width = w

        # Header Row
        for col_idx, header_text in enumerate(headers):
            cell = table.cell(0, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = header_bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_right = Inches(0.08)
            tf.margin_top = tf.margin_bottom = Inches(0.04)
            p = tf.paragraphs[0]
            p.text = header_text
            p.font.name = FONT_HEADING
            p.font.size = Pt(font_size + 0.5)
            p.font.bold = True
            p.font.color.rgb = WHITE

        # Data Rows
        for row_idx, row_data in enumerate(rows):
            bg = WHITE if (row_idx % 2 == 0) else MIST
            for col_idx, val in enumerate(row_data):
                cell = table.cell(row_idx + 1, col_idx)
                cell.fill.solid()
                cell.fill.fore_color.rgb = bg
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = cell.text_frame
                tf.word_wrap = True
                tf.margin_left = tf.margin_right = Inches(0.08)
                tf.margin_top = tf.margin_bottom = Inches(0.04)
                p = tf.paragraphs[0]
                p.text = str(val)
                p.font.name = FONT_BODY
                p.font.size = Pt(font_size)
                p.font.color.rgb = INK
                
                # Highlight checkmarks / crosses / badges
                if str(val) in ["✓", "Yes", "Covered", "PASS"]:
                    p.font.bold = True
                    p.font.color.rgb = SUCCESS_GREEN
                elif str(val) in ["✗", "No", "None", "FAIL", "Missing"]:
                    p.font.bold = True
                    p.font.color.rgb = DANGER_RED
                    
        return table_shape

    def add_flow_node(self, slide, left, top, width, height, title, subtitle="", bg_color=WHITE, border_color=MID_GREEN, title_color=PRIMARY):
        """Flow diagram node."""
        node = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        node.fill.solid()
        node.fill.fore_color.rgb = bg_color
        node.line.color.rgb = border_color
        node.line.width = Pt(1.5)
        
        tf = node.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.08)
        tf.margin_top = tf.margin_bottom = Inches(0.04)
        
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = title
        p.font.name = FONT_HEADING
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = title_color
        
        if subtitle:
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.text = subtitle
            p2.font.name = FONT_BODY
            p2.font.size = Pt(8)
            p2.font.color.rgb = MUTED
            
        return node

    def add_arrow(self, slide, left, top, width, height, color=MID_GREEN):
        """Block arrow shape for diagrams."""
        arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, left, top, width, height)
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = color
        arrow.line.fill.background()
        return arrow

    def add_down_arrow(self, slide, left, top, width, height, color=MID_GREEN):
        """Down arrow shape for diagrams."""
        arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, left, top, width, height)
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = color
        arrow.line.fill.background()
        return arrow

    def create_section_divider(self, slide_num, title, subtitle, presenter_name, presenter_role, key_takeaways, total_slides=50):
        """Dark forest green section divider slide."""
        slide = self.create_slide(bg_color=DARK_GREEN)
        
        # Left decorative mountain accent / pill
        accent_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.8), Inches(0.12), Inches(3.2))
        accent_bar.fill.solid()
        accent_bar.fill.fore_color.rgb = MARIGOLD
        accent_bar.line.fill.background()

        # Section badge
        sec_box = slide.shapes.add_textbox(Inches(1.2), Inches(1.8), Inches(10.0), Inches(0.35))
        stf = sec_box.text_frame
        stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
        sp = stf.paragraphs[0]
        sp.text = f"SECTION FOCUS · PART {slide_num // 10 + 1}"
        sp.font.name = FONT_HEADING
        sp.font.size = Pt(11)
        sp.font.bold = True
        sp.font.color.rgb = MARIGOLD

        # Title
        t_box = slide.shapes.add_textbox(Inches(1.2), Inches(2.2), Inches(10.5), Inches(1.0))
        ttf = t_box.text_frame
        ttf.word_wrap = True
        ttf.margin_left = ttf.margin_top = ttf.margin_right = ttf.margin_bottom = 0
        tp = ttf.paragraphs[0]
        tp.text = title
        tp.font.name = FONT_HEADING
        tp.font.size = Pt(36)
        tp.font.bold = True
        tp.font.color.rgb = WHITE

        # Subtitle
        sub_box = slide.shapes.add_textbox(Inches(1.2), Inches(3.2), Inches(10.5), Inches(0.5))
        sub_tf = sub_box.text_frame
        sub_tf.word_wrap = True
        sub_tf.margin_left = sub_tf.margin_top = sub_tf.margin_right = sub_tf.margin_bottom = 0
        subp = sub_tf.paragraphs[0]
        subp.text = subtitle
        subp.font.name = FONT_BODY
        subp.font.size = Pt(14)
        subp.font.color.rgb = SOFT_GREEN

        # Presenter Card (Bottom Left)
        pres_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(4.0), Inches(4.5), Inches(1.8))
        pres_card.fill.solid()
        pres_card.fill.fore_color.rgb = DARK_CARD_BG
        pres_card.line.color.rgb = MID_GREEN
        pres_card.line.width = Pt(1)
        
        ptf = pres_card.text_frame
        ptf.margin_left = ptf.margin_right = Inches(0.2)
        ptf.margin_top = ptf.margin_bottom = Inches(0.15)
        
        pp0 = ptf.paragraphs[0]
        pp0.text = "SECTION PRESENTER"
        pp0.font.name = FONT_HEADING
        pp0.font.size = Pt(8.5)
        pp0.font.bold = True
        pp0.font.color.rgb = MARIGOLD
        
        pp1 = ptf.add_paragraph()
        pp1.text = presenter_name
        pp1.font.name = FONT_HEADING
        pp1.font.size = Pt(16)
        pp1.font.bold = True
        pp1.font.color.rgb = WHITE
        
        pp2 = ptf.add_paragraph()
        pp2.text = presenter_role
        pp2.font.name = FONT_BODY
        pp2.font.size = Pt(10.5)
        pp2.font.color.rgb = SOFT_GREEN

        # Key Takeaways Box (Bottom Right)
        take_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.0), Inches(4.0), Inches(6.5), Inches(1.8))
        take_card.fill.solid()
        take_card.fill.fore_color.rgb = DARK_CARD_BG
        take_card.line.color.rgb = MID_GREEN
        take_card.line.width = Pt(1)
        
        ttf2 = take_card.text_frame
        ttf2.margin_left = ttf2.margin_right = Inches(0.2)
        ttf2.margin_top = ttf2.margin_bottom = Inches(0.15)
        
        tp0 = ttf2.paragraphs[0]
        tp0.text = "KEY DELIVERABLES IN THIS SECTION"
        tp0.font.name = FONT_HEADING
        tp0.font.size = Pt(8.5)
        tp0.font.bold = True
        tp0.font.color.rgb = MARIGOLD
        
        for item in key_takeaways:
            tp_item = ttf2.add_paragraph()
            tp_item.text = f"• {item}"
            tp_item.font.name = FONT_BODY
            tp_item.font.size = Pt(9.5)
            tp_item.font.color.rgb = WHITE

        self.add_footer(slide, slide_num, total_slides=total_slides, is_dark=True)
        return slide

