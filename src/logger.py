import json
import os
from datetime import datetime, timezone
from typing import Dict, List, Tuple


def log_session(
    query: str,
    profile: Dict,
    results: List[Tuple[Dict, float, str]],
    confidence: str,
    log_path: str = "logs/sessions.jsonl",
) -> None:
    """Append one JSON Lines entry per session to the log file."""
    log_dir = os.path.dirname(log_path)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "query": query,
        "parsed_profile": profile,
        "top_results": [
            {"title": r[0]["title"], "artist": r[0]["artist"], "score": round(r[1], 4)}
            for r in results
        ],
        "confidence": confidence,
    }

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
