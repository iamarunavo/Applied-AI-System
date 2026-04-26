"""VibeMatch 2.0 — RAG-powered conversational music recommender."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from recommender import load_songs, recommend_songs
from retriever import SongRetriever
from parser import parse_query
from evaluator import compute_confidence
from logger import log_session

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "songs.csv")
LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "logs", "sessions.jsonl")

BANNER = """
╔══════════════════════════════════════════════════╗
║      VibeMatch 2.0 — AI Music Recommender        ║
║      Powered by RAG + Semantic Search            ║
╚══════════════════════════════════════════════════╝
Describe what you want to listen to in plain English.

Examples:
  • something chill and jazzy for a rainy Sunday
  • energetic EDM for a workout
  • sad acoustic folk for a quiet evening
  • uplifting pop to start the morning

Type 'quit' to exit.
"""

DIVIDER = "─" * 54


def display_results(results: list, confidence_label: str) -> None:
    print(f"\n{DIVIDER}")
    print(f"  Confidence: {confidence_label}")
    print(DIVIDER)
    for rank, (song, score, explanation) in enumerate(results, 1):
        print(f"\n  #{rank}  {song['title']} — {song['artist']}")
        print(f"       Score: {score:.2f}  |  {song['genre'].title()} · {song['mood'].title()}")
        print("       Why:")
        for reason in explanation.split(" | "):
            print(f"         • {reason}")
    print(f"\n{DIVIDER}\n")


def run_query(query: str, retriever: SongRetriever) -> None:
    profile = parse_query(query)
    candidates = retriever.retrieve(query, top_n=15)
    results = recommend_songs(profile, candidates, k=5)

    if not results:
        print("  No matching songs found. Try a different description.")
        return

    confidence_val, confidence_label = compute_confidence(results, profile)

    if confidence_val < 0.45:
        print(
            "\n  Note: Low confidence — your query was ambiguous. "
            "Try specifying a genre or mood (e.g. 'jazz', 'chill')."
        )

    display_results(results, confidence_label)
    log_session(query, profile, results, confidence_label, LOG_PATH)


def main() -> None:
    print(BANNER)

    songs = load_songs(DATA_PATH)
    if not songs:
        print("Error: Could not load song catalog. Check that data/songs.csv exists.")
        sys.exit(1)

    print(f"Loading semantic model ({len(songs)} songs)... ", end="", flush=True)
    retriever = SongRetriever(songs)
    print("ready.\n")

    while True:
        try:
            query = input("What do you want to listen to? > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not query:
            print("  Please describe what you're in the mood for.")
            continue

        if query.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break

        run_query(query, retriever)

        try:
            followup = input(
                "Refine your search (or press Enter to start over, 'quit' to exit): "
            ).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if followup.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break

        if followup:
            run_query(followup, retriever)


if __name__ == "__main__":
    main()
