import difflib
from typing import Dict, Optional

GENRES = [
    "bossa nova", "bedroom pop", "indie pop", "hip-hop",  # multi-word first
    "pop", "lofi", "rock", "ambient", "jazz", "synthwave",
    "classical", "EDM", "R&B", "folk", "blues", "metal", "chillwave",
    "soul", "country", "electronic", "reggae", "alternative", "punk", "trap",
]

MOODS = [
    "melancholic", "nostalgic", "romantic", "peaceful", "uplifting", "euphoric",
    "focused", "intense", "dreamy",
    "happy", "chill", "relaxed", "moody", "dark", "sad",
]

HIGH_ENERGY_WORDS = {
    "energetic", "intense", "workout", "pump", "powerful", "fast", "hard",
    "heavy", "aggressive", "loud", "epic", "driving", "hype", "party",
    "club", "rave", "running", "gym", "explosive", "banging",
}

LOW_ENERGY_WORDS = {
    "chill", "calm", "slow", "relax", "relaxed", "quiet", "gentle", "soft",
    "peaceful", "lazy", "mellow", "easy", "sleepy", "cozy", "ambient",
    "soothing", "meditate", "meditation", "wind down", "sleep", "rest",
}

ACOUSTIC_WORDS = {
    "acoustic", "unplugged", "piano", "guitar", "folk", "raw",
    "natural", "organic", "fingerpick", "ukulele", "violin", "strings",
}

ELECTRONIC_WORDS = {
    "electronic", "synth", "edm", "digital", "electric",
    "techno", "house", "bass", "beat", "beats", "trap", "rave",
}


def parse_query(text: str) -> Dict:
    """Convert a free-text query into a user preferences dict.

    Returns:
        dict with keys: genre (str|None), mood (str|None),
        energy (float), likes_acoustic (bool|None)
    """
    lower = text.lower()
    words = set(lower.split())

    # Genre — check multi-word phrases first (sorted longest-first), then single words
    detected_genre: Optional[str] = None
    for genre in GENRES:
        if genre.lower() in lower:
            detected_genre = genre
            break
    if not detected_genre:
        # Fuzzy single-word fallback
        for word in lower.split():
            matches = difflib.get_close_matches(word, GENRES, n=1, cutoff=0.75)
            if matches:
                detected_genre = matches[0]
                break

    # Mood
    detected_mood: Optional[str] = None
    for mood in MOODS:
        if mood in lower:
            detected_mood = mood
            break
    if not detected_mood:
        for word in lower.split():
            matches = difflib.get_close_matches(word, MOODS, n=1, cutoff=0.80)
            if matches:
                detected_mood = matches[0]
                break

    # Energy
    target_energy: Optional[float] = None
    if words & HIGH_ENERGY_WORDS:
        target_energy = 0.85
    elif words & LOW_ENERGY_WORDS:
        target_energy = 0.30

    # Acoustic preference
    likes_acoustic: Optional[bool] = None
    if words & ACOUSTIC_WORDS:
        likes_acoustic = True
    elif words & ELECTRONIC_WORDS:
        likes_acoustic = False

    return {
        "genre": detected_genre,
        "mood": detected_mood,
        "energy": target_energy if target_energy is not None else 0.5,
        "likes_acoustic": likes_acoustic,
    }
