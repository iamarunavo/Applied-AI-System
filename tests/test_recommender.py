from src.recommender import Song, UserProfile, Recommender, recommend_songs


def make_small_recommender() -> Recommender:
    songs = [
        Song(
            id=1, title="Test Pop Track", artist="Test Artist",
            genre="pop", mood="happy", energy=0.8, tempo_bpm=120,
            valence=0.9, danceability=0.8, acousticness=0.2,
        ),
        Song(
            id=2, title="Chill Lofi Loop", artist="Test Artist",
            genre="lofi", mood="chill", energy=0.4, tempo_bpm=80,
            valence=0.6, danceability=0.5, acousticness=0.9,
        ),
    ]
    return Recommender(songs)


def test_recommend_returns_songs_sorted_by_score():
    user = UserProfile(
        favorite_genre="pop", favorite_mood="happy",
        target_energy=0.8, likes_acoustic=False,
    )
    rec = make_small_recommender()
    results = rec.recommend(user, k=2)

    assert len(results) == 2
    assert results[0].genre == "pop"
    assert results[0].mood == "happy"


def test_explain_recommendation_returns_non_empty_string():
    user = UserProfile(
        favorite_genre="pop", favorite_mood="happy",
        target_energy=0.8, likes_acoustic=False,
    )
    rec = make_small_recommender()
    song = rec.songs[0]
    explanation = rec.explain_recommendation(user, song)

    assert isinstance(explanation, str)
    assert explanation.strip() != ""


def test_recommend_returns_at_most_k_results():
    user = UserProfile(
        favorite_genre="pop", favorite_mood="happy",
        target_energy=0.8, likes_acoustic=False,
    )
    rec = make_small_recommender()
    results = rec.recommend(user, k=1)
    assert len(results) == 1


def test_diversity_rule_limits_genre_in_top_k():
    # 5 identical pop songs + 1 jazz song — diversity rule caps pop at 2
    pop_songs = [
        Song(
            id=i, title=f"Pop Song {i}", artist="A",
            genre="pop", mood="happy", energy=0.8, tempo_bpm=120,
            valence=0.8, danceability=0.8, acousticness=0.2,
        )
        for i in range(1, 6)
    ]
    jazz_song = Song(
        id=6, title="Jazz Song", artist="B",
        genre="jazz", mood="chill", energy=0.4, tempo_bpm=80,
        valence=0.6, danceability=0.5, acousticness=0.8,
    )
    rec = Recommender(pop_songs + [jazz_song])
    user = UserProfile(
        favorite_genre="pop", favorite_mood="happy",
        target_energy=0.8, likes_acoustic=False,
    )
    results = rec.recommend(user, k=5)
    genres = [s.genre for s in results]

    assert genres.count("pop") <= 2
    assert "jazz" in genres


def test_recommend_with_none_genre_and_mood():
    # None genre/mood should not raise and should return a float score
    songs = [
        {
            "id": 1, "title": "Song A", "artist": "A", "genre": "pop",
            "mood": "happy", "energy": 0.8, "tempo_bpm": 120,
            "acousticness": 0.2, "valence": 0.8, "danceability": 0.8,
        }
    ]
    user_prefs = {"genre": None, "mood": None, "energy": 0.5, "likes_acoustic": None}
    results = recommend_songs(user_prefs, songs, k=1)

    assert len(results) == 1
    assert isinstance(results[0][1], float)
    assert 0.0 <= results[0][1] <= 1.0


def test_adversarial_calm_edm_does_not_crash():
    # "The Paradox" case — calm EDM is internally contradictory; system should still return results
    songs = [
        {
            "id": 1, "title": "Solar Flare", "artist": "Pulse Grid", "genre": "EDM",
            "mood": "euphoric", "energy": 0.95, "tempo_bpm": 138,
            "acousticness": 0.02, "valence": 0.88, "danceability": 0.94,
        }
    ]
    user_prefs = {"genre": "EDM", "mood": "chill", "energy": 0.3, "likes_acoustic": None}
    results = recommend_songs(user_prefs, songs, k=1)

    assert len(results) == 1
    # Score should be low due to energy mismatch — documented limitation
    assert results[0][1] < 0.75
