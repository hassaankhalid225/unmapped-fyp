"""
Unmapped FYP Approval Deck Generator (50 Slides)
Strictly adheres to:
- reports/PPT-Agent-Prompt.md
- Final Year Project BS Software Engineering, University of Sargodha
- High-polish visual UI with editable shapes, diagrams, mockups, and tables
- 60-120 words of speaker notes per slide with designated presenter
"""

import sys
import os
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# Import our custom DeckBuilder
sys.path.append(os.path.dirname(__file__))
from deck_builder import (
    DeckBuilder, PRIMARY, DARK_GREEN, MID_GREEN, SOFT_GREEN,
    MIST, MARIGOLD, INK, MUTED, LIGHT_BG, WHITE, BORDER_COLOR,
    DARK_CARD_BG, SUCCESS_GREEN, DANGER_RED, FONT_HEADING, FONT_BODY
)

def build_presentation():
    builder = DeckBuilder()
    total_slides = 50

    # ==========================================================================
    # SLIDE 1: Title Slide (Hero Dark Green)
    # ==========================================================================
    s1 = builder.create_slide(bg_color=DARK_GREEN)
    
    # Mountain accent silhouette (abstract geometric layered rectangles)
    m1 = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.2), Inches(11.733), Inches(5.3))
    m1.fill.solid()
    m1.fill.fore_color.rgb = DARK_CARD_BG
    m1.line.color.rgb = MID_GREEN
    m1.line.width = Pt(1)

    # University & Department Badge
    builder.add_badge(s1, Inches(1.2), Inches(1.6), Inches(6.0), Inches(0.35),
                      "UNIVERSITY OF SARGODHA · BS SOFTWARE ENGINEERING 2026–27",
                      bg_color=MID_GREEN, text_color=WHITE, font_size=9)

    # Project Title & Tagline
    t_box = s1.shapes.add_textbox(Inches(1.2), Inches(2.1), Inches(10.5), Inches(1.4))
    tf = t_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "Unmapped"
    p.font.name = FONT_HEADING
    p.font.size = Pt(46)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    p2 = tf.add_paragraph()
    p2.text = '"Discover the Pakistan maps don\'t show."'
    p2.font.name = FONT_HEADING
    p2.font.size = Pt(18)
    p2.font.color.rgb = MARIGOLD

    # Subtitle / Proposal Badge
    p3 = tf.add_paragraph()
    p3.text = "Final Year Project Approval Presentation · Project Defense & Feasibility Report"
    p3.font.name = FONT_BODY
    p3.font.size = Pt(12)
    p3.font.color.rgb = SOFT_GREEN

    # Team Members (3 Cards)
    team_data = [
        {"name": "Hassaan Khalid", "role": "Mobile & Backend Lead", "owns": "Flutter App, FastAPI Monolith, TOPTW Optimizer, VPS"},
        {"name": "Ehtisham Haider", "role": "Admin Panel Lead", "owns": "Next.js Admin, Verification Queue, Spatial Cross-Validation"},
        {"name": "Ali Akbar", "role": "AI / ML Lead", "owns": "M1–M5 Models, Annotation Pipeline, Kaggle MLOps, Research"}
    ]
    card_w = Inches(3.4)
    start_x = Inches(1.2)
    for idx, mem in enumerate(team_data):
        cx = start_x + (idx * Inches(3.7))
        c = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(3.9), card_w, Inches(1.6))
        c.fill.solid()
        c.fill.fore_color.rgb = DARK_GREEN
        c.line.color.rgb = MID_GREEN
        c.line.width = Pt(1)
        
        ctf = c.text_frame
        ctf.margin_left = ctf.margin_right = Inches(0.15)
        ctf.margin_top = ctf.margin_bottom = Inches(0.12)
        
        cp0 = ctf.paragraphs[0]
        cp0.text = mem["name"]
        cp0.font.name = FONT_HEADING
        cp0.font.size = Pt(13)
        cp0.font.bold = True
        cp0.font.color.rgb = WHITE
        
        cp1 = ctf.add_paragraph()
        cp1.text = mem["role"]
        cp1.font.name = FONT_BODY
        cp1.font.size = Pt(9.5)
        cp1.font.bold = True
        cp1.font.color.rgb = MARIGOLD
        
        cp2 = ctf.add_paragraph()
        cp2.text = mem["owns"]
        cp2.font.name = FONT_BODY
        cp2.font.size = Pt(8.5)
        cp2.font.color.rgb = SOFT_GREEN

    # Supervisor Info Box (Bottom)
    sup_box = s1.shapes.add_textbox(Inches(1.2), Inches(5.7), Inches(10.5), Inches(0.4))
    stf = sup_box.text_frame
    stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    sp.text = "Project Supervisor: Sir Summair raza | Department of Computer Science & Software Engineering"
    sp.font.name = FONT_BODY
    sp.font.size = Pt(10)
    sp.font.bold = True
    sp.font.color.rgb = WHITE

    builder.add_footer(s1, 1, total_slides, is_dark=True)
    builder.set_notes(s1, "All Team Members (Hassaan Khalid opening)",
        "Good morning respected supervisor Sir Summair raza and members of the evaluation committee. We are thrilled to present Unmapped, an AI-powered travel planning and spatial intelligence ecosystem engineered specifically for the complex terrain of Pakistan. I am Hassaan Khalid, leading the mobile and backend engineering; with me are Ehtisham Haider, who leads our web admin and spatial verification platform, and Ali Akbar, who leads our artificial intelligence and machine learning research. Today, we will demonstrate that Unmapped is not an API wrapper or a theoretical concept, but an actively functioning software system with self-trained models and a clear academic contribution solving critical real-world mountain tourism challenges.")

    # ==========================================================================
    # SLIDE 2: Executive Agenda
    # ==========================================================================
    s2 = builder.create_slide()
    builder.add_header(s2, "Executive Presentation Agenda", category="PROJECT ROADMAP",
                       subtitle="A structured 8-part walkthrough of the problem, software architecture, self-trained AI, and progress.")
    
    agenda_parts = [
        ("01", "The Origin & Problem", "Malam Jabba trip to Zero Point; 4 critical mountain tourism pain points in Pakistan."),
        ("02", "Honest Market Reality", "Market comparison, commercial differentiation, and our core scientific gap."),
        ("03", "The Unmapped Solution", "The 4 core pillars: Discover, Plan, Re-route, and Stay Safe."),
        ("04", "Architecture & Team", "System design, modern production tech stack, and 3-member ownership matrix."),
        ("05", "Mobile App Experience", "11 mobile screen walkthroughs: offline vault, interactive map, single-tap re-route."),
        ("06", "Admin & Moderation", "Verification queue, satellite cross-validation, live hazard dispatch, and audit logs."),
        ("07", "AI / ML Deep Dive", "5 self-trained models (M1–M5), ethical data corpus, Kaggle MLOps, and experiment plan."),
        ("08", "Execution & Defense", "TOPTW optimizer, Murree 2022 safety design, live stats (75 tests), timeline, and Q&A.")
    ]
    
    col_w = Inches(2.75)
    row_h = Inches(2.1)
    for i, (num, title, desc) in enumerate(agenda_parts):
        col = i % 4
        row = i // 4
        x = Inches(0.8) + (col * Inches(2.98))
        y = Inches(1.8) + (row * Inches(2.4))
        
        card = builder.add_card(s2, x, y, col_w, row_h, bg_color=WHITE, border_color=BORDER_COLOR)
        
        # Pill for part number
        builder.add_badge(s2, x + Inches(0.15), y + Inches(0.15), Inches(0.6), Inches(0.28),
                          num, bg_color=MIST, text_color=PRIMARY, font_size=10)
        
        tb = s2.shapes.add_textbox(x + Inches(0.15), y + Inches(0.55), col_w - Inches(0.3), row_h - Inches(0.65))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_HEADING
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = PRIMARY
        
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_BODY
        p2.font.size = Pt(9)
        p2.font.color.rgb = MUTED

    builder.add_footer(s2, 2, total_slides)
    builder.set_notes(s2, "Hassaan Khalid",
        "This presentation is organized into eight logical sections designed to address every academic and technical question thoroughly. We start with the authentic origin story of our project and the four severe pain points travelers face in Pakistan's northern regions. We then provide an honest market analysis showing why existing domestic and global solutions fall short. Following that, we present our four-pillar solution, system architecture, and detailed walkthroughs of both our mobile application and web admin portal. The core of our defense details our five self-trained machine learning models and formal experimental design, concluding with our mathematical optimizer, safety protocols, and live production deployment status.")

    # ==========================================================================
    # SLIDE 3: The Origin Story: Malam Jabba → "Zero Point"
    # ==========================================================================
    s3 = builder.create_slide()
    builder.add_header(s3, 'The Origin Story: Malam Jabba → "Zero Point"', category="PROBLEM IDENTIFICATION",
                       subtitle="How a firsthand travel failure in Swat revealed Pakistan's massive unmapped tourism gap.")
    
    # Story Left Card (The Experience)
    c1 = builder.add_card(s3, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
    builder.add_badge(s3, Inches(1.1), Inches(2.05), Inches(2.4), Inches(0.3), "FIELD EXPERIENCE · SWAT", bg_color=MIST, text_color=PRIMARY)
    
    tb1 = s3.shapes.add_textbox(Inches(1.1), Inches(2.45), Inches(5.0), Inches(3.9))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
    
    p = tf1.paragraphs[0]
    p.text = "The Illusion of Mapped Tourism"
    p.font.name = FONT_HEADING
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    story_bullets = [
        "During a research and travel trip to Malam Jabba (Swat), the commercial destination itself felt crowded and ordinary.",
        "A local resident offered to guide the team through unmarked village pathways to a spot known locally as 'Zero Point'.",
        "Zero Point offered an extraordinary, unspoiled panoramic view of the Hindu Kush range — a true top-tier tourist experience.",
        "When we opened Google Maps to pin and save it: Nothing existed. No marker, no road, no reviews, no search results.",
        "Yet, when searching social media in Urdu and Roman-Urdu, hundreds of travelers had posted about 'Zero Point Malam Jabba' with vague verbal directions like 'Kalam road se 20 min aage'."
    ]
    for b in story_bullets:
        pb = tf1.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(10)
        pb.font.color.rgb = INK

    # Story Right Card (The Research Epiphany)
    c2 = builder.add_card(s3, Inches(6.8), Inches(1.8), Inches(5.733), Inches(4.8), bg_color=DARK_GREEN, border_color=MID_GREEN)
    builder.add_badge(s3, Inches(7.1), Inches(2.05), Inches(2.8), Inches(0.3), "THE RESEARCH EPIPHANY", bg_color=DARK_CARD_BG, text_color=MARIGOLD)
    
    tb2 = s3.shapes.add_textbox(Inches(7.1), Inches(2.45), Inches(5.1), Inches(3.9))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    
    p = tf2.paragraphs[0]
    p.text = "The Unmapped Phenomenon"
    p.font.name = FONT_HEADING
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    epiphany_bullets = [
        "Pakistan's finest mountain destinations live in code-mixed social media text (Urdu / Roman-Urdu / English) and oral local knowledge.",
        "Global mapping giants (Google Maps, Apple Maps) rely on formal municipal registries that do not exist in northern Pakistan valleys.",
        "General LLMs (ChatGPT, Gemini) hallucinate non-existent roads and cannot provide coordinates for unmapped informal locations.",
        "A profound scientific problem was uncovered: Can we train custom NLP models to extract informal place mentions, spatially resolve unnamed coordinates, and generate safe, feasible mountain itineraries?",
        "This moment gave birth to Unmapped: discovering the Pakistan maps cannot show."
    ]
    for b in epiphany_bullets:
        pb = tf2.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(10)
        pb.font.color.rgb = MIST

    builder.add_footer(s3, 3, total_slides)
    builder.set_notes(s3, "Hassaan Khalid",
        "The inspiration for Unmapped was born out of a real personal travel frustration. While visiting Malam Jabba in Swat, the main resort area felt highly commercialized and underwhelming. A local resident offered to take us up a narrow dirt path to a ridge called 'Zero Point'. The view was breathtaking, rivaling international viewpoints. But when we opened Google Maps to bookmark it, it simply did not exist. There was no pin, no road, and no record. Yet later, searching Instagram and TikTok, we found dozens of Pakistani travelers talking about this exact spot in Roman Urdu, giving verbal directions like 'Malam Jabba se aage village ke andar'. This revealed our core research problem: Pakistan's best tourism data is trapped in code-mixed social text, invisible to global search engines.")

    # ==========================================================================
    # SLIDE 4: The 4 Critical Mountain Tourism Pain Points
    # ==========================================================================
    s4 = builder.create_slide()
    builder.add_header(s4, "The 4 Critical Mountain Tourism Pain Points", category="MARKET NEED",
                       subtitle="Severe informational and infrastructural hurdles faced by travelers in Pakistan's northern regions.")
    
    pain_points = [
        {"icon": "01", "title": "Hidden Local Knowledge", "accent": MARIGOLD,
         "bullets": [
             "Local knowledge is trapped in code-mixed Urdu / Roman-Urdu social media posts and oral directions.",
             "Global mapping engines index only registered urban businesses, leaving 70%+ of northern natural gems unmapped.",
             "Tourists end up crowding the same 5 commercial spots while pristine valleys remain completely inaccessible."
         ]},
        {"icon": "02", "title": "Unrealistic Travel Times", "accent": PRIMARY,
         "bullets": [
             "Google Maps and OSRM assume standard highway speeds, ignoring steep gradients, unpaved surfaces, and jeep tracks.",
             "A 20 km mountain stretch estimated at 30 mins often takes 2.5 hours in reality due to terrain and single-lane bottlenecks.",
             "Generic AI planners produce mathematically impossible daily itineraries that leave tourists stranded after dark."
         ]},
        {"icon": "03", "title": "Fatal Safety & Hazard Gaps", "accent": DANGER_RED,
         "bullets": [
             "The Murree tragedy of Jan 2022 resulted in 22-23 deaths inside trapped vehicles during a sudden blizzard.",
             "The official inquiry confirmed severe weather warnings were never delivered in a consumable format to tourists.",
             "Hazard advisories remain fragmented across NDMA, PMD, NHMP, and NHA with zero public consumer APIs."
         ]},
        {"icon": "04", "title": "Severe Cellular Blackouts", "accent": MID_GREEN,
         "bullets": [
             "Deep valley corridors in Swat, Kalam, and Galiyat experience complete loss of cellular connectivity.",
             "Cloud-dependent travel apps crash or freeze without an internet connection, leaving travelers stranded.",
             "An effective travel platform in northern Pakistan must operate offline-first with pre-cached vector maps and routes."
         ]}
    ]
    
    pw = Inches(2.75)
    ph = Inches(4.8)
    for idx, p_info in enumerate(pain_points):
        px = Inches(0.8) + (idx * Inches(2.98))
        card = builder.add_card(s4, px, Inches(1.8), pw, ph, bg_color=WHITE, border_color=BORDER_COLOR)
        
        # Color bar top
        strip = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, px, Inches(1.8), pw, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = p_info["accent"]
        strip.line.fill.background()
        
        # Pill
        builder.add_badge(s4, px + Inches(0.15), Inches(2.05), Inches(0.8), Inches(0.28),
                          f"PAIN {p_info['icon']}", bg_color=MIST, text_color=PRIMARY)
        
        tb = s4.shapes.add_textbox(px + Inches(0.15), Inches(2.45), pw - Inches(0.3), ph - Inches(0.75))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = p_info["title"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        for b in p_info["bullets"]:
            pb = tf.add_paragraph()
            pb.text = f"• {b}"
            pb.font.name = FONT_BODY
            pb.font.size = Pt(9)
            pb.font.color.rgb = INK

    builder.add_footer(s4, 4, total_slides)
    builder.set_notes(s4, "Hassaan Khalid",
        "Our investigation across Swat and Murree identified four critical barriers that make mountain tourism in Pakistan uniquely difficult. First, authentic destination knowledge is locked inside informal code-mixed Urdu posts on TikTok, Facebook, and Instagram. Second, travel time calculation in mountains is fundamentally broken: flat-road routing engines estimate driving times based on speed limits, ignoring hairpins, rocky terrain, and seasonal mud. Third, and most critically, is safety: the Murree disaster of January 2022 showed the deadly cost of fragmented emergency information when twenty-two tourists froze in their vehicles. And fourth, cellular signals frequently disappear in high valleys, making ordinary online apps completely useless without an offline-first architecture.")

    # ==========================================================================
    # SLIDE 5: Honest Market Reality Check
    # ==========================================================================
    s5 = builder.create_slide()
    builder.add_header(s5, "Honest Market Reality Check", category="COMPETITIVE ANALYSIS",
                       subtitle="Frank analysis of the market landscape. Claiming to be the 'first AI travel planner' is false.")
    
    headers = ["Product / Solution", "What It Does Well", "Critical Shortcomings in Pakistan", "Unmapped Contrast"]
    rows = [
        ["Travel.pk / Wonderplan / Gemini", "Automated multi-day itineraries using LLMs", "No hidden spots, no Roman-Urdu, flatland road bias, misses unmapped places", "Custom mountain optimizer + hidden spot mining"],
        ["Government Apps (KP Tourism, Visit GB, Magnificent Punjab)", "Official place directories and hotel booking links", "No itinerary planning; 3.6★ rating with frequent crashes; outdated data", "Automated day-by-day routing with live hazard verification"],
        ["Safe Tourism Murree (Murree Police, Mar 2026)", "Emergency directory, chatbot, 1122 & police contacts", "Murree only; Android only; directory only; no trip generation or hidden spots", "Multi-region, automated scheduling, integrated emergency center"],
        ["Global Planners (Wanderlog, Layla, Polarsteps)", "Polished UI, social trip collaboration, global POIs", "Extremely thin Pakistan coverage; English-only; requires active internet", "Offline vector maps, code-mixed Urdu data, mountain realism"],
        ["Typical FYP Ideas (TravelTailor, SafarSmart PK)", "Standard ChatGPT prompt wrappers calling OpenAI API", "Generic commodity wrappers; 0.6% constraint pass rate; zero research depth", "5 self-trained ML models + pure Python TOPTW solver"]
    ]
    
    col_widths = [Inches(2.5), Inches(3.0), Inches(3.5), Inches(2.733)]
    builder.add_table(s5, Inches(0.8), Inches(1.8), Inches(11.733), Inches(4.2), headers, rows, col_widths=col_widths, font_size=9)
    
    # Bottom callout card
    callout = builder.add_card(s5, Inches(0.8), Inches(6.15), Inches(11.733), Inches(0.65), bg_color=MIST, border_color=MID_GREEN)
    ctb = s5.shapes.add_textbox(Inches(1.0), Inches(6.2), Inches(11.3), Inches(0.55))
    ctf = ctb.text_frame
    ctf.margin_left = ctf.margin_top = ctf.margin_right = ctf.margin_bottom = 0
    cp = ctf.paragraphs[0]
    cp.text = "HONEST SCOPE DIFFERENTIATION: Only ~1.5 of 10 travel features are scientifically novel. We focus our core research on the two hardest gaps: discovering unmapped spots from code-mixed social text, and mountain-realistic stability-preserving re-routing."
    cp.font.name = FONT_BODY
    cp.font.size = Pt(8.5)
    cp.font.bold = True
    cp.font.color.rgb = PRIMARY

    builder.add_footer(s5, 5, total_slides)
    builder.set_notes(s5, "Hassaan Khalid",
        "We want to be completely transparent with the panel: claiming to be the 'first AI travel planner for Pakistan' is factually untrue, and many student projects make that empty claim. Products like Wonderplan, Travel.pk, and Google Gemini already generate basic travel itineraries. Furthermore, government initiatives like the KP Tourism app and Magnificent Punjab exist, but they are static directories prone to crashes. In March 2026, Murree Police launched 'Safe Tourism Murree', which is an emergency chatbot for a single city. What none of these products possess is the ability to discover unmapped places from code-mixed local languages, accurately model mountain travel physics, or operate safely in zero-connectivity valleys.")

    # ==========================================================================
    # SLIDE 6: What Nobody Does Yet: The Core Scientific Gap
    # ==========================================================================
    s6 = builder.create_slide()
    builder.add_header(s6, "What Nobody Does Yet: The Core Scientific Gap", category="RESEARCH POSITIONING",
                       subtitle="The intersection where global Big Tech and LLM wrappers completely break down.")
    
    # Big Statement Hero Card
    hero = builder.add_card(s6, Inches(0.8), Inches(1.8), Inches(11.733), Inches(1.2), bg_color=DARK_GREEN, border_color=MID_GREEN)
    htb = s6.shapes.add_textbox(Inches(1.1), Inches(1.95), Inches(11.1), Inches(0.9))
    htf = htb.text_frame
    htf.word_wrap = True
    htf.margin_left = htf.margin_top = htf.margin_right = htf.margin_bottom = 0
    hp = htf.paragraphs[0]
    hp.text = '"Nobody systematically extracts, geolocates, verifies, and schedules unmapped tourist spots from noisy code-mixed local social media for developing mountain regions."'
    hp.font.name = FONT_HEADING
    hp.font.size = Pt(16)
    hp.font.bold = True
    hp.font.color.rgb = MARIGOLD

    # Two comparison cards
    # Left: The Commodity Status Quo
    c_left = builder.add_card(s6, Inches(0.8), Inches(3.2), Inches(5.7), Inches(3.6), bg_color=WHITE, border_color=BORDER_COLOR)
    builder.add_badge(s6, Inches(1.0), Inches(3.4), Inches(2.6), Inches(0.28), "THE COMMODITY STATUS QUO", bg_color=MIST, text_color=DANGER_RED)
    
    t_left = s6.shapes.add_textbox(Inches(1.0), Inches(3.8), Inches(5.3), Inches(2.8))
    tf_l = t_left.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_top = tf_l.margin_right = tf_l.margin_bottom = 0
    
    p = tf_l.paragraphs[0]
    p.text = "Commercial Planners & LLM Wrappers"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = INK
    
    sq_bullets = [
        "Rely on existing Google Places API / Yelp databases; cannot surface unmapped spots.",
        "Expect clean English text; completely fail on Roman-Urdu phrases like 'chupa hua waterfall'.",
        "Prompt LLMs directly for itineraries, suffering severe temporal and geometric hallucinations.",
        "Assume flat highway speeds, ignoring seasonal mud, hairpins, and jeep track realities.",
        "Require uninterrupted 4G cloud access, breaking down completely in mountain dead zones."
    ]
    for b in sq_bullets:
        pb = tf_l.add_paragraph()
        pb.text = f"✗  {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = MUTED

    # Right: The Unmapped Breakthrough
    c_right = builder.add_card(s6, Inches(6.833), Inches(3.2), Inches(5.7), Inches(3.6), bg_color=WHITE, border_color=SOFT_GREEN)
    builder.add_badge(s6, Inches(7.033), Inches(3.4), Inches(2.6), Inches(0.28), "THE UNMAPPED BREAKTHROUGH", bg_color=MIST, text_color=SUCCESS_GREEN)
    
    t_right = s6.shapes.add_textbox(Inches(7.033), Inches(3.8), Inches(5.3), Inches(2.8))
    tf_r = t_right.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_top = tf_r.margin_right = tf_r.margin_bottom = 0
    
    p = tf_r.paragraphs[0]
    p.text = "Self-Trained AI + Pure Spatial Optimization"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    ub_bullets = [
        "M1 NER extracts spot spans, anchor towns, and route hints from code-mixed Urdu text.",
        "Informal Resolver geolocates unmapped spots using anchors + hints with uncertainty bounds.",
        "M3 Credibility model ranks candidates; human moderators verify pins before user display.",
        "Formal multi-day TOPTW solver guarantees feasible itineraries in 0.05s without LLM hallucinations.",
        "Offline-first Hive caching with vector tile bundles enables full operation in airplane mode."
    ]
    for b in ub_bullets:
        pb = tf_r.add_paragraph()
        pb.text = f"✓  {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = INK

    builder.add_footer(s6, 6, total_slides)
    builder.set_notes(s6, "Hassaan Khalid",
        "This slide defines the exact thesis of our Final Year Project. Mainstream technology companies design travel solutions for structured, data-rich Western cities where every coffee shop has an OSM or Google Place ID. When applied to Swat, Gilgit, or Galiyat, this assumption completely breaks down. Our true technical innovation lies at the boundary between low-resource NLP and spatial optimization: extracting informal mentions from noisy Roman-Urdu social media, resolving their approximate coordinates through anchor points and directional hints, validating their credibility with human moderation, and passing them to an algorithmic mountain optimizer that operates strictly offline.")

    # ==========================================================================
    # SLIDE 7: The Unmapped Solution: 4 Architectural Pillars
    # ==========================================================================
    s7 = builder.create_slide()
    builder.add_header(s7, "The Unmapped Solution: 4 Architectural Pillars", category="SOLUTION OVERVIEW",
                       subtitle="An integrated ecosystem linking automated discovery, algorithmic planning, and safety.")
    
    pillars = [
        {"num": "P1", "name": "DISCOVER", "sub": "Code-Mixed Social Mining", "accent": MARIGOLD,
         "details": [
             "Self-trained NLP models (M1/M2) parse noisy Urdu & Roman-Urdu social posts.",
             "Informal place resolver identifies coordinates via anchor points + route hints.",
             "HDBSCAN clusters duplicate mentions across independent platforms.",
             "Calibrated credibility model (M3) ranks spots for human verification queue."
         ]},
        {"num": "P2", "name": "PLAN", "sub": "Mountain-Aware Optimizer", "accent": PRIMARY,
         "details": [
             "Multi-day TOPTW solver produces realistic schedules in 0.05 seconds.",
             "Learned travel times (M4) correct OSRM flatland speed bias.",
             "Dynamic visit duration model (M5) predicts realistic dwell times.",
             "Strictly respects sunset daylight, road surface, and user pace (relaxed/packed)."
         ]},
        {"num": "P3", "name": "RE-ROUTE", "sub": "Stability-Preserving Replanning", "accent": MID_GREEN,
         "details": [
             "Single-tap itinerary modification without restarting trip planning from scratch.",
             "Preserves liked and locked spots; intelligently swaps unselected stops.",
             "Guarantees route feasibility without introducing circuitous travel detours.",
             "Instant version history rollback allowing travelers to restore previous drafts."
         ]},
        {"num": "P4", "name": "STAY SAFE", "sub": "Defense-in-Depth Protection", "accent": DANGER_RED,
         "details": [
             "Only human-verified spots ever enter traveler recommendations.",
             "Safety tiers (A/B/C) clearly inform travelers of 4x4 or hiking requirements.",
             "Live hazard alerts automatically evict blocked spots within 300 meters.",
             "Complete offline bundle ensures navigation functions in dead zones."
         ]}
    ]
    
    card_w = Inches(2.75)
    card_h = Inches(4.8)
    for idx, pil in enumerate(pillars):
        px = Inches(0.8) + (idx * Inches(2.98))
        card = builder.add_card(s7, px, Inches(1.8), card_w, card_h, bg_color=WHITE, border_color=BORDER_COLOR)
        
        # Color accent strip top
        strip = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, px, Inches(1.8), card_w, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = pil["accent"]
        strip.line.fill.background()
        
        builder.add_badge(s7, px + Inches(0.15), Inches(2.05), Inches(0.8), Inches(0.28),
                          pil["num"], bg_color=MIST, text_color=PRIMARY)
        
        tb = s7.shapes.add_textbox(px + Inches(0.15), Inches(2.45), card_w - Inches(0.3), card_h - Inches(0.75))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = pil["name"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        p_sub = tf.add_paragraph()
        p_sub.text = pil["sub"]
        p_sub.font.name = FONT_BODY
        p_sub.font.size = Pt(9.5)
        p_sub.font.bold = True
        p_sub.font.color.rgb = pil["accent"]
        
        for d in pil["details"]:
            pd = tf.add_paragraph()
            pd.text = f"• {d}"
            pd.font.name = FONT_BODY
            pd.font.size = Pt(9)
            pd.font.color.rgb = INK

    builder.add_footer(s7, 7, total_slides)
    builder.set_notes(s7, "Hassaan Khalid",
        "To solve this problem comprehensively, Unmapped is structured around four architectural pillars. Discover is our automated data ingestion and machine learning engine that listens to local language social media, filters noise, resolves coordinates, and scores credibility. Plan is our pure Python itinerary solver that calculates feasible routes considering daylight, mountain terrain, and vehicle class. Re-route gives travelers immediate flexibility with a single tap, preserving the places they love while replacing unwanted stops without circuitous backtracking. And Stay Safe incorporates human-in-the-loop verification, safety tiers, live hazard eviction, and full offline caching to protect travelers in unpredictable conditions.")

    # ==========================================================================
    # SLIDE 8: Novelty and Research Gaps (G1–G5)
    # ==========================================================================
    s8 = builder.create_slide()
    builder.add_header(s8, "Academic Novelty & Research Gaps (G1–G5)", category="RESEARCH CONTRIBUTIONS",
                       subtitle="Formal research gaps targeted for publication in ACL workshops / IEEE Access.")
    
    headers = ["Gap ID", "Identified Research Gap", "Existing Literature Limitation", "Our Concrete Academic Contribution"]
    rows = [
        ["G1", "Developing-Country Mountain Itinerary Benchmark", "Benchmarks (TravelPlanner ICML'24, ITINERA EMNLP'24) are 100% urban, flat, and data-dense.", "First Swat & Galiyat tourist benchmark containing true mountain transit times and dwell durations."],
        ["G2", "Code-Mixed Urdu/Roman-Urdu POI Discovery", "POI discovery literature is English/Chinese and geotag-dependent; Urdu NER is non-touristic.", "First annotated corpus of Roman-Urdu tourism text + M1 NER (XLM-R+CRF) + M2 hidden classifier."],
        ["G3", "Geolocation of Unnamed & Informal Places", "Gazetteers (OSM, GeoNames) require existing named entries; fail on informal verbal references.", "Spatial resolver combining anchor town + route hint + geotags with rigorous uncertainty radius."],
        ["G4", "Mountain Road Travel-Time Bias Correction", "OSRM & Google ETAs assume map speed limits, causing 30%-60% error on mountain roads.", "Learned LightGBM correction model (M4) trained on real GPS traces reducing MAPE by >=30%."],
        ["G5", "Credibility & Safety Calibration for Social POIs", "Social POI mining ignores promotional spam, hallucinated pins, and treacherous mountain access.", "Calibrated monotonic credibility model (M3) + safety tier classifier (M3b) with human-in-the-loop."]
    ]
    
    col_widths = [Inches(0.9), Inches(2.6), Inches(3.8), Inches(4.433)]
    builder.add_table(s8, Inches(0.8), Inches(1.8), Inches(11.733), Inches(4.2), headers, rows, col_widths=col_widths, font_size=9)
    
    # Bottom literature citation box
    lit_box = builder.add_card(s8, Inches(0.8), Inches(6.15), Inches(11.733), Inches(0.65), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    ltb = s8.shapes.add_textbox(Inches(1.0), Inches(6.2), Inches(11.3), Inches(0.55))
    ltf = ltb.text_frame
    ltf.margin_left = ltf.margin_top = ltf.margin_right = ltf.margin_bottom = 0
    lp = ltf.paragraphs[0]
    lp.text = "KEY LITERATURE CITATIONS: TravelPlanner (Xie et al., ICML 2024: LLMs fail 99.4% of constraints); Formal Solvers (Hao et al., NAACL 2025: 93.9% pass rate); ITINERA (EMNLP 2024); TripCraft (ACL 2025); Vansteenwegen et al. (2009 TOPTW); XLM-RoBERTa (Conneau et al., 2020)."
    lp.font.name = FONT_BODY
    lp.font.size = Pt(8)
    lp.font.color.rgb = SOFT_GREEN

    builder.add_footer(s8, 8, total_slides)
    builder.set_notes(s8, "Ali Akbar",
        "Respected supervisor, this slide outlines the core academic novelty that differentiates our project from standard software engineering applications. We have grounded our work in five specific, defensible research gaps. While leading venues like ICML and EMNLP recently published travel planning benchmarks like TravelPlanner and ITINERA, they are exclusively focused on data-rich Western cities like New York and London. There is zero benchmark data for mountainous developing regions. Furthermore, POI extraction literature relies heavily on English and Chinese with precise geotags. Our contribution includes the first Roman-Urdu tourism corpus, an informal spatial resolver, and a learned mountain travel-time correction model, forming the foundation of our upcoming paper.")

    # ==========================================================================
    # SLIDE 9: "Not an API Wrapper, Not ChatGPT"
    # ==========================================================================
    s9 = builder.create_slide()
    builder.add_header(s9, '"Not an API Wrapper, Not ChatGPT"', category="SYSTEM INTEGRITY",
                       subtitle="Why generic Large Language Models fail on travel planning, and how Unmapped differs.")
    
    # Left Box: Why LLMs Fail (0.6% pass rate)
    c1 = builder.add_card(s9, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
    builder.add_badge(s9, Inches(1.1), Inches(2.05), Inches(2.6), Inches(0.28), "THE PROVEN FAILURE OF LLMs", bg_color=MIST, text_color=DANGER_RED)
    
    tb1 = s9.shapes.add_textbox(Inches(1.1), Inches(2.45), Inches(5.0), Inches(4.0))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
    
    p = tf1.paragraphs[0]
    p.text = "ICML 2024 Benchmark Reality"
    p.font.name = FONT_HEADING
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    llm_fails = [
        "TravelPlanner Benchmark (Xie et al., ICML 2024): State-of-the-art GPT-4 passes only 0.6% of hard multi-constraint travel problems.",
        "Severe Spatial Hallucination: LLMs invent fictional road connections and underestimate mountain driving times by 300%.",
        "Budget & Time Violations: LLMs schedule visits after scenic spots are closed or after sunset in high-altitude valleys.",
        "Expensive & Brittle: Calling proprietary LLM APIs per trip is cost-prohibitive, introduces latency, and breaks in offline environments.",
        "Coordinates Black Hole: LLMs cannot output reliable spatial coordinates for places unmapped in standard training sets."
    ]
    for b in llm_fails:
        pb = tf1.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = INK

    # Right Box: The Unmapped Architecture (Self-Trained + Formal Solver)
    c2 = builder.add_card(s9, Inches(6.8), Inches(1.8), Inches(5.733), Inches(4.8), bg_color=DARK_GREEN, border_color=MID_GREEN)
    builder.add_badge(s9, Inches(7.1), Inches(2.05), Inches(2.8), Inches(0.28), "THE UNMAPPED ENGINEERING PROOF", bg_color=DARK_CARD_BG, text_color=MARIGOLD)
    
    tb2 = s9.shapes.add_textbox(Inches(7.1), Inches(2.45), Inches(5.1), Inches(4.0))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    
    p = tf2.paragraphs[0]
    p.text = "Self-Trained AI + Formal TOPTW Solver"
    p.font.name = FONT_HEADING
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    proof_points = [
        "LLMs Never Decide Coordinates or Routes: LLMs are strictly excluded from generating travel plans, routing, or coordinates.",
        "Pure Python TOPTW Solver: Custom solver (Insertion -> 2-opt -> Swap) solves 150 candidate spots across 5 days in 0.05 seconds with 100% constraint satisfaction.",
        "5 Self-Trained Machine Learning Models: M1 NER, M2 Classifier, M3 Credibility, M4 Travel Correction, and M5 Visit Duration trained on Kaggle GPUs.",
        "Self-Hosted OpenStreetMap + OSRM: Independent routing infrastructure without reliance on costly Google Maps API credits.",
        "ONNX int8 Edge Serving: Models run directly on our backend CPU with sub-50ms latency and rule-based fallbacks."
    ]
    for b in proof_points:
        pb = tf2.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = MIST

    builder.add_footer(s9, 9, total_slides)
    builder.set_notes(s9, "Hassaan Khalid",
        "A common skepticism with final year travel projects is the assumption that it is just another ChatGPT wrapper. We want to state unequivocally: Unmapped does not use LLMs for routing, coordinates, or itinerary generation. Academic research from ICML 2024 proved that GPT-4 agents fail 99.4% of real travel constraints because language models cannot calculate geometric distances or enforce hard temporal budgets. Instead, our itinerary generation is handled by a custom-written Team Orienteering Problem with Time Windows solver that executes in fifty milliseconds. Our AI component consists of five self-trained machine learning models trained on our own annotated dataset, exported to ONNX, and served from our live VPS.")

    # ==========================================================================
    # SLIDE 10: Team Dashboard & Responsibility Matrix
    # ==========================================================================
    s10 = builder.create_slide()
    builder.add_header(s10, "Team Dashboard & Responsibility Matrix", category="ENGINEERING GOVERNANCE",
                       subtitle="Clear separation of concerns across mobile, web admin, and machine learning research.")
    
    # 3 Member Cards
    team_members = [
        {"name": "Hassaan Khalid", "role": "Mobile & Backend Lead", "status": "LIVE IN PRODUCTION", "status_color": SUCCESS_GREEN,
         "tools": "Flutter · Dart · FastAPI · PostgreSQL · PostGIS · Redis · Docker · CI/CD",
         "tasks": [
             "Architected the full Flutter mobile application with offline Hive caching.",
             "Engineered the FastAPI modular monolith backend with 75 automated tests.",
             "Developed the pure Python multi-day TOPTW itinerary optimization solver.",
             "Maintains VPS infrastructure, Caddy HTTPS reverse proxy, and GitHub Actions."
         ]},
        {"name": "Ehtisham Haider", "role": "Admin Panel Lead", "status": "LIVE IN PRODUCTION", "status_color": SUCCESS_GREEN,
         "tools": "Next.js 15 · TypeScript · Tailwind CSS · Server Actions · Leaflet · PostGIS",
         "tasks": [
             "Engineered the responsive Next.js 15 administrative console.",
             "Built the core Verification Queue for ML candidates with satellite imagery overlay.",
             "Implemented the point & road corridor Hazard Dispatch alert system.",
             "Developed role-based access control, moderator workflows, and audit logging."
         ]},
        {"name": "Ali Akbar", "role": "AI / ML Research Lead", "status": "PIPELINE BUILT & TESTED", "status_color": MARIGOLD,
         "tools": "PyTorch · Hugging Face · XLM-RoBERTa · LightGBM · ONNX Runtime · Kaggle",
         "tasks": [
             "Engineered the social ingestion tooling and Roman-Urdu normalization pipeline.",
             "Designed architectures for models M1 (NER), M2 (Classifier), and M3 (Credibility).",
             "Structured the Label Studio annotation environment and Cohen's kappa QA.",
             "Leads model evaluation, ablation studies, and research paper experiments."
         ]}
    ]
    
    card_w = Inches(3.7)
    card_h = Inches(4.5)
    for idx, tm in enumerate(team_members):
        tx = Inches(0.8) + (idx * Inches(4.0))
        card = builder.add_card(s10, tx, Inches(1.8), card_w, card_h, bg_color=WHITE, border_color=BORDER_COLOR)
        
        # Status Badge
        builder.add_badge(s10, tx + Inches(0.15), Inches(2.0), Inches(2.2), Inches(0.28),
                          tm["status"], bg_color=MIST, text_color=tm["status_color"])
        
        tb = s10.shapes.add_textbox(tx + Inches(0.15), Inches(2.35), card_w - Inches(0.3), card_h - Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = tm["name"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        p_role = tf.add_paragraph()
        p_role.text = tm["role"]
        p_role.font.name = FONT_BODY
        p_role.font.size = Pt(10)
        p_role.font.bold = True
        p_role.font.color.rgb = MARIGOLD
        
        p_tools = tf.add_paragraph()
        p_tools.text = f"Stack: {tm['tools']}"
        p_tools.font.name = FONT_BODY
        p_tools.font.size = Pt(8.5)
        p_tools.font.color.rgb = MUTED
        
        tf.add_paragraph() # spacer
        
        for t in tm["tasks"]:
            pt = tf.add_paragraph()
            pt.text = f"• {t}"
            pt.font.name = FONT_BODY
            pt.font.size = Pt(8.8)
            pt.font.color.rgb = INK

    # Bottom workflow connector banner
    flow_bar = builder.add_card(s10, Inches(0.8), Inches(6.4), Inches(11.733), Inches(0.45), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    ftb = s10.shapes.add_textbox(Inches(1.0), Inches(6.45), Inches(11.3), Inches(0.35))
    ftf = ftb.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fp.text = "CROSS-SYSTEM COLLABORATION: ML Pipeline discovers candidates → Admin Panel verifies pins → FastAPI Backend & Mobile App serve verified spots to travelers."
    fp.font.name = FONT_BODY
    fp.font.size = Pt(8.5)
    fp.font.bold = True
    fp.font.color.rgb = WHITE

    builder.add_footer(s10, 10, total_slides)
    builder.set_notes(s10, "All Team Members",
        "Our team structure reflects strict engineering accountability. Hassaan owns the complete client mobile application, the FastAPI backend services, spatial database schemas, and DevOps pipelines. Ehtisham leads the Next.js administrative dashboard, focusing on the critical verification queue, spatial satellite cross-validation, and real-time hazard publication. Ali owns the machine learning pipeline from raw Roman-Urdu ingestion to multi-task transformer training on Kaggle GPUs and ONNX deployment. This separation ensures that every subsystem has a dedicated owner while integrating smoothly across shared API contracts.")

    # ==========================================================================
    # SLIDE 11: System Architecture Diagram
    # ==========================================================================
    s11 = builder.create_slide()
    builder.add_header(s11, "End-to-End System Architecture", category="SYSTEM ARCHITECTURE",
                       subtitle="Decoupled, modular architecture connecting mobile clients, administrative moderation, and ML.")
    
    # Diagram constructed using real editable shapes and arrows
    # Tier 1: Clients (Left)
    c_flutter = builder.add_flow_node(s11, Inches(0.8), Inches(1.8), Inches(2.3), Inches(1.3),
                                      "Flutter Mobile App\n(iOS & Android)", "Riverpod · Hive Cache · Maps",
                                      bg_color=WHITE, border_color=MID_GREEN)
    c_admin = builder.add_flow_node(s11, Inches(0.8), Inches(3.6), Inches(2.3), Inches(1.3),
                                    "Next.js 15 Admin Console\n(Moderation)", "Server Actions · Leaflet · Auth",
                                    bg_color=WHITE, border_color=MID_GREEN)

    # Arrows to Backend
    builder.add_arrow(s11, Inches(3.2), Inches(2.3), Inches(0.6), Inches(0.3), color=MID_GREEN)
    builder.add_arrow(s11, Inches(3.2), Inches(4.1), Inches(0.6), Inches(0.3), color=MID_GREEN)

    # Tier 2: FastAPI Monolith (Center)
    api_box = builder.add_card(s11, Inches(3.9), Inches(1.8), Inches(4.3), Inches(4.8), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    atb = s11.shapes.add_textbox(Inches(4.1), Inches(1.95), Inches(3.9), Inches(4.5))
    atf = atb.text_frame
    atf.word_wrap = True
    atf.margin_left = atf.margin_top = atf.margin_right = atf.margin_bottom = 0
    
    ap0 = atf.paragraphs[0]
    ap0.text = "FastAPI Modular Monolith (Port 8000)"
    ap0.font.name = FONT_HEADING
    ap0.font.size = Pt(13)
    ap0.font.bold = True
    ap0.font.color.rgb = MARIGOLD
    
    api_modules = [
        "Core: Settings, JWT Rotation, Rate Limiting, Logging",
        "Trip Optimizer Engine: Multi-Day TOPTW Solver",
        "ML Inference Adapters: ONNX int8 M1–M5 Runtime",
        "Places & Regions: PostGIS Spatial Queries",
        "Verification Queue: Moderation State Machine",
        "Hazard Engine: 300m Spatial Auto-Eviction",
        "Offline Bundler: SQLite/JSON Sync Packages",
        "Audit Log: Immutable Administrative Records"
    ]
    for m in api_modules:
        apm = atf.add_paragraph()
        apm.text = f"• {m}"
        apm.font.name = FONT_BODY
        apm.font.size = Pt(8.5)
        apm.font.color.rgb = WHITE

    # Arrows to Storage & ML
    builder.add_arrow(s11, Inches(8.3), Inches(2.6), Inches(0.6), Inches(0.3), color=MID_GREEN)
    builder.add_arrow(s11, Inches(8.3), Inches(4.5), Inches(0.6), Inches(0.3), color=MID_GREEN)

    # Tier 3: Storage & External (Right Top)
    s_db = builder.add_flow_node(s11, Inches(9.0), Inches(1.8), Inches(3.533), Inches(1.5),
                                 "Spatial Database & Routing Engine",
                                 "PostgreSQL 16 + PostGIS (Spatial Geometry)\nRedis 7 (Sessions, Cache, Rate Limits)\nSelf-Hosted OSRM (Mountain Network)",
                                 bg_color=WHITE, border_color=PRIMARY)

    # Tier 4: Offline ML Pipeline (Right Bottom)
    s_ml = builder.add_flow_node(s11, Inches(9.0), Inches(3.6), Inches(3.533), Inches(1.5),
                                 "Asynchronous ML Pipeline",
                                 "Social Ingestion (YouTube/IG/TikTok) → Normalizer\nM1 NER → M2 Classifier → Resolver → HDBSCAN\nM3 Credibility Scoring → Admin Review Queue",
                                 bg_color=MIST, border_color=MARIGOLD, title_color=PRIMARY)

    # Bottom Infrastructure pill
    infra_pill = builder.add_card(s11, Inches(0.8), Inches(5.4), Inches(2.8), Inches(1.2), bg_color=MIST, border_color=BORDER_COLOR)
    itb = s11.shapes.add_textbox(Inches(0.9), Inches(5.5), Inches(2.6), Inches(1.0))
    itf = itb.text_frame
    itf.margin_left = itf.margin_top = itf.margin_right = itf.margin_bottom = 0
    ip = itf.paragraphs[0]
    ip.text = "Production Infrastructure:"
    ip.font.name = FONT_HEADING
    ip.font.size = Pt(9.5)
    ip.font.bold = True
    ip.font.color.rgb = PRIMARY
    ip2 = itf.add_paragraph()
    ip2.text = "VPS (92.5.11.155) · Docker Compose · Caddy HTTPS · GitHub Actions CI"
    ip2.font.name = FONT_BODY
    ip2.font.size = Pt(8.5)
    ip2.font.color.rgb = INK

    builder.add_footer(s11, 11, total_slides)
    builder.set_notes(s11, "Hassaan Khalid",
        "Our system architecture is designed as a high-performance modular monolith. On the client side, our Flutter mobile app communicates over HTTPS via secure JWT tokens, caching data locally in Hive. Our Next.js 15 administrative console uses server actions and talks directly to the same API. The FastAPI core coordinates the pure Python TOPTW trip optimizer, PostGIS spatial queries, and our ONNX machine learning inference adapters. State and spatial relationships are stored in PostgreSQL 16 with PostGIS extensions, while high-frequency data and caching use Redis. In the background, our asynchronous ML ingestion pipeline continuously processes code-mixed social posts, funneling candidates directly into the moderation queue.")

    # ==========================================================================
    # SLIDE 12: Modern Production Tech Stack
    # ==========================================================================
    s12 = builder.create_slide()
    builder.add_header(s12, "Modern Production Tech Stack", category="TECHNOLOGY SELECTION",
                       subtitle="Production-grade, type-safe technologies chosen for speed, offline reliability, and low cost.")
    
    stacks = [
        {"cat": "MOBILE CLIENT", "lead": "Flutter 3.x", "accent": PRIMARY,
         "items": [
             "Dart & Flutter (iOS / Android cross-platform)",
             "Riverpod 2.x for clean reactive state management",
             "go_router for deep-linkable declarative routing",
             "Hive NoSQL for fast offline-first caching",
             "flutter_map with cached OpenStreetMap vector tiles"
         ]},
        {"cat": "BACKEND API", "lead": "FastAPI Monolith", "accent": MID_GREEN,
         "items": [
             "FastAPI (Python 3.11+, asynchronous ASGI)",
             "SQLAlchemy 2.0 with asyncpg connection pooling",
             "PostgreSQL 16 with PostGIS spatial extensions",
             "Redis 7 for rate limiting & cache invalidation",
             "Alembic for versioned zero-downtime DB migrations"
         ]},
        {"cat": "ADMIN PORTAL", "lead": "Next.js 15", "accent": MARIGOLD,
         "items": [
             "Next.js 15 App Router & React Server Components",
             "TypeScript strict typing across all interfaces",
             "Tailwind CSS for responsive dashboard UI",
             "Leaflet & OpenStreetMap for satellite verification",
             "httpOnly secure cookie authentication"
         ]},
        {"cat": "AI / ML STACK", "lead": "PyTorch + ONNX", "accent": DARK_GREEN,
         "items": [
             "PyTorch 2.x & Hugging Face Transformers",
             "XLM-RoBERTa multilingual encoder backbone",
             "LightGBM for fast tabular & ranking models",
             "ONNX Runtime int8 CPU inference in production",
             "Label Studio with active learning pre-annotation"
         ]}
    ]
    
    col_w = Inches(2.75)
    for idx, st in enumerate(stacks):
        sx = Inches(0.8) + (idx * Inches(2.98))
        card = builder.add_card(s12, sx, Inches(1.8), col_w, Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
        
        strip = s12.shapes.add_shape(MSO_SHAPE.RECTANGLE, sx, Inches(1.8), col_w, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = st["accent"]
        strip.line.fill.background()
        
        builder.add_badge(s12, sx + Inches(0.15), Inches(2.05), Inches(2.2), Inches(0.28),
                          st["cat"], bg_color=MIST, text_color=PRIMARY)
        
        tb = s12.shapes.add_textbox(sx + Inches(0.15), Inches(2.45), col_w - Inches(0.3), Inches(4.0))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = st["lead"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        tf.add_paragraph()
        for item in st["items"]:
            pi = tf.add_paragraph()
            pi.text = f"• {item}"
            pi.font.name = FONT_BODY
            pi.font.size = Pt(9)
            pi.font.color.rgb = INK

    builder.add_footer(s12, 12, total_slides)
    builder.set_notes(s12, "Hassaan Khalid",
        "Every single library and framework across our stack was selected to satisfy our four non-negotiable architectural requirements: offline resiliency, spatial precision, low running cost, and rapid execution. Flutter allows us to ship a single unified codebase with native performance and offline storage on both iOS and Android. FastAPI gives us high-throughput async endpoints and automatic OpenAPI documentation. PostgreSQL with PostGIS provides industrial spatial queries for calculating bounding boxes, nearby radar, and corridor hazards. And for AI, exporting our models to ONNX int8 format allows our production VPS to run sub-50-millisecond inference on commodity CPUs without expensive cloud GPU instances.")

    # ==========================================================================
    # SLIDE 13: Section Divider: Mobile App Experience
    # ==========================================================================
    builder.create_section_divider(
        slide_num=13,
        title="Mobile Application Experience",
        subtitle="Flutter-powered, offline-first traveler interface engineered for rugged mountain environments.",
        presenter_name="Hassaan Khalid",
        presenter_role="Mobile & Backend Engineering Lead",
        key_takeaways=[
            "11 dedicated functional screen groups with complete interactive flows.",
            "Offline-first Hive caching with vector tile pre-download for zero-signal operation.",
            "Single-tap stability-preserving itinerary re-routing with version rollback.",
            "Geofenced check-in system requiring 500-meter physical proximity."
        ],
        total_slides=total_slides
    )
    builder.set_notes(builder.prs.slides[-1], "Hassaan Khalid",
        "Respected panel, I will now guide you through the mobile application experience of Unmapped. As the mobile lead, my primary design mandate was building an application that feels like a premium consumer product while surviving the harsh real-world conditions of northern Pakistan. We have engineered eleven distinct screen groups covering onboarding, map discovery, dynamic planning, single-tap re-routing, community submissions, and safety. Every screen has placeholder mockups ready for real screenshots, and all state is powered by our production backend.")

    # ==========================================================================
    # SLIDES 14–24: Mobile Screen Slides (11 Slides)
    # ==========================================================================
    mobile_slides_data = [
        {
            "num": 14, "title": "Splash & Personalized Onboarding", "cat": "MOBILE SCREEN 01",
            "screen": "Splash & Onboarding UI",
            "caption": "Brand intro over mountain silhouette and travel style profiler.",
            "desc": "Initial application launch and user travel preference profiling.",
            "callouts": [
                {"title": "Scenic Brand Intro", "desc": "Immersive mountain aesthetic setting a premium travel tone."},
                {"title": "Pace & Style Profiling", "desc": "Captures travel pace (relaxed vs packed) and cultural interests."},
                {"title": "Offline Seed Loading", "desc": "Pre-populates basic region data into Hive cache on first launch."}
            ]
        },
        {
            "num": 15, "title": "Authentication & Secure Access", "cat": "MOBILE SCREEN 02",
            "screen": "Sign In & Security UI",
            "caption": "Email/password, 'Continue with Google', and JWT refresh rotation.",
            "desc": "Seamless, secure onboarding supporting anonymous guest mode.",
            "callouts": [
                {"title": "Google One-Tap Sign In", "desc": "Instant OAuth onboarding with secure user token exchange."},
                {"title": "JWT Rotation Security", "desc": "Short-lived access tokens with automatic refresh token rotation."},
                {"title": "Guest Mode Access", "desc": "Full offline discovery enabled without mandatory immediate sign-in."}
            ]
        },
        {
            "num": 16, "title": "Home Feed & Valley Discovery", "cat": "MOBILE SCREEN 03",
            "screen": "Home Dashboard UI",
            "caption": "Hero mountain banner, hidden spot cards, and valley selector.",
            "desc": "Central traveler hub with dynamic recommendations and valley filters.",
            "callouts": [
                {"title": "Featured Hidden Gems", "desc": "Curated carousel of verified unmapped spots with marigold badges."},
                {"title": "MVP Region Switcher", "desc": "Instant switching between Swat/Malam Jabba and Murree/Galiyat."},
                {"title": "Raised 'Plan' Nav Action", "desc": "Central animated action button directly launching trip builder."}
            ]
        },
        {
            "num": 17, "title": "Explore Map & Hidden-Spot Radar", "cat": "MOBILE SCREEN 04",
            "screen": "Interactive Map UI",
            "caption": "Interactive map with marigold pins for verified hidden spots.",
            "desc": "High-performance vector map with clustering and proximity radar.",
            "callouts": [
                {"title": "Marigold Spot Pins", "desc": "Visually distinguishes verified unmapped spots from standard POIs."},
                {"title": "Nearby Radar Query", "desc": "PostGIS spatial ST_DWithin query returning spots within 10 km."},
                {"title": "Offline Vector Layer", "desc": "Cached map tiles allow full pan and zoom without cellular data."}
            ]
        },
        {
            "num": 18, "title": "Place Detail & Geofenced Check-In", "cat": "MOBILE SCREEN 05",
            "screen": "Place Detail & Check-In UI",
            "caption": "Full photo, safety tier, best season, and 500m verified check-in.",
            "desc": "Comprehensive spot dossier with terrain and seasonal guidance.",
            "callouts": [
                {"title": "Safety Tier (A/B/C)", "desc": "Clear indicators if 4x4 jeep or hiking guide is mandatory."},
                {"title": "Season Gating Badge", "desc": "Warns if spot is inaccessible due to winter snow or monsoon."},
                {"title": "500m Geofenced Check-In", "desc": "Requires physical GPS proximity within 500m to submit check-in."}
            ]
        },
        {
            "num": 19, "title": "Mountain Trip Planning Wizard", "cat": "MOBILE SCREEN 06",
            "screen": "Plan a Trip Wizard UI",
            "caption": "Start point, destination, days, pace, and PKR budget input.",
            "desc": "Intuitive 3-step trip parameter builder feeding the TOPTW solver.",
            "callouts": [
                {"title": "Region & Day Counter", "desc": "Selects travel duration (1–5 days) and base departure town."},
                {"title": "Pace & Budget Controls", "desc": "Pace slider (relaxed vs packed) and budget constraints in PKR."},
                {"title": "Solver Loading State", "desc": "Smooth animation while TOPTW optimizer executes in 0.05s."}
            ]
        },
        {
            "num": 20, "title": "Hero Itinerary: Day Routes & Stop Cards", "cat": "MOBILE SCREEN 07",
            "screen": "Hero Itinerary View UI",
            "caption": "Map with daily polyline, day chips, stop cards, and arrival times.",
            "desc": "The primary traveler screen showing realistic mountain schedules.",
            "callouts": [
                {"title": "Timeline Stop Cards", "desc": "Shows arrival, visit duration, and departure times per spot."},
                {"title": "Leg Travel Calculation", "desc": "Corrected mountain driving times powered by Model M4."},
                {"title": "Daylight Safety Warning", "desc": "Flags daily return before sunset to prevent night mountain driving."}
            ]
        },
        {
            "num": 21, "title": "Single-Tap Re-Route & Version History", "cat": "MOBILE SCREEN 08",
            "screen": "Re-Route Bottom Sheet UI",
            "caption": "Keep/lock/exclude places, dynamic replan, and version rollback.",
            "desc": "One-tap schedule adaptation preserving traveler favorites.",
            "callouts": [
                {"title": "Lock / Exclude Chips", "desc": "Pin favorite spots while asking solver to swap unwanted stops."},
                {"title": "Route Stability Lock", "desc": "Optimizer preserves previous sequence avoiding jarring changes."},
                {"title": "Version History Restore", "desc": "Instantly switch back to earlier itinerary versions anytime."}
            ]
        },
        {
            "num": 22, "title": "My Trips & Airplane-Mode Offline Vault", "cat": "MOBILE SCREEN 09",
            "screen": "Offline Trips & Vault UI",
            "caption": "Trip list, download offline bundle, and airplane-mode verification.",
            "desc": "Robust offline persistence guaranteeing safety in signal dead zones.",
            "callouts": [
                {"title": "1-Tap Bundle Download", "desc": "Packages itinerary, place details, and map tiles into local Hive."},
                {"title": "Airplane Mode Tested", "desc": "Full route navigation functions flawlessly without SIM signal."},
                {"title": "Offline Sync Queue", "desc": "Queues reviews and check-ins to sync automatically when back online."}
            ]
        },
        {
            "num": 23, "title": "Community Submissions & Spot Reviews", "cat": "MOBILE SCREEN 10",
            "screen": "Submit Spot & Reviews UI",
            "caption": "User submission flow feeding the administrative verification queue.",
            "desc": "Empowering travelers and local guides to submit unmapped spots.",
            "callouts": [
                {"title": "Guided Spot Submission", "desc": "Captures GPS coordinates, anchor towns, route hints, and photos."},
                {"title": "Moderation Feed Link", "desc": "Submissions feed directly into the admin verification pipeline."},
                {"title": "Verified Visit Reviews", "desc": "Reviews weighted higher if author completed 500m check-in."}
            ]
        },
        {
            "num": 24, "title": "Safety Center, Live Hazards & Emergency Hub", "cat": "MOBILE SCREEN 11",
            "screen": "Emergency & Hazard UI",
            "caption": "1122, police, NHMP emergency dialer, and live hazard alert feeds.",
            "desc": "Dedicated traveler safety console honoring lessons from Murree 2022.",
            "callouts": [
                {"title": "1-Tap Emergency Dialer", "desc": "Direct emergency calls to Rescue 1122, Motorway NHMP, and Police."},
                {"title": "300m Hazard Eviction", "desc": "Active landslides or snow closures auto-remove spots from trips."},
                {"title": "Offline Safety Protocol", "desc": "Emergency advice and first-aid guides accessible fully offline."}
            ]
        }
    ]
    
    for mdata in mobile_slides_data:
        s = builder.create_slide()
        builder.add_header(s, mdata["title"], category=mdata["cat"], subtitle=mdata["desc"])
        
        # Phone mockup left-center
        builder.add_phone_mockup(s, Inches(1.5), Inches(1.8), Inches(2.3), Inches(4.7),
                                 mdata["screen"], caption=mdata["caption"], callouts=mdata["callouts"])
        
        # Right Explanation Card
        rc = builder.add_card(s, Inches(7.5), Inches(1.8), Inches(5.033), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
        rtb = s.shapes.add_textbox(Inches(7.8), Inches(2.0), Inches(4.4), Inches(4.3))
        rtf = rtb.text_frame
        rtf.word_wrap = True
        rtf.margin_left = rtf.margin_top = rtf.margin_right = rtf.margin_bottom = 0
        
        rp0 = rtf.paragraphs[0]
        rp0.text = "UX Architecture & Implementation"
        rp0.font.name = FONT_HEADING
        rp0.font.size = Pt(13)
        rp0.font.bold = True
        rp0.font.color.rgb = PRIMARY
        
        bullet_list = [
            f"Purpose: {mdata['caption']}",
            f"State Management: Riverpod controller with immutable state models.",
            f"Offline Behavior: Cached in local Hive box; instantly available on device startup.",
            f"Backend Binding: Backed by live FastAPI endpoints on production VPS.",
            f"Verification: Covered under 31 automated Flutter widget and unit tests."
        ]
        for b in bullet_list:
            rpb = rtf.add_paragraph()
            rpb.text = f"• {b}"
            rpb.font.name = FONT_BODY
            rpb.font.size = Pt(9.5)
            rpb.font.color.rgb = INK
            
        builder.add_footer(s, mdata["num"], total_slides)
        builder.set_notes(s, "Hassaan Khalid",
            f"This slide showcases {mdata['title']}. In our architecture, this screen is an active Flutter presentation module supported by Riverpod state providers and offline Hive storage. We have incorporated explicit UX affordances: {mdata['callouts'][0]['title']} ensures clear interaction, {mdata['callouts'][1]['title']} enforces domain rules, and {mdata['callouts'][2]['title']} guarantees operational stability even in zero-connectivity mountain valleys. The placeholder frame shown on the left is engineered to be dropped in with our live application screenshots during final defense.")

    # ==========================================================================
    # SLIDE 25: Section Divider: Admin Panel & Spatial Moderation
    # ==========================================================================
    builder.create_section_divider(
        slide_num=25,
        title="Admin Panel & Spatial Moderation",
        subtitle="Next.js 15 administrative console for candidate verification, hazard dispatch, and governance.",
        presenter_name="Ehtisham Haider",
        presenter_role="Admin Panel & Spatial Verification Lead",
        key_takeaways=[
            "Human-in-the-loop verification queue for ML-extracted and user-submitted candidates.",
            "Spatial satellite cross-validation ensuring pins are verified within 200 meters.",
            "Point and road-corridor hazard publishing engine with automatic expiration.",
            "Immutable audit log maintaining a non-repudiable history of every moderation decision."
        ],
        total_slides=total_slides
    )
    builder.set_notes(builder.prs.slides[-1], "Ehtisham Haider",
        "Respected supervisor, I am Ehtisham Haider, and I will walk you through the administrative portal of Unmapped. While AI algorithms can discover hidden spot candidates from social media, automated systems cannot be blindly trusted with traveler safety. The admin panel is our human-in-the-loop verification headquarters. It is built on Next.js 15 with server actions, hosted live on our production server. Through this portal, human moderators verify coordinates against satellite imagery, assign safety tiers, publish live road hazard alerts, and maintain an immutable audit trail.")

    # ==========================================================================
    # SLIDES 26–29: Admin Screen Slides (4 Slides)
    # ==========================================================================
    # Slide 26: Admin 1 - Executive Dashboard
    s26 = builder.create_slide()
    builder.add_header(s26, "Executive Dashboard & 30-Day Tourism Analytics", category="ADMIN CONSOLE 01",
                       subtitle="Real-time KPI monitoring, regional traffic breakdown, and commercial booking analytics.")
    
    # Laptop mockup left
    builder.add_laptop_mockup(s26, Inches(0.8), Inches(1.8), Inches(5.8), Inches(3.6),
                              "Admin Executive Dashboard",
                              caption="Next.js 15 Live Dashboard: unmapped-admin.92-5-11-155.sslip.io",
                              callouts=[
                                  {"title": "KPI Metric Cards", "desc": "Tracks total verified places, pending queue count, and active hazard alerts."},
                                  {"title": "30-Day Region Filter", "desc": "Analyzes trip generation volume across Swat and Murree/Galiyat."},
                                  {"title": "Commercial Activity", "desc": "Monitors guide bookings and jeep dispatch with CSV/Print export."}
                              ])
    
    # Right Data Breakdown
    r26 = builder.add_card(s26, Inches(7.0), Inches(1.8), Inches(5.533), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
    tb26 = s26.shapes.add_textbox(Inches(7.3), Inches(2.0), Inches(4.9), Inches(4.3))
    tf26 = tb26.text_frame
    tf26.word_wrap = True
    tf26.margin_left = tf26.margin_top = tf26.margin_right = tf26.margin_bottom = 0
    
    p = tf26.paragraphs[0]
    p.text = "Operational Analytics Architecture"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    admin_bullets = [
        "Server-Side Rendering: Next.js 15 React Server Components deliver sub-second initial dashboard render.",
        "Role-Gated Security: Access restricted strictly to roles 'moderator' and 'admin' via httpOnly JWT cookies.",
        "Regional Filtering: Dynamic switching between Swat / Malam Jabba, Murree / Galiyat, or national aggregate views.",
        "Pending Queue Pulse: Real-time counter of unverified social media candidates awaiting human review.",
        "Activity Log Stream: Live feed of check-ins, spot submissions, and hazard advisories across the platform."
    ]
    for b in admin_bullets:
        pb = tf26.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = INK

    builder.add_footer(s26, 26, total_slides)
    builder.set_notes(s26, "Ehtisham Haider",
        "Slide 26 displays our executive administrative dashboard. Accessible securely at our live production subdomain, this interface gives system administrators and regional tourism officers complete operational visibility. High-level KPI cards track total verified spots, the backlog in the moderation queue, active hazards, and travel generation volume. Admins can filter analytics across our two MVP regions—Swat and Murree—to examine seasonal trends and guide inquiries. Everything is rendered using Next.js 15 server components to ensure zero client-side credential exposure.")

    # Slide 27: Admin 2 - Verification Queue
    s27 = builder.create_slide()
    builder.add_header(s27, "Verification Queue: Core Moderation Engine", category="ADMIN CONSOLE 02",
                       subtitle="The critical human-in-the-loop gateway: reviewing ML candidates before public display.")
    
    builder.add_laptop_mockup(s27, Inches(0.8), Inches(1.8), Inches(5.8), Inches(3.6),
                              "Verification Queue Interface",
                              caption="Candidate spot review with credibility score and source snippets.",
                              callouts=[
                                  {"title": "Credibility Ranking", "desc": "Candidates ranked by Model M3 calibrated probability score."},
                                  {"title": "Source Snippet View", "desc": "Displays original code-mixed social posts and video timestamps."},
                                  {"title": "Action Triggers", "desc": "Single-click Approve (with metadata edit), Reject, or Merge duplicates."}
                              ])
    
    r27 = builder.add_card(s27, Inches(7.0), Inches(1.8), Inches(5.533), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
    tb27 = s27.shapes.add_textbox(Inches(7.3), Inches(2.0), Inches(4.9), Inches(4.3))
    tf27 = tb27.text_frame
    tf27.word_wrap = True
    tf27.margin_left = tf27.margin_top = tf27.margin_right = tf27.margin_bottom = 0
    
    p = tf27.paragraphs[0]
    p.text = "Human-in-the-Loop Verification Pipeline"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    q_bullets = [
        "Unverified Isolation: No spot discovered by AI is ever shown to mobile users until explicitly verified here.",
        "Monotonic Credibility Sort: Candidates with high independent author counts and agreement surface first.",
        "Source Transparency: Moderators inspect the raw Urdu text snippet and extracted anchor town reference.",
        "Metadata Refinement: Moderator verifies and edits place name, category, safety tier (A/B/C), and seasonal months.",
        "Duplicate Merge: Easily combines multiple mentions of the same natural landmark into a single master spot ID."
    ]
    for b in q_bullets:
        pb = tf27.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = INK

    builder.add_footer(s27, 27, total_slides)
    builder.set_notes(s27, "Ehtisham Haider",
        "The Verification Queue shown on Slide 27 is the most critical operational screen in the entire Unmapped platform. Here is where artificial intelligence hands off to human governance. Candidates discovered by Model M1 and M2 do not go straight to the mobile app; they land in this queue, ranked by Model M3's credibility score. The moderator inspects the original social media snippet, checks the anchor town reference, and clicks a satellite map link to verify accessibility. If valid, the moderator assigns a safety tier and seasonal validity before hitting Approve. If fake, promotional, or hazardous, it is rejected with a mandatory logged reason.")

    # Slide 28: Admin 3 - Moderation Workflow & Approval Checklist
    s28 = builder.create_slide()
    builder.add_header(s28, "Moderation Workflow & 5-Point Approval Checklist", category="ADMIN GOVERNANCE",
                       subtitle="Formal state machine and mandatory verification standards for northern Pakistan spots.")
    
    # State Machine Diagram (Top)
    n_new = builder.add_flow_node(s28, Inches(0.8), Inches(1.8), Inches(2.2), Inches(0.9), "New Candidate", "ML / User Submission", bg_color=MIST, border_color=PRIMARY)
    builder.add_arrow(s28, Inches(3.1), Inches(2.1), Inches(0.5), Inches(0.25), color=MID_GREEN)
    
    n_rev = builder.add_flow_node(s28, Inches(3.7), Inches(1.8), Inches(2.4), Inches(0.9), "Moderation Review", "Checklist Validation", bg_color=WHITE, border_color=MARIGOLD)
    builder.add_arrow(s28, Inches(6.2), Inches(2.1), Inches(0.5), Inches(0.25), color=MID_GREEN)
    
    n_app = builder.add_flow_node(s28, Inches(6.8), Inches(1.8), Inches(2.5), Inches(0.9), "APPROVED\n(Verified Place)", "Available to Travelers", bg_color=MIST, border_color=SUCCESS_GREEN, title_color=SUCCESS_GREEN)
    
    # Branch arrows down
    builder.add_down_arrow(s28, Inches(4.7), Inches(2.8), Inches(0.25), Inches(0.4), color=MID_GREEN)
    n_rej = builder.add_flow_node(s28, Inches(3.7), Inches(3.3), Inches(2.4), Inches(0.8), "REJECTED\n(Reason Logged)", "Spam / Hazardous", bg_color=WHITE, border_color=DANGER_RED, title_color=DANGER_RED)
    
    builder.add_arrow(s28, Inches(6.2), Inches(3.6), Inches(0.5), Inches(0.25), color=MID_GREEN)
    n_mer = builder.add_flow_node(s28, Inches(6.8), Inches(3.3), Inches(2.5), Inches(0.8), "MERGED\n(Duplicate ID)", "Points to Master Spot", bg_color=WHITE, border_color=MUTED, title_color=PRIMARY)

    # 5-Point Approval Checklist Card (Bottom)
    c_check = builder.add_card(s28, Inches(0.8), Inches(4.4), Inches(11.733), Inches(2.4), bg_color=WHITE, border_color=MID_GREEN)
    ctb = s28.shapes.add_textbox(Inches(1.1), Inches(4.55), Inches(11.1), Inches(2.1))
    ctf = ctb.text_frame
    ctf.word_wrap = True
    ctf.margin_left = ctf.margin_top = ctf.margin_right = ctf.margin_bottom = 0
    
    p = ctf.paragraphs[0]
    p.text = "The Mandatory 5-Point Moderation Checklist (Non-Negotiable):"
    p.font.name = FONT_HEADING
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    checklist = [
        ("Criterion 1: Dual Source Confirmation", "Candidate must have at least 2 independent online sources OR 1 physical confirmation by a local guide/field trip."),
        ("Criterion 2: Spatial Satellite Pinpoint", "Pin must be verified within 200 meters against high-resolution satellite imagery (clearing, trail, ridge)."),
        ("Criterion 3: Assigned Safety Tier", "Must have a defined Safety Tier: Tier A (Family/Car), Tier B (Sturdy 4x4), or Tier C (Trek/Guide required)."),
        ("Criterion 4: Season Inaccessibility Gating", "Must specify valid operating months (e.g., May–October) to prevent winter snow entrapment."),
        ("Criterion 5: Land Rights & Restrictions", "Must verify the candidate spot is NOT on private farmland, military restricted zones, or hazardous terrain.")
    ]
    for title, desc in checklist:
        pc = ctf.add_paragraph()
        pc.text = f"✓ {title}: {desc}"
        pc.font.name = FONT_BODY
        pc.font.size = Pt(9)
        pc.font.color.rgb = INK

    builder.add_footer(s28, 28, total_slides)
    builder.set_notes(s28, "Ehtisham Haider",
        "Slide 28 formalizes our moderation workflow as an enforceable state machine governed by a strict 5-point checklist. When a new candidate enters from our ML pipeline or a user submission, it transitions to 'Under Review'. An administrator cannot approve a spot without certifying all five criteria: at least two independent sources, spatial confirmation within 200 meters on satellite imagery, an explicit safety tier assignment, seasonal operating months, and a legal check ensuring the spot is not on restricted or private military land. This rigorous protocol guarantees that our app never misleads a family into a dangerous mountain dead-end.")

    # Slide 29: Admin 4 - Places Directory, Hazard Dispatch & Audit Log
    s29 = builder.create_slide()
    builder.add_header(s29, "Places Directory, Hazard Dispatch & Audit Log", category="ADMIN CONSOLE 03",
                       subtitle="Real-time incident management, spatial hazard dispatch, and immutable security auditing.")
    
    builder.add_laptop_mockup(s29, Inches(0.8), Inches(1.8), Inches(5.8), Inches(3.6),
                              "Hazard Dispatch & Audit View",
                              caption="Interactive hazard publisher with corridor polygon broadcast.",
                              callouts=[
                                  {"title": "Hazard Radius Publisher", "desc": "Publishes point or road-corridor alerts (landslide, snow, flood, blockage)."},
                                  {"title": "Automated Expiration", "desc": "Advisories feature enforced TTL expiration preventing stale warnings."},
                                  {"title": "Immutable Audit Trail", "desc": "Logs timestamp, IP address, admin user ID, and action diff."}
                              ])
    
    r29 = builder.add_card(s29, Inches(7.0), Inches(1.8), Inches(5.533), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
    tb29 = s29.shapes.add_textbox(Inches(7.3), Inches(2.0), Inches(4.9), Inches(4.3))
    tf29 = tb29.text_frame
    tf29.word_wrap = True
    tf29.margin_left = tf29.margin_top = tf29.margin_right = tf29.margin_bottom = 0
    
    p = tf29.paragraphs[0]
    p.text = "Spatial Safety & Compliance Systems"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    h_bullets = [
        "Live Hazard Broadcasting: Admins can instantly broadcast road blockages, land-sliding warnings, or snow closures.",
        "Spatial Intersect Queries: The backend uses PostGIS ST_DWithin to identify all planned trips passing within 300m of a hazard.",
        "Automatic Trip Re-routing: Blocked spots are automatically evicted from active user itineraries with an alert banner.",
        "Places Catalog Master: Central repository of all 27+ seed places with edit capabilities and credibility badges.",
        "Non-Repudiation Audit Log: Every status change, hazard edit, or user role alteration is immutably logged for security compliance."
    ]
    for b in h_bullets:
        pb = tf29.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = INK

    builder.add_footer(s29, 29, total_slides)
    builder.set_notes(s29, "Ehtisham Haider",
        "Slide 29 details our spatial hazard management and audit compliance subsystems. The Hazard Dispatch tool allows administrators to publish geofenced alerts—such as an active landslide near Kalam or heavy snowfall on the Murree expressway—with an automatic expiry time. When published, the backend runs a spatial intersection query: any traveler whose itinerary passes within 300 meters of the incident is notified, and the spot is immediately evicted from their itinerary. Finally, our audit log records every moderator action with timestamps and user IDs, ensuring complete accountability across the system.")

    # ==========================================================================
    # SLIDE 30: Section Divider: Artificial Intelligence & Machine Learning
    # ==========================================================================
    builder.create_section_divider(
        slide_num=30,
        title="Artificial Intelligence & Machine Learning",
        subtitle="5 self-trained ML models, code-mixed Roman-Urdu corpus, Kaggle MLOps, and rigorous experiments.",
        presenter_name="Ali Akbar",
        presenter_role="AI & Machine Learning Research Lead",
        key_takeaways=[
            "Full training stack built for 5 specialized models (M1, M2, M3, M3b, M4, M5).",
            "Ethical ingestion pipeline targeting 5,000 code-mixed social media posts.",
            "Rigorous MLOps workflow: Kaggle GPU training → Model Registry → ONNX int8 export.",
            "Formal experimental framework with 9 benchmark experiments (E1–E9) for publication."
        ],
        total_slides=total_slides
    )
    builder.set_notes(builder.prs.slides[-1], "Ali Akbar",
        "Respected supervisor Sir Summair raza and members of the panel, I am Ali Akbar, leading the artificial intelligence research for Unmapped. This section represents the scientific heart of our FYP defense. We have engineered a multi-stage machine learning system composed of five custom models: from extracting named entities in noisy code-mixed Roman-Urdu to predicting mountain transit times and dwell durations. Our entire training infrastructure, evaluation scripts, and ONNX conversion pipelines are already coded and verified by thirty automated ML tests.")

    # ==========================================================================
    # SLIDES 31–42: AI / ML Technical Deep Dive (12 Slides)
    # ==========================================================================
    # Slide 31: ML Pipeline Overview Diagram
    s31 = builder.create_slide()
    builder.add_header(s31, "End-to-End Machine Learning Pipeline", category="AI PIPELINE ARCHITECTURE",
                       subtitle="Staged asynchronous architecture transforming raw social text into verified mountain itineraries.")
    
    # 8 Staged Flow Nodes across 2 rows
    # Row 1 (Stages 1-4)
    n1 = builder.add_flow_node(s31, Inches(0.8), Inches(1.8), Inches(2.6), Inches(1.3),
                              "1. Public Social Posts", "YouTube · IG · TikTok\nUrdu / Roman-Urdu / Mixed",
                              bg_color=WHITE, border_color=PRIMARY)
    builder.add_arrow(s31, Inches(3.5), Inches(2.3), Inches(0.35), Inches(0.2), color=MID_GREEN)
    
    n2 = builder.add_flow_node(s31, Inches(3.95), Inches(1.8), Inches(2.6), Inches(1.3),
                              "2. Text Normalization", "Variant spellings · Dedupe\nPromotional filter",
                              bg_color=MIST, border_color=MID_GREEN)
    builder.add_arrow(s31, Inches(6.65), Inches(2.3), Inches(0.35), Inches(0.2), color=MID_GREEN)
    
    n3 = builder.add_flow_node(s31, Inches(7.1), Inches(1.8), Inches(2.6), Inches(1.3),
                              "3. Model M1: Spot NER", "XLM-RoBERTa + CRF\nPLACE, ANCHOR, ROUTE_HINT",
                              bg_color=DARK_CARD_BG, border_color=MARIGOLD, title_color=MARIGOLD)
    builder.add_arrow(s31, Inches(9.8), Inches(2.3), Inches(0.35), Inches(0.2), color=MID_GREEN)
    
    n4 = builder.add_flow_node(s31, Inches(10.25), Inches(1.8), Inches(2.283), Inches(1.3),
                              "4. Model M2: Classifier", "Hidden / Known / Non-Place\nTourist-worthy prediction",
                              bg_color=DARK_CARD_BG, border_color=MARIGOLD, title_color=MARIGOLD)

    # Down arrow to Row 2
    builder.add_down_arrow(s31, Inches(11.2), Inches(3.2), Inches(0.2), Inches(0.35), color=MID_GREEN)

    # Row 2 (Stages 5-8, right to left or left to right)
    n5 = builder.add_flow_node(s31, Inches(10.25), Inches(3.7), Inches(2.283), Inches(1.3),
                              "5. Spatial Resolver", "Anchor + Route Hint + Geotag\nUncertainty radius (m)",
                              bg_color=WHITE, border_color=MID_GREEN)
    builder.add_arrow(s31, Inches(9.8), Inches(4.2), Inches(0.35), Inches(0.2), color=MID_GREEN) # Left arrow conceptually
    
    n6 = builder.add_flow_node(s31, Inches(7.1), Inches(3.7), Inches(2.6), Inches(1.3),
                              "6. HDBSCAN Clustering", "Merge duplicate mentions\nacross independent posts",
                              bg_color=MIST, border_color=MID_GREEN)
    
    n7 = builder.add_flow_node(s31, Inches(3.95), Inches(3.7), Inches(2.6), Inches(1.3),
                              "7. M3 Credibility / Safety", "Monotone LightGBM score\nM3b Safety Tier (A/B/C)",
                              bg_color=DARK_CARD_BG, border_color=MARIGOLD, title_color=MARIGOLD)
    
    n8 = builder.add_flow_node(s31, Inches(0.8), Inches(3.7), Inches(2.6), Inches(1.3),
                              "8. Human Verification", "Admin Checklist Validation\nApproved → Verified Place",
                              bg_color=WHITE, border_color=SUCCESS_GREEN, title_color=SUCCESS_GREEN)

    # Bottom Final Consumer Card (Optimizer)
    opt_card = builder.add_card(s31, Inches(0.8), Inches(5.3), Inches(11.733), Inches(1.4), bg_color=WHITE, border_color=MID_GREEN)
    otb = s31.shapes.add_textbox(Inches(1.1), Inches(5.45), Inches(11.1), Inches(1.1))
    otf = otb.text_frame
    otf.word_wrap = True
    otf.margin_left = otf.margin_top = otf.margin_right = otf.margin_bottom = 0
    op = otf.paragraphs[0]
    op.text = "Downstream Execution: Verified Spots → TOPTW Itinerary Optimizer"
    op.font.name = FONT_HEADING
    op.font.size = Pt(12)
    op.font.bold = True
    op.font.color.rgb = PRIMARY
    
    op2 = otf.add_paragraph()
    op2.text = "Once verified, places enter the optimizer pool alongside Model M4 (learned mountain travel-time correction) and Model M5 (learned visit-duration prediction). The optimizer schedules verified spots into feasible multi-day itineraries with guaranteed safety constraints."
    op2.font.name = FONT_BODY
    op2.font.size = Pt(9.5)
    op2.font.color.rgb = INK

    builder.add_footer(s31, 31, total_slides)
    builder.set_notes(s31, "Ali Akbar",
        "Slide 31 illustrates our full machine learning pipeline. Ingestion starts with public posts collected across YouTube, Instagram, and TikTok. A text normalization module cleans Urdu and Roman-Urdu spelling variants. Model M1 extracts place spans, anchor towns, and route hints using an XLM-RoBERTa encoder with a CRF layer. Model M2 classifies whether the mention is a true hidden spot, known attraction, or noise. Our spatial resolver estimates coordinates with an uncertainty radius, and HDBSCAN clusters duplicate sightings. Model M3 then calculates a calibrated credibility score to order the admin queue. Once a human moderator approves the spot, it flows into our optimizer.")

    # Model Card Slide Generator Helper
    def create_model_card_slide(slide_num, model_code, model_name, task_desc, why_needed, in_out, tech_stack, data_desc, eval_metrics, serving_desc):
        s = builder.create_slide()
        builder.add_header(s, f"Model {model_code}: {model_name}", category=f"MODEL SPECIFICATION · {model_code}", subtitle=task_desc)
        
        # Left Specification Card
        c_left = builder.add_card(s, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
        builder.add_badge(s, Inches(1.1), Inches(2.05), Inches(2.2), Inches(0.28), "TECHNICAL SPECIFICATION", bg_color=MIST, text_color=PRIMARY)
        
        tb1 = s.shapes.add_textbox(Inches(1.1), Inches(2.45), Inches(5.0), Inches(4.0))
        tf1 = tb1.text_frame
        tf1.word_wrap = True
        tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
        
        sections_left = [
            ("Core Task & Objective", task_desc),
            ("Why We Need It", why_needed),
            ("Input → Output Schema", in_out),
            ("Architecture / Technique", tech_stack)
        ]
        for idx, (head, body) in enumerate(sections_left):
            p_h = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
            p_h.text = f"{head}:"
            p_h.font.name = FONT_HEADING
            p_h.font.size = Pt(10.5)
            p_h.font.bold = True
            p_h.font.color.rgb = PRIMARY
            
            p_b = tf1.add_paragraph()
            p_b.text = body
            p_b.font.name = FONT_BODY
            p_b.font.size = Pt(9)
            p_b.font.color.rgb = INK
            tf1.add_paragraph()

        # Right Specification Card
        c_right = builder.add_card(s, Inches(6.8), Inches(1.8), Inches(5.733), Inches(4.8), bg_color=WHITE, border_color=MID_GREEN)
        builder.add_badge(s, Inches(7.1), Inches(2.05), Inches(2.2), Inches(0.28), "TRAINING & SERVING", bg_color=MIST, text_color=MID_GREEN)
        
        tb2 = s.shapes.add_textbox(Inches(7.1), Inches(2.45), Inches(5.1), Inches(4.0))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
        
        sections_right = [
            ("Training Data & Annotation", data_desc),
            ("Evaluation Target & Baselines", eval_metrics),
            ("Serving & Production Runtime", serving_desc)
        ]
        for idx, (head, body) in enumerate(sections_right):
            p_h = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
            p_h.text = f"{head}:"
            p_h.font.name = FONT_HEADING
            p_h.font.size = Pt(10.5)
            p_h.font.bold = True
            p_h.font.color.rgb = MID_GREEN
            
            p_b = tf2.add_paragraph()
            p_b.text = body
            p_b.font.name = FONT_BODY
            p_b.font.size = Pt(9)
            p_b.font.color.rgb = INK
            tf2.add_paragraph()

        builder.add_footer(s, slide_num, total_slides)
        return s

    # Slide 32: M1 - Spot-Mention NER
    s32 = create_model_card_slide(
        slide_num=32, model_code="M1", model_name="Spot-Mention NER",
        task_desc="Extract entity spans (PLACE, ANCHOR, ROUTE_HINT) from noisy code-mixed social media text.",
        why_needed="Standard NER models only recognize named cities (e.g. Swat); they miss informal spots ('Zero Point') and relative route clues ('Kalam se 20 min aage').",
        in_out="Input: Raw token sequence (Urdu / Roman-Urdu / English) → Output: Token label BIO sequence (B-PLACE, I-PLACE, B-ANCHOR, B-ROUTE_HINT).",
        tech_stack="XLM-RoBERTa multilingual transformer encoder with BIO-constrained Conditional Random Field (CRF) layer and layer-wise learning rate decay.",
        data_desc="5,000 code-mixed posts; gold human labels (weight 1.0), weak pattern labels (weight 0.3), synthetic data (weight 0.5).",
        eval_metrics="Strict span F1 (seqeval) overall, per script, and on unseen places with 95% bootstrap CI. Compares against mBERT, MuRIL, and few-shot Gemini.",
        serving_desc="Exported to ONNX int8 format running on CPU backend with rule-based regex fallback when confidence is low."
    )
    builder.set_notes(s32, "Ali Akbar",
        "Slide 32 details Model M1, our spot-mention Named Entity Recognition model. Standard NER toolkits fail on Pakistani social media because they look for standard proper nouns like 'Islamabad' and expect English grammar. Model M1 solves this by tagging three custom entity classes: PLACE for the spot itself, ANCHOR for known towns like Kalam, and ROUTE_HINT for directional phrases like 'upar wala view point'. We use an XLM-RoBERTa multilingual backbone coupled with a Conditional Random Field layer to enforce valid sequence transitions. It will be evaluated on strict span F1 across all four script variants: Nastaliq Urdu, Roman Urdu, English, and code-mixed.")

    # Slide 33: M2 - Hidden-Spot Classifier
    s33 = create_model_card_slide(
        slide_num=33, model_code="M2", model_name="Hidden-Spot & Tourist-Worthy Classifier",
        task_desc="Classify candidate mentions into hidden / known / not-a-place, and predict tourist-worthiness.",
        why_needed="Not every place mentioned is a hidden spot; common cities (Mingora) or irrelevant businesses (hotels, tire shops) must be filtered out.",
        in_out="Input: Text span embedding + 9 tabular features → Output: Multi-task dual head: 3-class category + binary tourist-worthy flag.",
        tech_stack="Multi-task neural network combining XLM-R text representation with 9 tabular spatial features (OSM distance, author counts, anchor gap).",
        data_desc="Annotated mentions from social corpus cross-referenced against OpenStreetMap gazetteer for Swat and Murree.",
        eval_metrics="Macro-F1, confusion matrix, per-script accuracy; compared against TF-IDF + Logistic Regression baseline and text-only XLM-R.",
        serving_desc="Runs in backend ML adapter pipeline; filters non-touristic mentions before geocoding."
    )
    builder.set_notes(s33, "Ali Akbar",
        "Slide 33 presents Model M2, our hidden-spot classifier. Finding a place mention is not enough; we must determine if it is an authentic unmapped hidden gem, an already well-known commercial attraction, or completely irrelevant text like a mechanic shop. Model M2 uses a multi-task neural network combining XLM-RoBERTa text embeddings with nine engineered tabular features, such as distance to the nearest OpenStreetMap node and the frequency of independent author mentions. It outputs two heads: a three-class categorization and a binary tourist-worthiness flag, beating standard TF-IDF baselines.")

    # Slide 34: M3 - Credibility Scoring Model
    s34 = create_model_card_slide(
        slide_num=34, model_code="M3", model_name="Credibility Scoring Model",
        task_desc="Estimate the calibrated probability that a candidate unmapped spot is authentic and accurate.",
        why_needed="Social media contains spam, promotional hotel ads, and fabricated claims; moderators need a reliable queue ranking.",
        in_out="Input: Aggregated candidate feature vector (author count, geotags, promo score, recency) → Output: Calibrated probability [0.0–1.0].",
        tech_stack="LightGBM with monotone constraints (more independent sources can NEVER decrease score) + isotonic regression calibration + SHAP explainability.",
        data_desc="Historical candidate decisions (approved vs rejected) and multi-platform author corroboration signals.",
        eval_metrics="Area Under ROC Curve (AUC) with 95% CI, Precision@10 and Precision@20 of the moderation queue, and Expected Calibration Error (ECE).",
        serving_desc="Executes asynchronously on VPS CPU in milliseconds; generates SHAP feature contribution charts directly for admin inspection."
    )
    builder.set_notes(s34, "Ali Akbar",
        "Slide 34 covers Model M3, our credibility scoring engine. When dozens of candidates enter the system, human moderators need an objective ranking. Model M3 is built with LightGBM incorporating mathematical monotone constraints: an increase in independent author corroboration can never lower the credibility score. We apply isotonic regression calibration so the predicted score represents a true empirical probability. Crucially, we compute SHAP values for every candidate, showing moderators exactly why a spot scored high—for example, indicating that three independent travel vloggers confirmed the location within 100 meters.")

    # Slide 35: M3b - Safety Tier Assessment Model
    s35 = create_model_card_slide(
        slide_num=35, model_code="M3b", model_name="Safety Tier Assessment Model",
        task_desc="Predict mandatory safety tier (Tier A: Car/Family, Tier B: 4x4, Tier C: Guide/Trek) for candidate spots.",
        why_needed="Sending a family in a sedan to a treacherous 4x4 cliff track is dangerous. Spots must be categorized by accessibility risk.",
        in_out="Input: Terrain slope, distance to paved road, social text danger cues, vehicle mentions → Output: Multiclass safety tier (A, B, C).",
        tech_stack="LightGBM multiclass classifier with asymmetric loss penalty heavily penalizing false-safe classifications.",
        data_desc="Field-validated accessibility terrain data, OpenStreetMap road surface tags, and manual expert labels.",
        eval_metrics="Macro-F1, Quadratic Weighted Kappa, and zero-tolerance false-safe metric (Tier C misclassified as Tier A must be ~0).",
        serving_desc="Executes during candidate ingestion; pre-populates the safety tier dropdown for human moderator confirmation."
    )
    builder.set_notes(s35, "Ali Akbar",
        "Slide 35 focuses on Model M3b, our dedicated Safety Tier classifier. In mountain tourism, accessibility error can be catastrophic: if a sedan attempts a route that requires a high-clearance 4x4 jeep, tourists get stranded. Model M3b predicts whether a spot is Tier A for families and normal cars, Tier B requiring a 4x4 vehicle, or Tier C requiring a local guide and hiking gear. We train this model with an asymmetric loss function where predicting Tier A for a dangerous Tier C spot is penalized severely. The metric requires false-safe misclassifications to remain near zero.")

    # Slide 36: M4 - Mountain Travel-Time Correction
    s36 = create_model_card_slide(
        slide_num=36, model_code="M4", model_name="Mountain Travel-Time Correction",
        task_desc="Predict the realistic actual-to-OSRM travel time ratio on rugged mountain road segments.",
        why_needed="OSRM and Google Maps assume flatland road speeds, severely underestimating mountain driving times by 30% to 60%.",
        in_out="Input: OSRM route duration, road elevation delta, surface type, hairpin count, season → Output: Ratio multiplier [0.8x–4.0x] in log space.",
        tech_stack="LightGBM regression trained on log(actual_time / osrm_time) with physical bounding clipping.",
        data_desc="Real-world GPS traces recorded during field trips in Swat and Murree (GPX traces partitioned into road legs).",
        eval_metrics="Mean Absolute Percentage Error (MAPE) reduction target >= 30% compared to raw OSRM and constant multiplier baselines.",
        serving_desc="Runs online in FastAPI backend; dynamically scales every travel leg matrix before feeding the TOPTW solver."
    )
    builder.set_notes(s36, "Ali Akbar",
        "Slide 36 introduces Model M4, our learned mountain travel-time correction model. Standard routing engines like OSRM rely on highway tags that assume 50 km/h speeds on roads that in reality feature 15% gradients, loose gravel, and hairpin turns. Model M4 takes OSRM's baseline duration alongside elevation change, road surface tags, and seasonal factors, predicting a realistic correction ratio between 0.8x and 4.0x. Trained on our team's real GPS traces, our target is to reduce Mean Absolute Percentage Error by at least 30%, ensuring our generated itineraries are genuinely feasible.")

    # Slide 37: M5 - Realistic Visit-Duration Model
    s37 = create_model_card_slide(
        slide_num=37, model_code="M5", model_name="Realistic Visit-Duration Model",
        task_desc="Predict how many minutes travelers will realistically spend at a specific spot.",
        why_needed="Static median visit durations cause severe schedule drift. Visit times vary by category, accessibility, group size, and pace.",
        in_out="Input: Category, access difficulty, popularity rank, group size, pace preference, season → Output: Predicted dwell time (10–360 mins).",
        tech_stack="LightGBM regression on log(minutes) with category-constrained minimum and maximum bounds.",
        data_desc="In-app check-in dwell durations (timestamp exit - enter within 500m) and post-trip empirical surveys.",
        eval_metrics="Mean Absolute Error (MAE) target <= 15 minutes, beating the naive category-median baseline.",
        serving_desc="Executes online within the TOPTW optimizer to assign accurate time windows per planned itinerary stop."
    )
    builder.set_notes(s37, "Ali Akbar",
        "Slide 37 presents Model M5, our visit-duration prediction model. A major flaw in generic travel planners is assuming every tourist spends exactly sixty minutes at every location. In reality, a quick roadside waterfall photo stop takes twenty minutes, while a hike up to an alpine meadow takes three hours. Model M5 predicts realistic dwell times based on spot category, physical accessibility, user pace, and party size. By training on GPS check-in dwell times, it ensures the optimizer allocates accurate time budgets, preventing tourists from running out of daylight.")

    # Slide 38: Data Sourcing, Scraping Realities & Ethics
    s38 = builder.create_slide()
    builder.add_header(s38, "Data Sourcing, Scraping Realities & Ethics", category="DATA GOVERNANCE",
                       subtitle="Ethical, compliant collection of code-mixed social data without violating platform Terms of Service.")
    
    # Left Card: Sources & Realities
    c1 = builder.add_card(s38, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
    builder.add_badge(s38, Inches(1.1), Inches(2.05), Inches(2.4), Inches(0.28), "DATA SOURCES & LEGAL REALITY", bg_color=MIST, text_color=PRIMARY)
    
    tb1 = s38.shapes.add_textbox(Inches(1.1), Inches(2.45), Inches(5.0), Inches(4.0))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
    
    p = tf1.paragraphs[0]
    p.text = "Ethical Multi-Source Ingestion"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    data_sources = [
        "Public Logged-Out Posts: Manually copied public travel posts and captions across Instagram, Facebook, and TikTok.",
        "YouTube Data API: Formal API access extracting video titles, descriptions, and comments from travel vloggers.",
        "Travel Blogs & Forums: Public Pakistani travel threads (PakWheels Travel, local trekking blogs).",
        "User App Submissions: Field submissions contributed directly by local guides and pilot travelers.",
        "Why Not Automated Scraping: Instagram API restricts non-business scraping (30 hashtags/7 days); University of Sargodha is not eligible for TikTok Research API; automated scraping behind login violates Terms of Service."
    ]
    for b in data_sources:
        pb = tf1.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = INK

    # Right Card: Ethics & Privacy
    c2 = builder.add_card(s38, Inches(6.8), Inches(1.8), Inches(5.733), Inches(4.8), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    builder.add_badge(s38, Inches(7.1), Inches(2.05), Inches(2.6), Inches(0.28), "PRIVACY & ETHICAL PROTOCOLS", bg_color=DARK_GREEN, text_color=MARIGOLD)
    
    tb2 = s38.shapes.add_textbox(Inches(7.1), Inches(2.45), Inches(5.1), Inches(4.0))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    
    p = tf2.paragraphs[0]
    p.text = "Strict Privacy Guarantees"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    privacy_points = [
        "Author Handles Anonymized: All social media usernames are cryptographically hashed using SHA-256 with salt. No raw author identity is stored.",
        "Snippet Length Capping: Only textual snippets of 280 characters or fewer are retained for context.",
        "Zero Media Scraping: No private user photos or personal media files are archived in our database.",
        "Private Research Corpus: The raw Kaggle dataset is maintained strictly private under university research ethics.",
        "Right to Erasure: Mechanisms in place to purge social mentions if original posts are deleted by authors."
    ]
    for b in privacy_points:
        pb = tf2.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = MIST

    builder.add_footer(s38, 38, total_slides)
    builder.set_notes(s38, "Ali Akbar",
        "Slide 38 details our data acquisition strategy and research ethics. Many machine learning projects claim to scrape millions of social posts automatically, but this violates platform Terms of Service: Instagram restricts API calls strictly, and university student teams are ineligible for TikTok's commercial research API. We adopt an ethical, legal hybrid approach: utilizing the official YouTube Data API for travel vlogs, public travel blog posts, and carefully curated public logged-out posts. To protect personal privacy, all author handles are hashed using SHA-256, text snippets are capped at 280 characters, and no personal photos are stored.")

    # Slide 39: Data Annotation, Guidelines & Quality Control
    s39 = builder.create_slide()
    builder.add_header(s39, "Data Annotation, Guidelines & Quality Control", category="DATA ENGINEERING",
                       subtitle="Structured Label Studio environment, formal annotation guidelines, and inter-annotator agreement.")
    
    # 3 Column Process Cards
    ann_cards = [
        {"num": "STEP 1", "title": "Label Studio Environment", "accent": PRIMARY,
         "bullets": [
             "Self-hosted Label Studio workspace with custom multi-label NER tagging interface.",
             "Pre-annotation assisted labeling: baseline model suggests spans, human annotators correct errors.",
             "Reduces human labeling fatigue by 40% while preserving strict span boundaries."
         ]},
        {"num": "STEP 2", "title": "Written Guidelines", "accent": MARIGOLD,
         "bullets": [
             "Comprehensive 12-page written guide with explicit boundary rules for Roman-Urdu text.",
             "Strict tag definitions: PLACE (unmapped spot), ANCHOR (known town), ROUTE_HINT (relative directions).",
             "Explicit rules for code-mixed English/Urdu compound words and colloquial abbreviations."
         ]},
        {"num": "STEP 3", "title": "Inter-Annotator Agreement", "accent": SUCCESS_GREEN,
         "bullets": [
             "2 independent annotators label a shared 20% validation split.",
             "Enforces inter-annotator agreement target: Cohen's kappa (κ) >= 0.70 before training.",
             "Weekly discrepancy review meetings resolving borderline linguistic ambiguities."
         ]}
    ]
    
    col_w = Inches(3.7)
    for idx, ac in enumerate(ann_cards):
        ax = Inches(0.8) + (idx * Inches(4.0))
        card = builder.add_card(s39, ax, Inches(1.8), col_w, Inches(4.2), bg_color=WHITE, border_color=BORDER_COLOR)
        
        strip = s39.shapes.add_shape(MSO_SHAPE.RECTANGLE, ax, Inches(1.8), col_w, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = ac["accent"]
        strip.line.fill.background()
        
        builder.add_badge(s39, ax + Inches(0.15), Inches(2.05), Inches(1.2), Inches(0.28),
                          ac["num"], bg_color=MIST, text_color=PRIMARY)
        
        tb = s39.shapes.add_textbox(ax + Inches(0.15), Inches(2.45), col_w - Inches(0.3), Inches(3.4))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = ac["title"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        for b in ac["bullets"]:
            pb = tf.add_paragraph()
            pb.text = f"• {b}"
            pb.font.name = FONT_BODY
            pb.font.size = Pt(9.5)
            pb.font.color.rgb = INK

    # Bottom Target Banner
    b_card = builder.add_card(s39, Inches(0.8), Inches(6.15), Inches(11.733), Inches(0.65), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    btb = s39.shapes.add_textbox(Inches(1.0), Inches(6.2), Inches(11.3), Inches(0.55))
    btf = btb.text_frame
    btf.margin_left = btf.margin_top = btf.margin_right = btf.margin_bottom = 0
    bp = btf.paragraphs[0]
    bp.text = "DATASET TARGET: 5,000 total posts across Swat/Malam Jabba and Murree/Galiyat. Pilot phase (500 posts) completed in Jan 2027 to validate inter-annotator agreement before full-scale annotation."
    bp.font.name = FONT_BODY
    bp.font.size = Pt(8.5)
    bp.font.bold = True
    bp.font.color.rgb = WHITE

    builder.add_footer(s39, 39, total_slides)
    builder.set_notes(s39, "Ali Akbar",
        "Slide 39 outlines our rigorous annotation methodology. Deep learning models are only as good as their ground-truth data. We set up Label Studio with active pre-annotation where initial heuristic models suggest spans, allowing human labelers to verify and correct boundaries efficiently. We created a 12-page formal annotation guideline with boundary rules for code-mixed Roman-Urdu phrases. To ensure high academic rigor, two annotators independently tag a shared 20% overlap, requiring a Cohen's kappa score of at least 0.70 before datasets are certified for model training.")

    # Slide 40: Dataset Splits, Stratification & Leakage Prevention
    s40 = builder.create_slide()
    builder.add_header(s40, "Dataset Splits & Leakage Prevention", category="EVALUATION METHODOLOGY",
                       subtitle="Author-grouped, script-stratified, region-held-out splits ensuring zero data leakage.")
    
    headers = ["Dataset Partition", "Split Ratio", "Splitting & Stratification Rules", "Data Integrity Safeguard"]
    rows = [
        ["Training Set", "70%", "Author-grouped to prevent same-author posts leaking into validation; script-stratified.", "Contains gold labels, weak rule labels (0.3 weight), and synthetic data."],
        ["Validation Set", "10%", "Author-held-out; tuned for hyperparameter selection and early stopping.", "Strictly human-annotated gold labels; zero synthetic or weak labels allowed."],
        ["Test Set (Frozen)", "20%", "Completely frozen test set; evaluated only on final converged models.", "100% human gold-standard labels; bootstrap resampled for 95% confidence intervals."],
        ["Region-Held-Out Test", "Special Evaluation", "Trained strictly on Swat / Malam Jabba; tested zero-shot on Murree / Galiyat.", "Evaluates model generalizability across completely different valley dialects and geomorphology."]
    ]
    
    col_widths = [Inches(2.2), Inches(1.3), Inches(4.5), Inches(3.733)]
    builder.add_table(s40, Inches(0.8), Inches(1.8), Inches(11.733), Inches(3.4), headers, rows, col_widths=col_widths, font_size=9.5)
    
    # 3 Callout Cards Bottom
    leakage_safeguards = [
        ("Author-Grouped Splitting", "Vloggers write with distinctive linguistic quirks. If post A from an author is in Train, post B is NEVER in Test."),
        ("Gold-Only Evaluation", "Weakly supervised and LLM-assisted synthetic text is restricted to Training. Test is 100% human gold."),
        ("Frozen Test Benchmark", "Once finalized in Jan 2027, the test set is locked and immutable to prevent p-hacking or overfitting.")
    ]
    sw = Inches(3.7)
    for idx, (title, desc) in enumerate(leakage_safeguards):
        sx = Inches(0.8) + (idx * Inches(4.0))
        sc = builder.add_card(s40, sx, Inches(5.4), sw, Inches(1.3), bg_color=MIST, border_color=BORDER_COLOR)
        stb = s40.shapes.add_textbox(sx + Inches(0.12), Inches(5.5), sw - Inches(0.24), Inches(1.1))
        stf = stb.text_frame
        stf.word_wrap = True
        stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
        
        sp = stf.paragraphs[0]
        sp.text = title
        sp.font.name = FONT_HEADING
        sp.font.size = Pt(10)
        sp.font.bold = True
        sp.font.color.rgb = PRIMARY
        
        sp2 = stf.add_paragraph()
        sp2.text = desc
        sp2.font.name = FONT_BODY
        sp2.font.size = Pt(8.5)
        sp2.font.color.rgb = INK

    builder.add_footer(s40, 40, total_slides)
    builder.set_notes(s40, "Ali Akbar",
        "Slide 40 covers our evaluation hygiene and data split architecture. A major flaw in published NLP papers is data leakage, where multiple posts from the same author appear in both training and test sets. We enforce strict author-grouped splitting: all posts from a specific travel vlogger are quarantined to either train or test, never both. Furthermore, our test set is 100% human-verified gold data, completely frozen to prevent overfitting. We also conduct a region-held-out experiment: training models on Swat data and testing on Murree to measure cross-regional zero-shot generalizability.")

    # Slide 41: MLOps: Training Pipeline & Production Serving
    s41 = builder.create_slide()
    builder.add_header(s41, "MLOps: Training Pipeline & Production Serving", category="ML ENGINEERING",
                       subtitle="Cost-effective MLOps: free Kaggle GPU training, model registry, and ONNX int8 CPU serving.")
    
    # 4 Architecture Flow Cards
    mlops_stages = [
        {"num": "STAGE 1", "title": "Local Data Prep", "sub": "Data Tooling", "accent": PRIMARY,
         "items": ["Build clean JSONL datasets", "Deduplicate & normalize text", "Generate author-grouped splits", "Bundle for Kaggle runtime"]},
        {"num": "STAGE 2", "title": "Kaggle GPU Training", "sub": "Free T4 Accelerator", "accent": MARIGOLD,
         "items": ["Run 3 dedicated Kaggle notebooks", "Mixed-precision (fp16) training", "Layer-wise learning rate decay", "Early stopping on val loss"]},
        {"num": "STAGE 3", "title": "Model Registry", "sub": "Version Governance", "accent": MID_GREEN,
         "items": ["Track version, checksum, metrics", "Export PyTorch to ONNX format", "Post-training int8 quantization", "Validates model output parity"]},
        {"num": "STAGE 4", "title": "VPS Production Edge", "sub": "FastAPI Serving", "accent": DARK_GREEN,
         "items": ["FastAPI loads ONNX int8 runtime", "Sub-50ms CPU inference time", "Zero expensive cloud GPU costs", "Rule fallback if model missing"]}
    ]
    
    cw = Inches(2.75)
    for idx, stage in enumerate(mlops_stages):
        cx = Inches(0.8) + (idx * Inches(2.98))
        card = builder.add_card(s41, cx, Inches(1.8), cw, Inches(4.0), bg_color=WHITE, border_color=BORDER_COLOR)
        
        strip = s41.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.8), cw, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = stage["accent"]
        strip.line.fill.background()
        
        builder.add_badge(s41, cx + Inches(0.15), Inches(2.05), Inches(1.2), Inches(0.28),
                          stage["num"], bg_color=MIST, text_color=PRIMARY)
        
        tb = s41.shapes.add_textbox(cx + Inches(0.15), Inches(2.45), cw - Inches(0.3), Inches(3.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = stage["title"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        p_sub = tf.add_paragraph()
        p_sub.text = stage["sub"]
        p_sub.font.name = FONT_BODY
        p_sub.font.size = Pt(8.5)
        p_sub.font.bold = True
        p_sub.font.color.rgb = stage["accent"]
        
        tf.add_paragraph()
        for item in stage["items"]:
            pi = tf.add_paragraph()
            pi.text = f"• {item}"
            pi.font.name = FONT_BODY
            pi.font.size = Pt(8.5)
            pi.font.color.rgb = INK

    # Bottom Card on Computational Efficiency
    eff_card = builder.add_card(s41, Inches(0.8), Inches(6.0), Inches(11.733), Inches(0.8), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    etb = s41.shapes.add_textbox(Inches(1.0), Inches(6.08), Inches(11.3), Inches(0.65))
    etf = etb.text_frame
    etf.margin_left = etf.margin_top = etf.margin_right = etf.margin_bottom = 0
    ep = etf.paragraphs[0]
    ep.text = "COMPUTATIONAL FEASIBILITY: Transformer models (M1, M2) train within Kaggle's free 30-hour weekly T4 GPU quota. Tabular models (M3, M4, M5) train in under 3 minutes on standard CPUs. Quantized ONNX int8 models run in production with sub-50ms latency."
    ep.font.name = FONT_BODY
    ep.font.size = Pt(8.5)
    ep.font.color.rgb = WHITE

    builder.add_footer(s41, 41, total_slides)
    builder.set_notes(s41, "Ali Akbar",
        "Slide 41 demonstrates our practical MLOps pipeline. Building complex AI does not require thousands of dollars in cloud infrastructure. We train our transformer models (M1 and M2) on Kaggle's free T4 GPU instances using mixed precision. Our tabular models (M3, M4, M5) train in minutes on standard laptop CPUs. Once trained, models are logged with cryptographic checksums, exported to ONNX format, and quantized to 8-bit integers. In production, our live VPS loads these ONNX models on CPU, executing predictions in under fifty milliseconds without needing a dedicated GPU.")

    # Slide 42: Comprehensive ML Experiment Plan
    s42 = builder.create_slide()
    builder.add_header(s42, "Comprehensive ML Experiment Plan (E1–E9)", category="RESEARCH DEFENSE",
                       subtitle="Formal evaluation roadmap for academic publication, statistical testing, and ablation studies.")
    
    headers = ["Exp ID", "Target Research Experiment", "Baseline & Comparative Models", "Primary Evaluation Metrics"]
    rows = [
        ["E1", "Spot-Mention NER Performance", "Rule regex baseline · mBERT · MuRIL · XLM-R · Few-shot Gemini", "Strict span F1 per script (Urdu, Roman-Urdu, English, Mixed)"],
        ["E2", "Weak Supervision Value", "Trained strictly on gold data vs Gold + Weak Supervision labels", "Span F1 score improvement vs human annotation hours spent"],
        ["E3", "Hidden vs Known Classification", "TF-IDF + Logistic Regression vs XLM-R text-only vs XLM-R + Tabular", "Macro-F1, confusion matrix, per-script accuracy"],
        ["E4", "Informal Spatial Geocoding", "Gazetteer only vs + Geotags vs Anchor + Route Hint Resolver", "Median localization error (meters), Acc@1km, Acc@5km"],
        ["E5", "Spot Credibility Calibration", "Rule-based scoring vs Standard LightGBM vs Calibrated Monotone LightGBM", "AUC with 95% CI, Precision@k of queue, Expected Calibration Error"],
        ["E6", "End-to-End Field Validation", "Top-k discovered spots verified in field trips and guide interviews", "% confirmed real and reachable, % verified unmapped on Google Maps"],
        ["E7", "Mountain Road Travel Time", "Raw OSRM vs Static Multiplier (1.5x) vs Learned Model M4", "Mean Absolute Error (MAE), Mean Absolute Percentage Error (MAPE)"],
        ["E8", "Re-Routing Stability", "Random swap vs Greedy insertion vs Stability-Constrained TOPTW", "Itinerary stability score, spot novelty, solve runtime (seconds)"]
    ]
    
    col_widths = [Inches(0.9), Inches(2.7), Inches(4.3), Inches(3.833)]
    builder.add_table(s42, Inches(0.8), Inches(1.8), Inches(11.733), Inches(4.8), headers, rows, col_widths=col_widths, font_size=8.5)

    builder.add_footer(s42, 42, total_slides)
    builder.set_notes(s42, "Ali Akbar",
        "Slide 42 lays out our comprehensive experimental roadmap for our research paper. We have structured nine rigorous experiments (E1 through E9). Experiment E1 compares our XLM-RoBERTa CRF NER against mBERT, MuRIL, and few-shot Gemini across all language scripts. Experiment E4 evaluates our informal spatial resolver against traditional gazetteers on localization accuracy within one and five kilometers. E7 benchmarks our mountain travel time model against raw OSRM. We will report mean and standard deviation across three random seeds, compute paired bootstrap significance tests, and perform a manual 50-error analysis per model.")

    # ==========================================================================
    # SLIDE 43: Itinerary Optimizer: Mountain TOPTW Solver
    # ==========================================================================
    s43 = builder.create_slide()
    builder.add_header(s43, "Itinerary Optimizer: Mountain TOPTW Solver", category="ALGORITHMIC CORE",
                       subtitle="Pure Python mathematical optimization engine solving multi-day trips in 0.05 seconds.")
    
    # Left Column: Formulation & Math
    c1 = builder.add_card(s43, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
    builder.add_badge(s43, Inches(1.1), Inches(2.05), Inches(2.4), Inches(0.28), "PROBLEM FORMULATION", bg_color=MIST, text_color=PRIMARY)
    
    tb1 = s43.shapes.add_textbox(Inches(1.1), Inches(2.45), Inches(5.0), Inches(4.0))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
    
    p = tf1.paragraphs[0]
    p.text = "Multi-Day TOPTW Solver"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    toptw_bullets = [
        "Formalization: Modeled as a Team Orienteering Problem with Time Windows (TOPTW) across multiple days.",
        "Daily Continuity: Each travel day starts exactly where the previous day ended (hotel/base town).",
        "Scoring Formula: Maximizes Objective = Interest Match + Credibility + Popularity + Hidden Spot Bonus - Access Penalty (penalizing rough roads if driving a family car).",
        "Hard Temporal Constraints: Enforces time windows, daylight sunset limits, opening hours, and maximum driving hours per day."
    ]
    for b in toptw_bullets:
        pb = tf1.add_paragraph()
        pb.text = f"• {b}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = INK

    # Right Column: Heuristic Pipeline & Benchmarks
    c2 = builder.add_card(s43, Inches(6.8), Inches(1.8), Inches(5.733), Inches(4.8), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    builder.add_badge(s43, Inches(7.1), Inches(2.05), Inches(2.6), Inches(0.28), "ALGORITHMIC PIPELINE", bg_color=DARK_GREEN, text_color=MARIGOLD)
    
    tb2 = s43.shapes.add_textbox(Inches(7.1), Inches(2.45), Inches(5.1), Inches(4.0))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    
    p = tf2.paragraphs[0]
    p.text = "Heuristic Pipeline & Speed"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    steps = [
        "1. Safety & Season Filter: Eliminates unverified spots, out-of-season locations, and spots within 300m of active hazards.",
        "2. Greedy Insertion: Inserts highest-scoring feasible candidates into the daily schedule using ratio heuristics.",
        "3. 2-Opt Local Search: Untangles route crossings within each daily route to eliminate backtracking.",
        "4. Inter-Day Swap: Swaps spots across days to balance daily travel fatigue and maximize variety.",
        "Benchmark Performance: Solves a realistic scenario of 150 candidate spots across a 5-day itinerary in ~0.05 seconds with 100% constraint satisfaction."
    ]
    for s in steps:
        pb = tf2.add_paragraph()
        pb.text = f"• {s}"
        pb.font.name = FONT_BODY
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = MIST

    builder.add_footer(s43, 43, total_slides)
    builder.set_notes(s43, "Hassaan Khalid",
        "Slide 43 explains the mathematical core of Unmapped: our custom multi-day TOPTW itinerary optimizer. Rather than relying on non-deterministic LLMs that violate travel budgets, our optimizer is written in pure Python. It optimizes an objective function balancing user preference match, spot credibility, popularity, and a hidden-spot bonus while penalizing rough roads for low-clearance vehicles. The algorithm runs in four phases: filtering, greedy insertion, 2-opt local search to eliminate crossing paths, and inter-day swapping. It solves a 150-spot candidate pool for five days in fifty milliseconds.")

    # ==========================================================================
    # SLIDE 44: Safety by Design: Lessons from Murree 2022
    # ==========================================================================
    s44 = builder.create_slide()
    builder.add_header(s44, "Safety by Design: Lessons from Murree 2022", category="SAFETY ARCHITECTURE",
                       subtitle="Deep engineering protocols preventing tourist strandings, severe weather entrapment, and fatal hazard ignorance.")
    
    safety_cards = [
        {"icon": "01", "title": "Verified-Only Display", "accent": SUCCESS_GREEN,
         "bullets": [
             "Strict structural guarantee: A spot with verification_status != 'verified' is NEVER displayed.",
             "Prevents hallucinated or fabricated pins from appearing in public route plans.",
             "Human review checklist enforces satellite and access confirmation."
         ]},
        {"icon": "02", "title": "Live 300m Hazard Eviction", "accent": DANGER_RED,
         "bullets": [
             "Hazard alerts broadcast by administrators carry geographic bounding radiuses.",
             "Active landslides or snow closures within 300 meters automatically evict affected spots.",
             "Active itineraries dynamically re-route travelers around dangerous road closures."
         ]},
        {"icon": "03", "title": "Season & Daylight Gating", "accent": MARIGOLD,
         "bullets": [
             "Strict seasonal calendar gating (e.g. snowbound passes disabled Nov–April).",
             "Sunset constraint: Itinerary solver enforces return to base town before nightfall.",
             "Directly prevents mountain night driving in freezing blizzards (Murree tragedy lesson)."
         ]},
        {"icon": "04", "title": "Offline Emergency Center", "accent": PRIMARY,
         "bullets": [
             "One-tap emergency call hub for Rescue 1122, Motorway NHMP, and Local Police.",
             "Pre-cached first-aid and mountain safety instructions available in airplane mode.",
             "Displays exact GPS coordinates in text format for relay to emergency dispatchers."
         ]}
    ]
    
    col_w = Inches(2.75)
    for idx, sc in enumerate(safety_cards):
        sx = Inches(0.8) + (idx * Inches(2.98))
        card = builder.add_card(s44, sx, Inches(1.8), col_w, Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
        
        strip = s44.shapes.add_shape(MSO_SHAPE.RECTANGLE, sx, Inches(1.8), col_w, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = sc["accent"]
        strip.line.fill.background()
        
        builder.add_badge(s44, sx + Inches(0.15), Inches(2.05), Inches(1.0), Inches(0.28),
                          f"LAYER {sc['icon']}", bg_color=MIST, text_color=PRIMARY)
        
        tb = s44.shapes.add_textbox(sx + Inches(0.15), Inches(2.45), col_w - Inches(0.3), Inches(4.0))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = sc["title"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        tf.add_paragraph()
        for b in sc["bullets"]:
            pb = tf.add_paragraph()
            pb.text = f"• {b}"
            pb.font.name = FONT_BODY
            pb.font.size = Pt(9)
            pb.font.color.rgb = INK

    builder.add_footer(s44, 44, total_slides)
    builder.set_notes(s44, "Hassaan Khalid",
        "Slide 44 illustrates our Safety by Design philosophy, heavily informed by the official inquiry into the January 2022 Murree disaster. In northern Pakistan, travel software is a safety-critical application. First, our system enforces a code-level constraint: unverified spots are never shown to users. Second, our hazard system uses spatial queries to automatically drop any spot within 300 meters of a landslide or roadblock. Third, our optimizer enforces season gating and daylight cutoffs, forcing tourists to reach base towns before sunset. And fourth, our offline emergency center provides instant access to 1122 and police contacts even without mobile signal.")

    # ==========================================================================
    # SLIDE 45: System Security, Privacy & PECA Compliance
    # ==========================================================================
    s45 = builder.create_slide()
    builder.add_header(s45, "System Security, Privacy & PECA Compliance", category="SECURITY & GOVERNANCE",
                       subtitle="Enterprise security architecture respecting Pakistan's Electronic Crimes Act (PECA 2016).")
    
    sec_features = [
        {"title": "Cryptographic Hash Anonymization", "desc": "All social media author handles are hashed using SHA-256 with unique salts before storage. No personal usernames or profile links are retained."},
        {"title": "Argon2 Password Hashing & JWT Rotation", "desc": "User authentication implements Argon2 password hashing alongside short-lived access JWTs and rotated refresh tokens with reuse detection."},
        {"title": "PECA 2016 Consent Compliance", "desc": "User location tracking and community spot sharing are strictly opt-in, time-bound, and instantly revocable under Pakistan's privacy laws."},
        {"title": "Immutable Administrative Audit Trail", "desc": "Every admin status change, spot verification, and hazard dispatch is immutably recorded with timestamp, IP address, and admin identity."},
        {"title": "Role-Based Access Control (RBAC)", "desc": "Strict authorization tiers enforce separation between standard travelers, community contributors, verified moderators, and system admins."},
        {"title": "Rate Limiting & DDoS Protection", "desc": "Redis-backed sliding window rate limiters protect public endpoints from scraping, denial-of-service, and credential brute-force attacks."}
    ]
    
    col_w = Inches(3.7)
    row_h = Inches(2.2)
    for i, sf in enumerate(sec_features):
        col = i % 3
        row = i // 3
        x = Inches(0.8) + (col * Inches(4.0))
        y = Inches(1.8) + (row * Inches(2.5))
        
        card = builder.add_card(s45, x, y, col_w, row_h, bg_color=WHITE, border_color=BORDER_COLOR)
        
        # Pill
        builder.add_badge(s45, x + Inches(0.15), y + Inches(0.15), Inches(0.8), Inches(0.28),
                          f"SEC 0{i+1}", bg_color=MIST, text_color=PRIMARY)
        
        tb = s45.shapes.add_textbox(x + Inches(0.15), y + Inches(0.55), col_w - Inches(0.3), row_h - Inches(0.65))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = sf["title"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        p2 = tf.add_paragraph()
        p2.text = sf["desc"]
        p2.font.name = FONT_BODY
        p2.font.size = Pt(8.8)
        p2.font.color.rgb = INK

    builder.add_footer(s45, 45, total_slides)
    builder.set_notes(s45, "Hassaan Khalid",
        "Slide 45 highlights our cybersecurity and legal compliance posture under Pakistan's Prevention of Electronic Crimes Act of 2016. Traveler location tracking is strictly opt-in, time-bound, and revocable at any moment. Passwords use Argon2 hashing, and sessions use rotating JWTs. In our administrative console, role-based access control prevents privilege escalation, while our immutable audit log tracks all moderation decisions. On the data ingestion side, all scraped social author handles are cryptographically hashed to ensure compliance with digital privacy standards.")

    # ==========================================================================
    # SLIDE 46: Current Implementation Progress & Deliverability
    # ==========================================================================
    s46 = builder.create_slide()
    builder.add_header(s46, "Current Implementation Progress & Deliverability", category="DELIVERABILITY PROOF",
                       subtitle="Proof that Unmapped can be delivered: substantial production infrastructure is already built.")
    
    # Big Number Stat Cards (Top Row)
    stat_boxes = [
        {"num": "75", "label": "API Tests Passing", "sub": "FastAPI modules, planner, and auth suite.", "accent": SUCCESS_GREEN},
        {"num": "31", "label": "Mobile Tests Passing", "sub": "Flutter widgets, state, and Hive storage.", "accent": PRIMARY},
        {"num": "30", "label": "ML Pipeline Tests", "sub": "Data tooling, registry, and ONNX runtime.", "accent": MARIGOLD},
        {"num": "17", "label": "Design Documents", "sub": "PRD, SRS, ERD, API specs, and risk logs.", "accent": MID_GREEN}
    ]
    sw = Inches(2.75)
    for idx, sb in enumerate(stat_boxes):
        sx = Inches(0.8) + (idx * Inches(2.98))
        builder.add_stat_box(s46, sx, Inches(1.8), sw, Inches(1.8), sb["num"], sb["label"], subtext=sb["sub"], accent_color=sb["accent"])

    # Bottom Live Deployment URLs Card
    dep_card = builder.add_card(s46, Inches(0.8), Inches(3.9), Inches(11.733), Inches(2.7), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    dtb = s46.shapes.add_textbox(Inches(1.1), Inches(4.1), Inches(11.1), Inches(2.3))
    dtf = dtb.text_frame
    dtf.word_wrap = True
    dtf.margin_left = dtf.margin_top = dtf.margin_right = dtf.margin_bottom = 0
    
    dp0 = dtf.paragraphs[0]
    dp0.text = "Active Live Production Environments (Running on Dedicated VPS):"
    dp0.font.name = FONT_HEADING
    dp0.font.size = Pt(13)
    dp0.font.bold = True
    dp0.font.color.rgb = MARIGOLD
    
    live_links = [
        ("Production Backend API", "https://unmapped-api.92-5-11-155.sslip.io (Swagger UI, FastAPI, PostgreSQL, Redis, Auto-HTTPS via Caddy)"),
        ("Live Administrative Console", "https://unmapped-admin.92-5-11-155.sslip.io (Next.js 15, Verification Queue, Analytics Dashboard)"),
        ("Mobile App Build", "Runs on real Android & iOS physical test devices with offline Hive caching and vector tile persistence"),
        ("Automated CI/CD Pipeline", "GitHub Actions pipeline executing linting, unit tests, and automated SSH deployment to VPS on every push"),
        ("Seed Database", "Initialized with 2 active regions (Swat and Murree/Galiyat) and 27 curated seed places")
    ]
    for name, desc in live_links:
        dpl = dtf.add_paragraph()
        dpl.text = f"• {name}: {desc}"
        dpl.font.name = FONT_BODY
        dpl.font.size = Pt(9.5)
        dpl.font.color.rgb = WHITE

    builder.add_footer(s46, 46, total_slides)
    builder.set_notes(s46, "Hassaan Khalid",
        "Slide 46 provides concrete deliverability proof to the panel. Many final year project teams present slide decks before writing a single line of code. In contrast, Unmapped is already built and running live in production on our VPS. We have 75 automated API tests passing, 31 Flutter tests passing, and 30 ML tests passing. Our backend and Next.js admin consoles are active with automatic SSL, deployed via GitHub Actions CI/CD on every push. Our seed database has 27 curated locations across Swat and Murree. We are not asking for approval on a concept; we are presenting an active software system.")

    # ==========================================================================
    # SLIDE 47: Business Model & Sustainability
    # ==========================================================================
    s47 = builder.create_slide()
    builder.add_header(s47, "Business Model & Sustainability", category="COMMERCIAL VIABILITY",
                       subtitle="Realistic revenue streams designed to sustain the platform beyond graduation.")
    
    biz_streams = [
        {"title": "1. Local Guide & Jeep Commissions", "lead": "10%–15% Marketplace Commission", "accent": PRIMARY,
         "desc": "Connects verified local mountain guides and certified 4x4 jeep drivers in Kalam and Naran with tourists, capturing standard transaction commissions."},
        {"title": "2. Clearly Labeled Sponsored Spots", "lead": "Curated Native Promotion", "accent": MARIGOLD,
         "desc": "Eco-resorts, certified mountain lodges, and local restaurants can promote listings. Sponsored spots are clearly labeled and strictly subject to verification."},
        {"title": "3. B2B Tour Operator Tooling", "lead": "SaaS Dispatch Software", "accent": MID_GREEN,
         "desc": "Tour companies operating group trips can license our mountain TOPTW optimization engine and live hazard dispatch system for their fleet."},
        {"title": "4. Aggregated Tourism Analytics", "lead": "B2G Department Insights", "accent": DARK_GREEN,
         "desc": "Anonymized mobility trends, overcrowding metrics, and road hazard reports shared with KP Tourism and Punjab Tourism departments for infrastructure planning."}
    ]
    
    col_w = Inches(2.75)
    for idx, bs in enumerate(biz_streams):
        bx = Inches(0.8) + (idx * Inches(2.98))
        card = builder.add_card(s47, bx, Inches(1.8), col_w, Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
        
        strip = s47.shapes.add_shape(MSO_SHAPE.RECTANGLE, bx, Inches(1.8), col_w, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = bs["accent"]
        strip.line.fill.background()
        
        builder.add_badge(s47, bx + Inches(0.15), Inches(2.05), Inches(1.2), Inches(0.28),
                          f"STREAM 0{idx+1}", bg_color=MIST, text_color=PRIMARY)
        
        tb = s47.shapes.add_textbox(bx + Inches(0.15), Inches(2.45), col_w - Inches(0.3), Inches(4.0))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = bs["title"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        p_lead = tf.add_paragraph()
        p_lead.text = bs["lead"]
        p_lead.font.name = FONT_BODY
        p_lead.font.size = Pt(9.5)
        p_lead.font.bold = True
        p_lead.font.color.rgb = bs["accent"]
        
        tf.add_paragraph()
        p_desc = tf.add_paragraph()
        p_desc.text = bs["desc"]
        p_desc.font.name = FONT_BODY
        p_desc.font.size = Pt(9)
        p_desc.font.color.rgb = INK

    builder.add_footer(s47, 47, total_slides)
    builder.set_notes(s47, "Ehtisham Haider",
        "Slide 47 demonstrates the economic sustainability of Unmapped. For our project to thrive after graduation, it must have a viable commercial model. We have designed four practical revenue streams. First, taking commissions on verified guide and jeep bookings. Second, native, clearly labeled sponsored listings for certified mountain lodges. Third, offering B2B itinerary planning tools for tour operators running multi-vehicle convoys. And fourth, providing anonymized mobility and hazard analytics to provincial tourism departments like KP Tourism to assist with regional infrastructure planning.")

    # ==========================================================================
    # SLIDE 48: Project Timeline & Milestones
    # ==========================================================================
    s48 = builder.create_slide()
    builder.add_header(s48, "Project Timeline & Research Roadmap", category="PROJECT ROADMAP",
                       subtitle="Realistic milestone schedule from production setup to dataset completion, field tests, and paper submission.")
    
    milestones = [
        {"date": "NOV 2026", "status": "COMPLETED ✓", "accent": SUCCESS_GREEN,
         "title": "Core System Deployed",
         "items": [
             "FastAPI & PostgreSQL deployed to live VPS.",
             "Next.js admin console & verification queue built.",
             "Flutter app runs on real devices with offline Hive.",
             "TOPTW optimizer passing all unit test suites."
         ]},
        {"date": "JAN 2027", "status": "UPCOMING", "accent": MARIGOLD,
         "title": "Dataset v0 & Annotation",
         "items": [
             "Pilot annotation of 500 posts completed.",
             "Inter-annotator agreement validated (κ >= 0.70).",
             "Gold test set frozen and author-grouped.",
             "Baseline models (TF-IDF, mBERT) trained."
         ]},
        {"date": "APR 2027", "status": "PLANNED", "accent": PRIMARY,
         "title": "M1–M5 Training & Eval",
         "items": [
             "Full 5,000 post corpus annotated in Label Studio.",
             "XLM-RoBERTa + CRF (M1) and classifier (M2) trained.",
             "LightGBM models (M3, M4, M5) evaluated.",
             "ONNX int8 models exported to production."
         ]},
        {"date": "MAY 2027", "status": "PLANNED", "accent": MID_GREEN,
         "title": "Field Ground-Truthing",
         "items": [
             "Field validation trip to Swat & Galiyat.",
             "GPS trace verification for Model M4.",
             "Interviews with 10+ local mountain guides.",
             "Usability testing (SUS survey) with 30 travelers."
         ]},
        {"date": "JUN 2027", "status": "PLANNED", "accent": DARK_GREEN,
         "title": "Paper & Final Defense",
         "items": [
             "Draft of Paper 1 submitted to target workshop.",
             "Complete system demonstration to FYP committee.",
             "Final project documentation and open-source release."
         ]}
    ]
    
    col_w = Inches(2.2)
    for idx, ms in enumerate(milestones):
        mx = Inches(0.8) + (idx * Inches(2.38))
        card = builder.add_card(s48, mx, Inches(1.8), col_w, Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
        
        strip = s48.shapes.add_shape(MSO_SHAPE.RECTANGLE, mx, Inches(1.8), col_w, Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = ms["accent"]
        strip.line.fill.background()
        
        builder.add_badge(s48, mx + Inches(0.12), Inches(2.05), Inches(1.9), Inches(0.28),
                          ms["status"], bg_color=MIST, text_color=ms["accent"])
        
        tb = s48.shapes.add_textbox(mx + Inches(0.12), Inches(2.45), col_w - Inches(0.24), Inches(4.0))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = ms["date"]
        p.font.name = FONT_HEADING
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        p_t = tf.add_paragraph()
        p_t.text = ms["title"]
        p_t.font.name = FONT_BODY
        p_t.font.size = Pt(9.5)
        p_t.font.bold = True
        p_t.font.color.rgb = ms["accent"]
        
        tf.add_paragraph()
        for item in ms["items"]:
            pi = tf.add_paragraph()
            pi.text = f"• {item}"
            pi.font.name = FONT_BODY
            pi.font.size = Pt(8.5)
            pi.font.color.rgb = INK

    builder.add_footer(s48, 48, total_slides)
    builder.set_notes(s48, "Ali Akbar",
        "Slide 48 maps out our execution timeline leading to our final degree defense in June 2027. We are on schedule: our complete backend, admin panel, and mobile architectures were deployed in November 2026. In January 2027, we complete our pilot annotation round of 500 posts and freeze our test set. In April 2027, models M1 through M5 will complete training and ONNX deployment. In May, our team conducts a formal field validation trip to Swat and Galiyat to gather ground-truth GPS traces. Finally, in June 2027, we will submit our research paper and present our final project defense.")

    # ==========================================================================
    # SLIDE 49: Risk Management & Technical Mitigations
    # ==========================================================================
    s49 = builder.create_slide()
    builder.add_header(s49, "Risk Management & Technical Mitigations", category="RISK GOVERNANCE",
                       subtitle="Proactive identification of engineering, data, and environmental risks with concrete mitigations.")
    
    headers = ["Identified Risk Category", "Specific Technical Threat", "Built-In Engineering Mitigation", "Contingency Plan"]
    rows = [
        ["Data Scraping Limits", "Social platforms restrict automated API scraping or block IPs.", "Hybrid ethical ingestion: official YouTube Data API + manual blog curation + user app submissions.", "Supplement training corpus with rule-generated templates and LLM-synthesized weak labels."],
        ["Limited Gold Data", "5,000 posts is a small dataset for training deep transformers.", "Use multilingual XLM-RoBERTa transfer learning; pre-training on Roman-Urdu Wikipedia; weak labels.", "Enforce active learning in Label Studio; pre-annotation reduces labeling time by 40%."],
        ["Fake / Dangerous Spots", "Social posts promote unsafe cliff paths or fabricated locations.", "Model M3 credibility scoring with monotone constraints + 5-point human verification checklist.", "Only verified spots ever shown to users; unverified spots strictly isolated from app."],
        ["Mountain Cellular Outages", "Complete loss of mobile connectivity in northern valleys.", "Offline-first architecture with Hive NoSQL; cached vector map tiles; offline sync queue.", "Itinerary bundles pre-downloaded to device; full functionality in airplane mode."],
        ["Scope Creep", "Attempting too many features across all Pakistan regions.", "Strictly scoped MVP to 2 regions (Swat and Murree); freeze Phase 2 features (group chat, live-share).", "Maintain disciplined focus on our 2 novel research contributions."],
        ["LLM Hallucination Risk", "Language models hallucinating non-existent mountain routes.", "LLMs are strictly excluded from generating coordinates, itineraries, or travel routes.", "Pure Python mathematical TOPTW solver guarantees 100% spatial and temporal constraint satisfaction."]
    ]
    
    col_widths = [Inches(1.8), Inches(2.9), Inches(4.3), Inches(2.733)]
    builder.add_table(s49, Inches(0.8), Inches(1.8), Inches(11.733), Inches(4.8), headers, rows, col_widths=col_widths, font_size=8.5)

    builder.add_footer(s49, 49, total_slides)
    builder.set_notes(s49, "Hassaan Khalid",
        "Slide 49 outlines our risk management matrix. We have anticipated every point of failure. If social media APIs restrict scraping, our hybrid ingestion relies on the official YouTube API and manual blog collection. If annotated data is limited, we leverage pre-trained multilingual transformers and weak labeling. If users submit dangerous spots, our monotonic credibility model and 5-point checklist catch them before they ever reach a traveler. If cellular coverage drops, our offline Hive cache takes over. And by restricting our MVP strictly to Swat and Murree while banning LLMs from route planning, we prevent both scope creep and spatial hallucinations.")

    # ==========================================================================
    # SLIDE 50: Research Paper Plan, Conclusion & Project Defense
    # ==========================================================================
    s50 = builder.create_slide()
    builder.add_header(s50, "Research Paper Plan & Defense Summary", category="PROJECT CONCLUSION",
                       subtitle="Why Unmapped satisfies every requirement for Final Year Project approval today.")
    
    # Left Card: Research Paper Details
    c1 = builder.add_card(s50, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8), bg_color=WHITE, border_color=BORDER_COLOR)
    builder.add_badge(s50, Inches(1.1), Inches(2.05), Inches(2.2), Inches(0.28), "PLANNED RESEARCH PAPER", bg_color=MIST, text_color=PRIMARY)
    
    tb1 = s50.shapes.add_textbox(Inches(1.1), Inches(2.45), Inches(5.0), Inches(4.0))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
    
    p = tf1.paragraphs[0]
    p.text = "Paper 1 Working Title:"
    p.font.name = FONT_HEADING
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    p_title = tf1.add_paragraph()
    p_title.text = '"Discovering and Verifying Hidden Tourist Spots from Code-Mixed Urdu/Roman-Urdu Social Media in Data-Scarce Mountain Regions"'
    p_title.font.name = FONT_HEADING
    p_title.font.size = Pt(11.5)
    p_title.font.bold = True
    p_title.font.color.rgb = MARIGOLD
    
    tf1.add_paragraph()
    paper_details = [
        "Target Venues: ACL Workshop on Low-Resource NLP / WNUT, ACM SIGSPATIAL LocalRec, PeerJ Computer Science, IEEE Access, or local IEEE/NUST conferences.",
        "Primary Contribution: The first annotated Roman-Urdu tourism corpus, an informal spatial resolver, and experimental benchmark E1–E6.",
        "Second Planned Paper: Learned mountain travel-time correction and stability-preserving re-routing algorithms."
    ]
    for d in paper_details:
        pd = tf1.add_paragraph()
        pd.text = f"• {d}"
        pd.font.name = FONT_BODY
        pd.font.size = Pt(9)
        pd.font.color.rgb = INK

    # Right Card: 4 Reasons to Approve Unmapped
    c2 = builder.add_card(s50, Inches(6.8), Inches(1.8), Inches(5.733), Inches(4.8), bg_color=DARK_CARD_BG, border_color=MID_GREEN)
    builder.add_badge(s50, Inches(7.1), Inches(2.05), Inches(2.6), Inches(0.28), "PROJECT DEFENSE SUMMARY", bg_color=DARK_GREEN, text_color=MARIGOLD)
    
    tb2 = s50.shapes.add_textbox(Inches(7.1), Inches(2.45), Inches(5.1), Inches(4.0))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    
    p = tf2.paragraphs[0]
    p.text = "4 Reasons to Approve Unmapped Today:"
    p.font.name = FONT_HEADING
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    reasons = [
        ("1. Real Problem, Real Need:", "Solves a critical national tourism bottleneck: uncovering invisible mountain gems while preventing deadly strandings."),
        ("2. Genuine Research Gap:", "Provides the first low-resource code-mixed tourism dataset and spatial resolver, targeting a published academic paper."),
        ("3. Self-Trained Machine Learning:", "Zero API wrapping. Features 5 self-trained ML models (M1–M5) with formal evaluation metrics and ONNX export."),
        ("4. Proven Execution & Deliverability:", "The system is already live with 75 API tests, 31 app tests, active VPS deployments, and comprehensive documentation.")
    ]
    for title, desc in reasons:
        pr = tf2.add_paragraph()
        pr.text = f"{title} {desc}"
        pr.font.name = FONT_BODY
        pr.font.size = Pt(9.5)
        pr.font.color.rgb = MIST
        
    p_qa = tf2.add_paragraph()
    p_qa.text = "\nThank you! We welcome questions from the evaluation committee."
    p_qa.font.name = FONT_HEADING
    p_qa.font.size = Pt(11)
    p_qa.font.bold = True
    p_qa.font.color.rgb = MARIGOLD

    builder.add_footer(s50, 50, total_slides)
    builder.set_notes(s50, "All Team Members (Hassaan Khalid closing)",
        "Respected supervisor Sir Summair raza and members of the evaluation committee, we conclude our presentation by reiterating why Unmapped deserves approval today. First, it addresses an authentic national challenge, bringing invisible tourism data to light while protecting traveler safety. Second, it targets a genuine academic research gap with a publication-ready paper plan. Third, it is completely free of API wrapping: our routing relies on a mathematical TOPTW solver and our intelligence is driven by five self-trained models. And fourth, our team has proven our ability to deliver by building a live system with over 130 passing tests. For defense backup: if asked 'Isn't this just ChatGPT?', we answer that LLMs fail 99.4% of travel constraints. If asked 'Where does data come from?', we cite our ethical multi-source corpus. If asked 'Can you finish in time?', our production VPS is already live. We now invite your questions.")

    # ==========================================================================
    # SAVE PRESENTATION
    # ==========================================================================
    output_filename = "Unmapped-FYP-Approval.pptx"
    output_path = os.path.join(os.path.dirname(__file__), output_filename)
    builder.prs.save(output_path)
    print(f"Successfully generated {total_slides} slides to: {output_path}")
    
    # Also copy to root workspace for easy access
    root_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", output_filename))
    builder.prs.save(root_path)
    print(f"Successfully copied presentation to root: {root_path}")
    return output_path, root_path

if __name__ == "__main__":
    build_presentation()

