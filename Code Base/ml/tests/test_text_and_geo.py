from datetime import date

from unmapped_ml.credibility.features import candidate_features, rule_score
from unmapped_ml.data.schemas import Candidate, Post
from unmapped_ml.geocode import route_hints
from unmapped_ml.geocode.gazetteer import GazEntry, Gazetteer
from unmapped_ml.geocode.resolver import resolve
from unmapped_ml.ner import rule_extractor
from unmapped_ml.pipeline import discover
from unmapped_ml.text.normalize import dedupe, normalize, promo_score, script_of

GAZ = Gazetteer([GazEntry("Malam Jabba", 34.7997, 72.5717), GazEntry("Mingora", 34.7795, 72.3625)])


def test_normalize_roman_urdu_variants():
    assert normalize("Jhil k OPER jana hai!!! https://x.co @ali") == "jheel k upar jana hai ! !"
    assert script_of("جھیل") == "urdu" and script_of("lake") == "latin"


def test_dedupe_near_duplicates():
    texts = ["Zero point malam jabba must visit", "zero point Malam Jabba must visit!!", "Kalam is great"]
    assert dedupe(texts) == [0, 2]


def test_promo_score():
    assert promo_score("Book now 50% off DM for rates") > 0.7
    assert promo_score("beautiful lake, cold water") == 0


def test_route_hint_parsing():
    h = route_hints.parse("Malam Jabba se 20 min upar, jeep track")
    assert h.mode == "jeep" and h.uphill and h.distance_m == 20 * 250


def test_resolver_prefers_gazetteer_then_geotags_then_anchor():
    assert resolve("malam jabba", GAZ).method == "gazetteer"
    r = resolve("Zero Point", GAZ, geotags=[(34.81, 72.58), (34.82, 72.59)])
    assert r.method == "geotags" and r.uncertainty_m == 750
    r = resolve("Zero Point", GAZ, anchors=["Malam Jabba"], hint=route_hints.parse("20 min upar"))
    assert r.method == "anchor+hint" and r.lat == 34.7997


def test_rule_extractor_strips_roman_urdu_prefix():
    post = Post("p1", "ig", "Malam Jabba se 20 min upar Zero Point gaye", "a")
    names = {m.text for m in rule_extractor.extract(post, GAZ) if m.label == "PLACE"}
    assert "Zero Point" in names


def test_credibility_rule_rewards_independent_authors_and_penalises_promo():
    base = Candidate("X", 1, 1, 500, post_ids=["a"], authors={"a"}, sources={"ig"}, snippets=["nice"])
    many = Candidate(
        "X", 1, 1, 500, post_ids=list("abcd"), authors=set("abcd"), sources={"ig", "fb"}, snippets=["nice"]
    )
    promo = Candidate(
        "X", 1, 1, 500, post_ids=["a"], authors={"a"}, sources={"ig"}, snippets=["book now 50% off dm"]
    )
    d = date(2026, 11, 1)
    s = lambda c: rule_score(candidate_features(c, last_date="2026-10-01", today=d))
    assert s(many) > s(base) > s(promo)


def test_discover_merges_mentions_and_skips_known_places():
    posts = [
        Post("1", "ig", "Malam Jabba se 20 min upar Zero Point gaye", "a", geotag=None),
        Post(
            "2",
            "fb",
            "Zero point malam jabba, chairlift ke peeche se jeep track",
            "b",
            geotag=(34.817, 72.585),
        ),
        Post("3", "ig", "Mingora bazaar was fun", "c"),
    ]
    out = discover(posts, GAZ)
    zp = next(c for c in out if c["name"].lower() == "zero point")
    assert zp["distinct_authors"] == 2 and zp["lat"] is not None
    assert all("mingora" not in c["name"].lower() for c in out)
