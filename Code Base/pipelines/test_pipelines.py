from hazard_advisories import parse


def test_parse_ndma_style_advisory():
    drafts = parse("NDMA: Heavy snowfall expected; Murree and Nathia Gali roads may be closed. Avoid travel.")
    titles = {d["title"] for d in drafts}
    assert any("Murree" in t for t in titles)
    assert all(d["severity"] == "danger" for d in drafts)
    assert drafts[0]["type"] == "snow"
