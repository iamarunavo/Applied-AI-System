import pytest
from src.retriever import SongRetriever

SAMPLE_SONGS = [
    {
        "id": 1, "title": "Jazz Rain", "artist": "A", "genre": "jazz", "mood": "chill",
        "energy": 0.3, "tempo_bpm": 70, "acousticness": 0.85,
        "description": "A slow chill jazz track with acoustic piano and quiet rainy atmosphere",
    },
    {
        "id": 2, "title": "EDM Banger", "artist": "B", "genre": "EDM", "mood": "euphoric",
        "energy": 0.95, "tempo_bpm": 140, "acousticness": 0.02,
        "description": "A massive high energy EDM drop for clubs and peak workout moments",
    },
    {
        "id": 3, "title": "Folk Ballad", "artist": "C", "genre": "folk", "mood": "sad",
        "energy": 0.28, "tempo_bpm": 65, "acousticness": 0.92,
        "description": "A quiet sad acoustic folk song with gentle guitar and melancholic vocals",
    },
]


@pytest.fixture(scope="module")
def retriever():
    return SongRetriever(SAMPLE_SONGS)


def test_retriever_returns_correct_count(retriever):
    results = retriever.retrieve("slow jazz piano", top_n=2)
    assert len(results) == 2


def test_retriever_semantic_ordering(retriever):
    # "sad acoustic ballad" should rank folk before EDM
    results = retriever.retrieve("sad acoustic ballad", top_n=3)
    titles = [r["title"] for r in results]
    assert "Folk Ballad" in titles
    assert "EDM Banger" in titles
    assert titles.index("Folk Ballad") < titles.index("EDM Banger")


def test_retriever_empty_query_returns_results(retriever):
    results = retriever.retrieve("", top_n=3)
    assert len(results) == 3


def test_retriever_top_n_capped_at_catalog_size(retriever):
    results = retriever.retrieve("music", top_n=100)
    assert len(results) == len(SAMPLE_SONGS)


def test_retriever_returns_dict_objects(retriever):
    results = retriever.retrieve("jazz chill", top_n=1)
    assert isinstance(results[0], dict)
    assert "title" in results[0]
    assert "genre" in results[0]


def test_retriever_no_description_field_falls_back_gracefully():
    songs_no_desc = [
        {"id": 1, "title": "No Desc", "artist": "X", "genre": "pop", "mood": "happy",
         "energy": 0.8, "tempo_bpm": 120, "acousticness": 0.2},
    ]
    r = SongRetriever(songs_no_desc)
    results = r.retrieve("happy pop", top_n=1)
    assert len(results) == 1
