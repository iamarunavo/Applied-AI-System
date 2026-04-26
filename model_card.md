# Model Card: VibeMatch 2.0

## 1. Model Name and Version

**VibeMatch 2.0**
An evolution of VibeMatch 1.0 (Module 3). The core weighted scoring formula is preserved; new in 2.0 are semantic retrieval (RAG), natural language input, confidence scoring, structured logging, and a diversity rule.

---

## 2. Goal / Task

VibeMatch 2.0 answers: given a free-text description of what someone wants to listen to, which songs in the catalog fit them best?

The user types a sentence. The system parses it into a taste profile, retrieves semantically relevant candidates using sentence embeddings, ranks them using a transparent weighted formula, and returns the top 5 with a plain-language explanation for every score and a confidence label for the session.

**Intended use:** Applied AI coursework — demonstrating RAG, reliability testing, and explainable scoring.
**Not intended for:** Production music recommendations or any decision affecting real users.

---

## 3. Algorithm Summary

The system works in four stages:

**Stage 1 — Parse:** `parser.py` converts the user's free-text query to a structured profile (genre, mood, energy 0–1, acoustic preference) using keyword matching and fuzzy string comparison. Fields with no detected signal return `None` and are scored neutrally.

**Stage 2 — Retrieve (RAG):** `retriever.py` embeds all 55 song descriptions using `all-MiniLM-L6-v2` (sentence-transformers) at startup, then encodes the raw query and returns the top 15 songs by cosine similarity. This step replaces keyword-exact catalog search and correctly handles synonyms, adjacent genres, and descriptive language.

**Stage 3 — Score:** `recommender.py` applies a 5-signal weighted formula to the 15 candidates:

| Signal | Formula | Weight |
|---|---|---|
| Genre match | 1.0 if match, 0.5 if None, 0.0 if mismatch | 0.175 |
| Mood match | 1.0 if match, 0.5 if None, 0.0 if mismatch | 0.250 |
| Energy proximity | `1 − \|song_energy − target\|` | 0.400 |
| Acoustic match | `1 − \|song_acousticness − target\|` (target: 0.8/0.5/0.2) | 0.120 |
| Tempo proximity | `1 − \|norm_tempo − target_energy\|` | 0.055 |

A diversity rule caps any single genre at 2 results in the top-5 to reduce filter bubbles.

**Stage 4 — Evaluate:** `evaluator.py` produces a session confidence score (0–1) from three signals: score margin between #1 and #2, number of profile fields explicitly parsed, and whether the top result's genre matches the parsed genre. Scores below 0.45 trigger a user-facing warning.

---

## 4. Data

The catalog has **55 songs**. Each song has: id, title, artist, genre, mood, energy (0–1), tempo BPM, valence, danceability, acousticness (0–1), and a free-text description used for semantic embedding.

**Genres (24):** pop, lofi, rock, ambient, jazz, synthwave, indie pop, hip-hop, classical, EDM, R&B, folk, blues, metal, chillwave, soul, bossa nova, country, electronic, reggae, alternative, bedroom pop, punk, trap.

**Moods (15):** happy, chill, intense, relaxed, moody, focused, dark, melancholic, euphoric, nostalgic, sad, dreamy, peaceful, uplifting, romantic.

**Improvements over V1.0:**
- 55 songs vs. 18 — better genre and mood coverage
- Low-energy songs increased from 4 → 13 (energy < 0.40), reducing the calm-listener bias
- Added description column for semantic retrieval
- Added previously missing genres: reggae, country, bossa nova, soul, trap, punk

**Remaining limits:**
- Still manually curated, not drawn from real listening data
- High-energy genres (EDM, metal, pop) have 3–4 entries; many others still have 1–2
- No multilingual songs or non-Western genres

---

## 5. Strengths

- **Natural language input** — users no longer need to know the exact genre/mood vocabulary; "something jazzy and rainy" works as well as `genre=jazz, mood=chill`
- **Semantic retrieval handles gaps** — if a user describes a genre not in the catalog, the embeddings find the closest semantic neighbors rather than silently returning zero-matched results
- **Transparent scoring** — every recommendation still shows per-signal reasoning; the RAG layer does not obscure the final decision
- **Confidence signaling** — the system knows when it is guessing and says so
- **Diversity rule** — the top-5 can no longer be monopolized by one genre

---

## 6. Observed Biases and Limitations

**Binary label dominance (partially mitigated):**
Genre and mood together still account for 42.5% of the score when both are specified (0.175 + 0.25). When both match the same song, that song is very likely to rank first regardless of energy or acoustic mismatch. The neutral 0.5 score for unspecified fields reduces (but does not eliminate) the problem when the parser fails to detect a field.

**Parser keyword dependency:**
"I want something to study to" does not reliably extract genre=lofi or mood=focused because those words are not in the sentence. The semantic retriever partially compensates — the embeddings will surface focused/lofi songs — but the UserProfile will have None for those fields, producing a lower confidence score and neutral weighting in the scorer. The two components partially disagree.

**Tempo proxy:**
Energy is still used as a tempo proxy. "Fast classical" and "slow metal" remain edge cases where the tempo signal fires incorrectly.

**Catalog skew:**
Even at 55 songs, the catalog was built by one person and reflects one taste perspective. A pop and hip-hop listener is better served than a listener whose taste centers around bossa nova or bedroom pop (1–2 songs each).

**Confidence scoring is heuristic:**
The confidence formula (margin + signals + genre hit) was designed and tuned manually. It is a reasonable proxy for uncertainty but is not derived from a held-out evaluation set.

---

## 7. Evaluation and Testing

### Automated tests: 29 passed, 0 failed

| Module | Tests | Key assertions |
|---|---|---|
| test_recommender.py | 6 | Sorted results, diversity rule cap, None-safe scoring, adversarial calm-EDM case |
| test_parser.py | 11 | Genre/mood/energy/acoustic detection, case handling, empty input, unknown genre returns None |
| test_evaluator.py | 6 | High/medium/low confidence labels, genre hit bonus, empty results edge case |
| test_retriever.py | 6 | Semantic ordering (folk before EDM for "sad acoustic ballad"), empty query, catalog-size cap |

### Adversarial cases (re-run from V1.0, now as assertions)

**The Paradox (calm EDM):** `genre=EDM, mood=chill, energy=0.3` — Solar Flare still ranks first due to genre match, but its score is 0.54, below the 0.75 threshold the test asserts. Documented limitation; the label dominance cannot be fully overcome with the current weights.

**Ghost Genre:** Previously, an unknown genre silently scored 0. Now `parse_query` returns `None` for the genre field, and `score_song` assigns 0.5 (neutral) rather than 0.0. Unknown genres no longer catastrophically penalize every song.

**The Acoustic Headbanger:** Iron Cathedral still ranks first for metal/dark/high-energy regardless of `likes_acoustic=True`. The diversity rule does not change this — there is only one metal song. Confidence correctly reports Medium due to the acoustic signal mismatch.

### Confidence scoring results (across 6 test sessions)

| Query | Signals parsed | Confidence |
|---|---|---|
| "chill jazzy rainy Sunday" | genre + mood + energy | High (0.76) |
| "energetic EDM workout" | genre + energy + acoustic | High (0.88) |
| "sad folk acoustic" | genre + mood + acoustic | High (0.81) |
| "calm EDM" | genre + energy | Medium (0.52) |
| "something to study to" | energy (partial) | Low (0.22) |
| "something nice" | none | Low (0.18) |

---

## 8. AI Collaboration

**Helpful suggestion:**
During implementation, Claude suggested using Python's standard library `difflib.get_close_matches` for fuzzy genre detection rather than adding a heavy NLP dependency. This was directly useful — it correctly handles typos like "jaz" → "jazz" and "mettall" → "metal" without requiring spaCy or any additional install.

**Flawed suggestion:**
Claude initially proposed filling remaining top-k slots with the next-best songs when the diversity rule caused fewer than k results to be returned — effectively overriding the cap when the catalog runs out of diverse options. This would have silently defeated the purpose of the diversity rule. The correct behavior (and what was implemented) is to return fewer results honestly rather than backfilling and misleading the user about how many true matches exist.

---

## 9. Reflection

**What the adversarial tests revealed:**
The biggest surprise was that the semantic retriever and the weighted scorer sometimes genuinely disagree. For "melancholic piano evening", the retriever surfaces classical and jazz songs by semantic similarity — but the scorer then promotes a genre-matching song with the wrong energy above a perfect semantic match. The two components have real tension, which means the current pipeline is not fully coherent. A reranking step that blends embedding similarity with the weighted score would be a meaningful next improvement.

**What I would try next:**
1. Replace binary genre matching with a similarity score — pop and indie pop should not be treated the same as pop and death metal
2. Use the embedding similarity score as a sixth signal in the weighted formula rather than as a pre-filter
3. Add a feedback loop: if the user refines their query, infer which signals were wrong and adjust the profile accordingly

**What this project taught about AI systems:**
A retrieval-augmented system separates two concerns that are easy to conflate: *what is relevant* (retrieval) and *how to rank it* (scoring). Keeping them separate makes both components testable and replaceable independently. The transparency of the weighted scorer — every decision explained with numbers — is something that would be lost in a pure embedding-based ranker. The tension between those two values (interpretability vs. accuracy) is not a problem to solve; it is a design choice to make deliberately.
