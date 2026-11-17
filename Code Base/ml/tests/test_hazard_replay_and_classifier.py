from unmapped_ml.classifier.hidden_spot_classifier import HiddenSpotClassifier
from unmapped_ml.geocode.cross_script import CrossScriptLinker
from unmapped_ml.hazard_replay.evaluator import HazardReplayEngine
from unmapped_ml.hazard_replay.road_status_classifier import RoadStatusClassifier


def test_road_status_classifier_urdu():
    clf = RoadStatusClassifier()

    # Urdu closed text
    res = clf.predict("مری ایکسپریس وے شدید برفباری کی وجہ سے مکمل بند ہے")
    assert res.status == "closed"
    assert res.hazard_type == "snow"
    assert res.severity == "danger"
    assert res.recommended_action == "block"
    assert res.corridor == "Murree Expressway"

    # Urdu clear / open text
    res_open = clf.predict("ملم جبہ روڈ ہر قسم کی ٹریفک کے لیے بالکل کھلی اور صاف ہے")
    assert res_open.status == "open"
    assert res_open.recommended_action == "normal"
    assert res_open.corridor == "Malam Jabba Road"


def test_road_status_classifier_roman_urdu():
    clf = RoadStatusClassifier()

    # Roman Urdu flood text
    res_flood = clf.predict(
        "Swat river me sailab aya hua hai, Bahrain Kalam highway bridge damage hone se road block hai"
    )
    assert res_flood.status == "closed"
    assert res_flood.hazard_type == "flood"
    assert res_flood.severity == "danger"
    assert res_flood.recommended_action == "block"
    assert res_flood.corridor == "Bahrain-Kalam Highway"

    # Roman Urdu restricted / chains text
    res_ice = clf.predict(
        "Murree road khuli hai lekin black ice bohat zyada hai, sirf tire chains wali gariyan enter ho sakti hn"
    )
    assert res_ice.status == "restricted"
    assert res_ice.hazard_type == "ice"
    assert res_ice.recommended_action == "require_4x4"


def test_road_status_negation_handling():
    clf = RoadStatusClassifier()

    # "road band nahi hai" should NOT be classified as closed
    res = clf.predict("Malam Jabba rasta band nahi hai, tourists ja rahe hain")
    assert res.status == "open"
    assert res.recommended_action == "normal"


def test_hazard_replay_engine_backtest():
    engine = HazardReplayEngine()
    results = engine.run_replay()

    # NLP accuracy should be high (> 85%) on historical corpus
    assert results.nlp_accuracy >= 0.85
    assert results.nlp_macro_f1 >= 0.80

    # AI policy should eliminate hazard violations compared to unaware planner
    assert results.unmapped_ai.hazard_violations == 0
    assert results.hazard_unaware.hazard_violations > 0

    # Blanket ban has high unnecessary cancellations; AI policy has 0 or minimal
    assert results.blanket_ban.unnecessary_cancellation_rate > 20.0
    assert results.unmapped_ai.unnecessary_cancellations == 0


def test_hidden_spot_classifier_m2():
    clf = HiddenSpotClassifier()

    # Offbeat spot
    res_hidden = clf.predict(
        name="Zero Point Malam Jabba",
        description="A quiet remote spot through village paths, peaceful with no crowds, local guide needed",
        access_difficulty=4,
        distance_to_highway_m=3500.0,
    )
    assert res_hidden.is_hidden is True
    assert res_hidden.hidden_probability > 0.60
    assert res_hidden.exclusivity_score > 0.2

    # Commercial spot
    res_commercial = clf.predict(
        name="Mall Road Murree",
        description="Main commercial street full of hotels, shopping bazaar, heavy tourist crowd and food street",
        access_difficulty=1,
        distance_to_highway_m=50.0,
    )
    assert res_commercial.is_hidden is False
    assert res_commercial.hidden_probability < 0.40
    assert res_commercial.commercial_score > 0.5


def test_cross_script_linker():
    linker = CrossScriptLinker()

    # Urdu to Roman link: "زیرو پوائنٹ" ↔ "Zero Point"
    res1 = linker.link("زیرو پوائنٹ", "Zero Point")
    assert res1.is_match is True
    assert res1.confidence >= 0.75

    # "ملم جبہ" ↔ "Malam Jabba"
    res2 = linker.link("ملم جبہ", "Malam Jabba")
    assert res2.is_match is True

    # "Nathia Gali" ↔ "Nathiagali"
    res3 = linker.link("Nathia Gali", "Nathiagali")
    assert res3.is_match is True

    # Spatial rejection: Same name in different valleys
    coord_swat = (34.77, 72.36)
    coord_murree = (33.90, 73.39)
    res_spatial = linker.link("Zero Point", "Zero Point", coord1=coord_swat, coord2=coord_murree)
    assert res_spatial.is_match is False  # Rejected because > 8 km apart
