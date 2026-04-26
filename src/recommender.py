from typing import List, Dict, Tuple
from dataclasses import dataclass


@dataclass
class Song:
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
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool


class Recommender:
    """OOP wrapper around the functional recommendation core."""

    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        user_prefs = {
            "genre": user.favorite_genre,
            "mood": user.favorite_mood,
            "energy": user.target_energy,
            "likes_acoustic": user.likes_acoustic,
        }
        scored = []
        for song in self.songs:
            song_dict = {
                "genre": song.genre,
                "mood": song.mood,
                "energy": song.energy,
                "acousticness": song.acousticness,
                "tempo_bpm": song.tempo_bpm,
            }
            score, _ = score_song(user_prefs, song_dict)
            scored.append((song, score))

        scored.sort(key=lambda x: x[1], reverse=True)

        result: List[Song] = []
        genre_count: Dict[str, int] = {}
        for song, _ in scored:
            count = genre_count.get(song.genre, 0)
            if count < 2:
                result.append(song)
                genre_count[song.genre] = count + 1
            if len(result) == k:
                break
        return result

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        user_prefs = {
            "genre": user.favorite_genre,
            "mood": user.favorite_mood,
            "energy": user.target_energy,
            "likes_acoustic": user.likes_acoustic,
        }
        song_dict = {
            "genre": song.genre,
            "mood": song.mood,
            "energy": song.energy,
            "acousticness": song.acousticness,
            "tempo_bpm": song.tempo_bpm,
        }
        score, reasons = score_song(user_prefs, song_dict)
        return f"Score: {score:.2f} | " + " | ".join(reasons)


def load_songs(csv_path: str) -> List[Dict]:
    """Load songs from CSV. Numeric fields are cast to float/int; all others remain strings."""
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
    """Return a weighted score in [0.0, 1.0] and per-signal reason strings for one song.

    Supports None for genre/mood/likes_acoustic in user_prefs (treated as neutral).
    """
    reasons = []

    # Genre match (weight: 0.175) — None → neutral 0.5
    genre_val = user_prefs.get("genre")
    if genre_val is None:
        genre_score = 0.5
        reasons.append("Genre: not specified")
    elif song["genre"] == genre_val:
        genre_score = 1.0
        reasons.append(f"Genre match: {song['genre']}")
    else:
        genre_score = 0.0
        reasons.append(f"Genre mismatch: song is {song['genre']}, you prefer {genre_val}")

    # Mood match (weight: 0.25) — None → neutral 0.5
    mood_val = user_prefs.get("mood")
    if mood_val is None:
        mood_score = 0.5
        reasons.append("Mood: not specified")
    elif song["mood"] == mood_val:
        mood_score = 1.0
        reasons.append(f"Mood match: {song['mood']}")
    else:
        mood_score = 0.0
        reasons.append(f"Mood mismatch: song is {song['mood']}, you prefer {mood_val}")

    # Energy proximity (weight: 0.40)
    target_energy = float(user_prefs["energy"])
    song_energy = float(song["energy"])
    energy_score = 1.0 - abs(song_energy - target_energy)
    energy_diff = abs(song_energy - target_energy)
    if energy_diff <= 0.10:
        reasons.append(f"Energy close: song={song_energy:.2f}, target={target_energy:.2f}")
    else:
        reasons.append(
            f"Energy off: song={song_energy:.2f}, target={target_energy:.2f} (diff={energy_diff:.2f})"
        )

    # Acoustic match (weight: 0.12) — None → neutral target 0.5
    likes_acoustic = user_prefs.get("likes_acoustic")
    if likes_acoustic is None:
        acoustic_target = 0.5
        acoustic_label = "0.5 (unspecified)"
    elif likes_acoustic:
        acoustic_target = 0.8
        acoustic_label = "0.8 (acoustic)"
    else:
        acoustic_target = 0.2
        acoustic_label = "0.2 (electronic)"
    song_acousticness = float(song["acousticness"])
    acoustic_score = 1.0 - abs(song_acousticness - acoustic_target)
    reasons.append(f"Acousticness: song={song_acousticness:.2f}, target={acoustic_label}")

    # Tempo proximity (weight: 0.055)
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


def recommend_songs(
    user_prefs: Dict, songs: List[Dict], k: int = 5
) -> List[Tuple[Dict, float, str]]:
    """Score songs, apply diversity rule (max 2 per genre), return top-k tuples."""
    scored = [
        (song, score, " | ".join(reasons))
        for song in songs
        for score, reasons in [score_song(user_prefs, song)]
    ]
    scored.sort(key=lambda x: x[1], reverse=True)

    result: List[Tuple[Dict, float, str]] = []
    genre_count: Dict[str, int] = {}
    for item in scored:
        genre = item[0]["genre"]
        count = genre_count.get(genre, 0)
        if count < 2:
            result.append(item)
            genre_count[genre] = count + 1
        if len(result) == k:
            break
    return result
