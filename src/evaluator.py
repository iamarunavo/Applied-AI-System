from typing import Dict, List, Tuple


def compute_confidence(
    results: List[Tuple[Dict, float, str]],
    parsed_profile: Dict,
) -> Tuple[float, str]:
    """Compute a session confidence score in [0.0, 1.0] based on three signals.

    Factors:
      1. Score margin between #1 and #2 result (wider = more certain)
      2. Signals matched — how many profile fields were explicitly parsed
      3. Genre hit — whether the top result's genre matches the parsed genre

    Returns (float, label_string) e.g. (0.82, "High (0.82)")
    """
    if not results:
        return 0.0, "Low (0.00)"

    top_score = results[0][1]
    second_score = results[1][1] if len(results) > 1 else 0.0
    margin = top_score - second_score
    # 0.20 gap maps to full margin confidence
    margin_score = min(1.0, margin * 5.0)

    # Count explicitly detected profile fields
    signals = 0
    if parsed_profile.get("genre") is not None:
        signals += 1
    if parsed_profile.get("mood") is not None:
        signals += 1
    if parsed_profile.get("energy", 0.5) != 0.5:
        signals += 1
    if parsed_profile.get("likes_acoustic") is not None:
        signals += 1
    signal_score = signals / 4.0

    # Bonus when top result genre matches the parsed genre
    top_genre = results[0][0].get("genre")
    parsed_genre = parsed_profile.get("genre")
    genre_hit = 1.0 if (parsed_genre and top_genre == parsed_genre) else 0.0

    confidence = round(
        min(1.0, max(0.0, 0.4 * margin_score + 0.4 * signal_score + 0.2 * genre_hit)),
        2,
    )

    if confidence >= 0.7:
        label = "High"
    elif confidence >= 0.45:
        label = "Medium"
    else:
        label = "Low"

    return confidence, f"{label} ({confidence:.2f})"
