from src.parser import parse_query


def test_parse_jazz_chill():
    profile = parse_query("chill jazzy rainy Sunday")
    assert profile["genre"] == "jazz"
    assert profile["mood"] == "chill"


def test_parse_high_energy():
    profile = parse_query("intense workout pump up track")
    assert profile["energy"] > 0.5


def test_parse_low_energy():
    profile = parse_query("calm gentle relaxed music")
    assert profile["energy"] < 0.5


def test_parse_acoustic():
    profile = parse_query("acoustic guitar folk song")
    assert profile["likes_acoustic"] is True


def test_parse_electronic():
    profile = parse_query("electronic synth beat")
    assert profile["likes_acoustic"] is False


def test_parse_unknown_genre_returns_none():
    profile = parse_query("something completely unrecognizable zxqywv")
    assert profile["genre"] is None


def test_parse_case_insensitive():
    profile = parse_query("JAZZ CHILL MUSIC")
    assert profile["genre"] == "jazz"
    assert profile["mood"] == "chill"


def test_parse_empty_returns_none_fields():
    profile = parse_query("")
    assert profile["genre"] is None
    assert profile["mood"] is None
    assert isinstance(profile["energy"], float)
    assert profile["likes_acoustic"] is None


def test_parse_edm_upbeat():
    profile = parse_query("energetic EDM for a party")
    assert profile["genre"] == "EDM"
    assert profile["energy"] > 0.5


def test_parse_folk_sad():
    profile = parse_query("sad folk acoustic ballad")
    assert profile["genre"] == "folk"
    assert profile["mood"] == "sad"
    assert profile["likes_acoustic"] is True


def test_parse_returns_float_energy():
    profile = parse_query("any music")
    assert isinstance(profile["energy"], float)
    assert 0.0 <= profile["energy"] <= 1.0
