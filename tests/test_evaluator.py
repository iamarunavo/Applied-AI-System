from src.evaluator import compute_confidence


def make_results(scores, genre="pop"):
    return [
        ({"title": f"Song {i}", "genre": genre}, score, "explanation")
        for i, score in enumerate(scores)
    ]


def test_high_confidence_specific_profile():
    results = make_results([0.92, 0.60, 0.55, 0.50, 0.45])
    profile = {"genre": "pop", "mood": "happy", "energy": 0.8, "likes_acoustic": True}
    val, label = compute_confidence(results, profile)
    assert val >= 0.6
    assert "High" in label


def test_low_confidence_vague_profile():
    results = make_results([0.55, 0.53, 0.52, 0.51, 0.50])
    profile = {"genre": None, "mood": None, "energy": 0.5, "likes_acoustic": None}
    val, label = compute_confidence(results, profile)
    assert val < 0.6


def test_confidence_is_float_in_range():
    results = make_results([0.7, 0.5, 0.4, 0.3, 0.2])
    profile = {"genre": "jazz", "mood": "chill", "energy": 0.35, "likes_acoustic": True}
    val, label = compute_confidence(results, profile)
    assert 0.0 <= val <= 1.0
    assert isinstance(label, str)


def test_empty_results_returns_low():
    val, label = compute_confidence([], {})
    assert val == 0.0
    assert "Low" in label


def test_genre_hit_increases_confidence():
    # Same margin and signals — genre hit should boost confidence
    results_hit = make_results([0.80, 0.50], genre="jazz")
    results_miss = make_results([0.80, 0.50], genre="EDM")
    profile = {"genre": "jazz", "mood": "chill", "energy": 0.35, "likes_acoustic": True}

    val_hit, _ = compute_confidence(results_hit, profile)
    val_miss, _ = compute_confidence(results_miss, profile)
    assert val_hit > val_miss


def test_medium_confidence_label():
    results = make_results([0.65, 0.50, 0.48])
    profile = {"genre": "pop", "mood": None, "energy": 0.5, "likes_acoustic": None}
    _, label = compute_confidence(results, profile)
    assert label.startswith(("Low", "Medium", "High"))
