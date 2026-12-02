"""
inject_notes.py
Injects professional presenter notes into the 25 compiled PptxGenJS slides.
"""

import os
import pptx

notes_data = [
    # Slide 1: Cover
    ("All Team Members (Hassaan Khalid opening)",
     "Good morning respected supervisor Sir Summair raza and evaluation panel. We present Unmapped, a software and spatial AI platform uncovering Pakistan's unmapped mountain tourism. I am Hassaan Khalid, leading mobile and backend systems; Ehtisham Haider leads administrative governance and spatial verification; Ali Akbar leads machine learning research. We will demonstrate a working system solving real problems with self-trained models."),

    # Slide 2: Agenda
    ("Hassaan Khalid",
     "Our presentation covers four concise sections: the real-world tourism failure and market gap; our software architecture and live apps; our five self-trained machine learning models and research benchmarks; and our mathematical optimizer, Murree safety protocols, and live deployment status."),

    # Slide 3: Malam Jabba to Zero Point
    ("Hassaan Khalid",
     "While in Malam Jabba, our team discovered 'Zero Point' via a local resident—a stunning natural ridge completely missing from Google Maps. Searching online revealed hundreds of Roman-Urdu posts describing it informally. This sparked our research: unlocking Pakistan's informal destination knowledge using machine learning and spatial modeling."),

    # Slide 4: 4 Critical Mountain Tourism Pain Points
    ("Hassaan Khalid",
     "Mountain travel in Pakistan faces four critical hurdles: unmapped local knowledge trapped in social text; flatland travel time calculations that underestimate mountain drives by 200%; fatal hazard communication gaps seen in the Murree 2022 disaster; and deep-valley cellular blackouts requiring offline architecture."),

    # Slide 5: Market Reality Check
    ("Hassaan Khalid",
     "We do not claim to be the 'first AI travel planner'. Products like Travel.pk and Wonderplan generate basic itineraries, but lack local-language discovery, unmapped places, and mountain speed realism. Unmapped's true novelty lies in code-mixed social mining and mountain-aware constraint optimization."),

    # Slide 6: 4 Core Pillars
    ("Hassaan Khalid",
     "Unmapped operates across four integrated pillars: Discover mines code-mixed social text; Plan generates feasible multi-day trips in 0.05 seconds; Re-route allows instant schedule swaps while preserving favorite places; and Stay Safe enforces verified-only spots, safety tiers, and offline emergency support."),

    # Slide 7: Research Gaps G1–G5
    ("Ali Akbar",
     "Our research addresses five distinct academic gaps: the lack of developing-country mountain itinerary benchmarks, code-mixed Roman-Urdu POI discovery, informal spatial geocoding with error bounds, learned mountain travel-time correction, and calibrated social spot credibility with human moderation."),

    # Slide 8: Not an API Wrapper, Not ChatGPT
    ("Hassaan Khalid",
     "ICML 2024 proved that GPT-4 fails 99.4% of travel planning constraints. LLMs hallucinate mountain routes and cannot produce valid spatial coordinates. In Unmapped, LLMs never route trips. We use our own pure Python TOPTW solver and five self-trained models served on our backend CPU."),

    # Slide 9: Team Ownership & Stack
    ("All Team Members",
     "Our engineering ownership is strictly partitioned: Hassaan owns the Flutter app, FastAPI monolith, and TOPTW solver; Ehtisham leads the Next.js 15 admin portal and satellite verification; Ali owns the M1–M5 training pipelines, dataset curation, and paper benchmarks. The entire backend is already live."),

    # Slide 10: End-to-End System Architecture
    ("Hassaan Khalid",
     "Our architecture links Flutter mobile clients and Next.js admin consoles to an asynchronous FastAPI backend. PostgreSQL and PostGIS manage spatial geometry queries, Redis handles caching, and a self-hosted OSRM engine routes mountain road networks, supported by our offline ML ingestion pipeline."),

    # Slide 11: Section Divider: Mobile App Experience
    ("Hassaan Khalid",
     "I will now walk through the mobile application experience. Built in Flutter with Riverpod and Hive, the app is engineered specifically for rugged mountain environments where cellular coverage frequently drops to zero."),

    # Slide 12: Mobile Discovery, Maps & Check-in
    ("Hassaan Khalid",
     "Travelers explore verified hidden spots marked by distinct marigold pins. PostGIS spatial radar queries discover spots within 10 km. To guarantee review authenticity, our geofenced check-in system requires physical GPS proximity within 500 meters before reviews can be submitted."),

    # Slide 13: Mobile Itinerary Optimizer & Re-route
    ("Hassaan Khalid",
     "The hero itinerary view displays time-stamped daily stop cards with corrected mountain travel times from Model M4. If a traveler wants to alter their day, a single tap preserves locked favorites while instantly swapping unwanted stops in 50 milliseconds."),

    # Slide 14: Mobile Offline Vault & Emergency Hub
    ("Hassaan Khalid",
     "Before heading into mountain passes, travelers download complete trip packages into local Hive storage. Tested in airplane mode, full vector map navigation works without any signal. The emergency hub provides 1-tap dialers to Rescue 1122 and Motorway Police with GPS text coordinates."),

    # Slide 15: Section Divider: Admin Portal & Governance
    ("Ehtisham Haider",
     "I am Ehtisham Haider, and I will present our administrative console. To protect traveler safety, machine learning discoveries are never shown to the public until verified by human moderators using our Next.js 15 portal."),

    # Slide 16: Verification Queue & Checklist
    ("Ehtisham Haider",
     "Candidate spots land in our Verification Queue sorted by Model M3's credibility score. Moderators inspect social snippets and cross-reference satellite imagery within 200 meters. Approval requires meeting all five checklist points: dual sources, satellite verification, safety tier, season gating, and legal land checks."),

    # Slide 17: Hazard Dispatch & Audit Trail
    ("Ehtisham Haider",
     "Admins broadcast active landslides, snow blockages, and flood alerts with geographic radius polygons. When active, our PostGIS query automatically evicts any spot within 300 meters from user itineraries. Every single moderation action is immutably logged for audit compliance."),

    # Slide 18: Section Divider: AI & Machine Learning
    ("Ali Akbar",
     "I am Ali Akbar, leading AI research. We have engineered a multi-stage machine learning system comprising five custom models: from extracting named entities in noisy Roman-Urdu to predicting mountain transit times and dwell durations."),

    # Slide 19: End-to-End ML Pipeline Architecture
    ("Ali Akbar",
     "Our pipeline processes raw social posts through text normalization, extracts place spans via Model M1, classifies tourist-worthiness via Model M2, resolves informal coordinates with uncertainty bounds, clusters duplicates with HDBSCAN, and ranks candidates for human review using Model M3."),

    # Slide 20: Models M1 & M2: NER & Classifier
    ("Ali Akbar",
     "Model M1 utilizes an XLM-RoBERTa encoder with a CRF layer to extract PLACE, ANCHOR, and ROUTE_HINT spans across all script variants. Model M2 combines text embeddings with nine tabular spatial features in a multi-task network to identify genuine hidden spots while filtering commercial noise."),

    # Slide 21: Models M3, M4 & M5: Credibility & Physics
    ("Ali Akbar",
     "Model M3 uses monotone LightGBM to ensure additional author mentions never decrease credibility. Model M4 corrects OSRM flatland driving times using real GPS slope factors, targeting a 30% MAPE reduction. Model M5 predicts realistic dwell durations based on spot category and traveler pace."),

    # Slide 22: Data Ingestion & Leakage Defense
    ("Ali Akbar",
     "We practice ethical data ingestion using the official YouTube Data API and hashed author handles. Annotation is managed in Label Studio requiring an inter-annotator Cohen's kappa of at least 0.70. Our 70/10/20 author-grouped splits guarantee zero data leakage between train and test sets."),

    # Slide 23: Production Progress & Deliverability
    ("Hassaan Khalid",
     "Unmapped is not a concept—it is a live system. We have 75 automated API tests, 31 mobile tests, and 30 ML tests passing. Our backend and Next.js admin consoles are active with automatic HTTPS, deployed via GitHub Actions CI/CD on our dedicated VPS."),

    # Slide 24: Project Timeline & Roadmap
    ("Ali Akbar",
     "Our roadmap is on schedule: core systems were deployed in November 2026. In January 2027, our 500-post pilot dataset and frozen test set will be finalized. M1–M5 model training completes in April, followed by field ground-truthing in May, and paper submission and defense in June 2027."),

    # Slide 25: Closing Defense & Q&A
    ("All Team Members",
     "In conclusion, Unmapped deserves project approval today because it solves an authentic national tourism challenge, addresses a defensible research gap, uses five self-trained models with zero API wrappers, and is backed by a functioning production system. We welcome the committee's questions.")
]

def main():
    target_files = [
        os.path.join(os.path.dirname(__file__), "output", "Unmapped-FYP-Approval.pptx"),
        os.path.join(os.path.dirname(__file__), "..", "..", "Unmapped-FYP-Approval.pptx"),
        os.path.join(os.path.dirname(__file__), "..", "Unmapped-FYP-Deck.pptx")
    ]

    for fpath in target_files:
        if not os.path.exists(fpath):
            continue
        try:
            prs = pptx.Presentation(fpath)
            for idx, slide in enumerate(prs.slides):
                if idx < len(notes_data):
                    presenter, note_text = notes_data[idx]
                    notes_slide = slide.notes_slide
                    tf = notes_slide.notes_text_frame
                    tf.text = f"PRESENTER: {presenter}\n\n{note_text}"
            prs.save(fpath)
            print(f"Successfully injected speaker notes into: {fpath}")
        except Exception as e:
            print(f"Warning: could not inject into {fpath}: {e}")

if __name__ == "__main__":
    main()

