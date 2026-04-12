from typing import List, Dict, Tuple, Optional 
from dataclasses import dataclass

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        # TODO: Implement recommendation logic
        return self.songs[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        # TODO: Implement explanation logic
        return "Explanation placeholder"

def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file.
    Required by src/main.py
    """
    import csv

    float_fields = {"energy", "valence", "danceability", "acousticness", "tempo_bpm"}
    int_fields = {"id"}

    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            songs = []
            for row in reader:
                song = {}
                for key, value in row.items():
                    if key in int_fields:
                        song[key] = int(value)
                    elif key in float_fields:
                        song[key] = float(value)
                    else:
                        song[key] = value
                songs.append(song)
            return songs
    except FileNotFoundError:
        print(f"Error: Could not find song data at '{csv_path}'.")
        return []

TEMPO_MIN = 40.0
TEMPO_MAX = 200.0

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Return a weighted score in [0.0, 1.0] and a list of per-signal reason strings for one song."""
    reasons = []

    # Genre match (weight: 0.175 — halved from 0.35 to test energy sensitivity)
    if song["genre"] == user_prefs["genre"]:
        genre_score = 1.0
        reasons.append(f"Genre match: {song['genre']}")
    else:
        genre_score = 0.0
        reasons.append(f"Genre mismatch: song is {song['genre']}, you prefer {user_prefs['genre']}")

    # Mood match (weight: 0.25)
    if song["mood"] == user_prefs["mood"]:
        mood_score = 1.0
        reasons.append(f"Mood match: {song['mood']}")
    else:
        mood_score = 0.0
        reasons.append(f"Mood mismatch: song is {song['mood']}, you prefer {user_prefs['mood']}")

    # Energy proximity (weight: 0.40 — doubled from 0.20 to test energy sensitivity)
    target_energy = float(user_prefs["energy"])
    song_energy = float(song["energy"])
    energy_score = 1.0 - abs(song_energy - target_energy)
    energy_diff = abs(song_energy - target_energy)
    if energy_diff <= 0.10:
        reasons.append(f"Energy close: song={song_energy:.2f}, target={target_energy:.2f}")
    else:
        reasons.append(f"Energy off: song={song_energy:.2f}, target={target_energy:.2f} (diff={energy_diff:.2f})")

    # Acoustic match (weight: 0.12)
    acoustic_target = 0.8 if user_prefs["likes_acoustic"] else 0.2
    song_acousticness = float(song["acousticness"])
    acoustic_score = 1.0 - abs(song_acousticness - acoustic_target)
    reasons.append(
        f"Acousticness: song={song_acousticness:.2f}, "
        f"target={'0.8 (acoustic)' if user_prefs['likes_acoustic'] else '0.2 (electronic)'}"
    )

    # Tempo proximity (weight: 0.055 — trimmed from 0.08 to keep weights summing to 1.0)
    norm_tempo = (float(song["tempo_bpm"]) - TEMPO_MIN) / (TEMPO_MAX - TEMPO_MIN)
    tempo_score = 1.0 - abs(norm_tempo - target_energy)
    reasons.append(
        f"Tempo: {song['tempo_bpm']} BPM (normalized={norm_tempo:.2f}, target={target_energy:.2f})"
    )

    # Weighted sum  (0.175 + 0.25 + 0.40 + 0.12 + 0.055 = 1.000)
    score = (
        0.175 * genre_score
        + 0.25 * mood_score
        + 0.40 * energy_score
        + 0.12 * acoustic_score
        + 0.055 * tempo_score
    )
    score = max(0.0, min(1.0, score))

    return score, reasons

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Score every song, sort by score descending, and return the top-k as (song, score, explanation) tuples."""
    scored = [
        (song, score, " | ".join(reasons))
        for song in songs
        for score, reasons in [score_song(user_prefs, song)]
    ]

    return sorted(scored, key=lambda x: x[1], reverse=True)[:k]
