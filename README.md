# VibeMatch 2.0 — RAG-Powered Music Recommender

> An applied AI system that combines semantic retrieval, weighted scoring, confidence estimation, and structured logging into a conversational CLI music recommender — built entirely without external APIs.

---

## Original Project

**VibeMatch 1.0** (Module 3) was a transparent, rule-based CLI music recommender that scored an 18-song catalog against four hardcoded user inputs — preferred genre, mood, energy level, and acoustic preference — using a 5-signal weighted formula. It returned ranked results with plain-language explanations of every score, prioritizing interpretability over complexity. While the scoring logic worked well for internally consistent preferences, it suffered from binary keyword matching, a sparse catalog, and an inability to accept natural language input.

---

## What's New in 2.0

| Feature | V1.0 | V2.0 |
|---|---|---|
| Input method | Hardcoded Python dict | Free-text natural language |
| Catalog size | 18 songs | 55 songs |
| Retrieval | Keyword-exact match | Semantic embeddings (RAG) |
| Genre/mood handling | None → silent 0 score | None → neutral 0.5 score |
| Diversity | All top-5 from same genre | Max 2 per genre (diversity rule) |
| Confidence | None | Scored per session (0.0–1.0) |
| Logging | None | Structured JSON Lines |
| Tests | 2 | 29 (across 4 modules) |

---

## Demo and Portfolio

**GitHub:** https://github.com/iamarunavo/Applied-AI-System

**Video walkthrough:** [Watch on Loom](https://www.loom.com/share/8e8caa2fbcf74c2cb7049ccdb3a75a32)
*(Demonstrates: end-to-end run, RAG retrieval, confidence guardrail, adversarial input, test suite)*

---

## System Architecture

```
User free-text query (CLI)
        │
        ▼
  ┌─────────────┐
  │  parser.py  │  Keyword + fuzzy matching → UserProfile dict
  └──────┬──────┘  (genre, mood, energy, likes_acoustic)
         │
         ▼
  ┌─────────────────┐
  │  retriever.py   │  sentence-transformers (all-MiniLM-L6-v2)
  │  (RAG layer)    │  Cosine similarity search → top-15 candidates
  └──────┬──────────┘
         │
         ▼
  ┌──────────────────┐
  │  recommender.py  │  Weighted scoring on candidates (5 signals)
  │  (scorer)        │  Diversity rule: max 2 per genre in top-5
  └──────┬───────────┘
         │
         ▼
  ┌───────────────┐
  │ evaluator.py  │  Confidence = f(score margin, signals matched, genre hit)
  └──────┬────────┘
         │
         ▼
  ┌─────────────┐
  │  logger.py  │  Append JSON Lines entry to logs/sessions.jsonl
  └─────────────┘
         │
         ▼
  CLI display → user refines → loop
```

See [assets/architecture.png](assets/architecture.png) for the exported diagram.

---

## Setup

**Requirements:** Python 3.9+

```bash
# 1. Clone and enter the repo
git clone https://github.com/ArunavoChowdhury/applied-ai-system-project.git
cd applied-ai-system-project

# 2. Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate        # Mac / Linux
.venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python src/main.py
```

The first run downloads the `all-MiniLM-L6-v2` model (~80 MB) and caches it locally. Subsequent runs start in under 5 seconds.

**Run tests:**

```bash
pytest tests/ -v
```

---

## Sample Interactions

### 1. Chill jazz for a rainy day

```
What do you want to listen to? > something chill and jazzy for a rainy Sunday

────────────────────────────────────────────────────────
  Confidence: High (0.76)
────────────────────────────────────────────────────────

  #1  Slow Jazz Rain — Rio Echoes
       Score: 0.87  |  Jazz · Chill
       Why:
         • Genre match: jazz
         • Mood match: chill
         • Energy close: song=0.32, target=0.30
         • Acousticness: song=0.90, target=0.5 (unspecified)
         • Tempo: 68 BPM (normalized=0.18, target=0.30)

  #2  Coffee Shop Stories — Slow Stereo
       Score: 0.82  |  Jazz · Relaxed
       Why:
         • Genre match: jazz
         • Mood mismatch: song is relaxed, you prefer chill
         • Energy close: song=0.37, target=0.30
         ...
```

### 2. High-energy EDM workout

```
What do you want to listen to? > energetic EDM for a hard workout

────────────────────────────────────────────────────────
  Confidence: High (0.88)
────────────────────────────────────────────────────────

  #1  Solar Flare — Pulse Grid
       Score: 0.94  |  Edm · Euphoric
       Why:
         • Genre match: EDM
         • Mood mismatch: song is euphoric, you prefer intense
         • Energy close: song=0.95, target=0.85
         • Acousticness: song=0.02, target=0.2 (electronic)
         ...

  #2  Club Banger — Pulse Grid
       Score: 0.89  |  Edm · Euphoric
       ...
```

### 3. Ambiguous query — low confidence warning

```
What do you want to listen to? > something nice to listen to

  Note: Low confidence — your query was ambiguous.
  Try specifying a genre or mood (e.g. 'jazz', 'chill').

────────────────────────────────────────────────────────
  Confidence: Low (0.18)
────────────────────────────────────────────────────────

  #1  Neon Mirage — Hologram Sea
       Score: 0.61  |  Chillwave · Dreamy
       ...
```

---

## Design Decisions

### Why RAG instead of pure keyword matching?

VibeMatch 1.0 failed silently when users typed genres not in the catalog — it just scored them 0 with no feedback. The semantic retriever fixes this: "something dreamy and atmospheric" correctly surfaces ambient and chillwave songs even if neither word appears in the query. The retrieval step narrows 55 songs to 15 semantically relevant candidates; the weighted scorer then ranks those 15 using the explainable formula from V1.0. This separation keeps the scoring fully transparent while giving the retrieval layer the fuzzy matching power it needs.

### Why local embeddings (no API)?

`all-MiniLM-L6-v2` from `sentence-transformers` is 80 MB, runs in ~1 second, and requires no API key or network call at inference time. For a music recommender, this means the system works offline, has zero marginal cost per query, and avoids any rate-limit or privacy concern. The model is strong enough for this task — song descriptions are short and semantically clear.

### Why keep the weighted scorer?

The V1.0 weighted formula is the system's most valuable feature: it produces a human-readable explanation for every result. Replacing it with a pure embedding ranker would give slightly better semantic ordering but completely opaque results. Keeping it as the final ranking step preserves explainability while the retriever handles the parts where keyword matching was failing.

### The diversity rule trade-off

Without the diversity rule, a pop/happy user's top-5 could all be pop songs, creating a filter bubble. Capping each genre at 2 results in top-5 ensures variety but can return fewer than k results when the catalog has limited genre coverage. This is a documented trade-off — correctness and transparency matter more than always filling k slots.

---

## Testing Summary

```
29 tests across 4 modules — 29 passed, 0 failed (25s runtime)

Module               Tests   What's covered
─────────────────────────────────────────────────────────
test_recommender.py    6     Sorted results, diversity rule, None-safe
                             scoring, adversarial calm-EDM case
test_parser.py        11     Genre/mood detection, energy inference,
                             acoustic detection, case handling, empty input
test_evaluator.py      6     High/low/medium confidence, genre hit bonus,
                             empty results edge case
test_retriever.py      6     Count, semantic ordering, empty query,
                             catalog-size cap, fallback description
```

**Key findings:**
- The adversarial "calm EDM" test confirmed the documented limitation: when genre+mood labels match, numeric mismatch cannot fully overcome them. Score of 0.54 vs the expected <0.75 threshold.
- Low-confidence warning correctly triggers when fewer than 2 profile fields are parsed.
- Semantic retriever correctly ranks "sad acoustic ballad" → folk before EDM in every run.
- The diversity rule: with 5 identical pop songs + 1 jazz song, the result caps pop at 2 and includes jazz despite its lower score.

---

## Reflection and Ethics

### Limitations

- **18 new genres still dominate**: the catalog expanded to 55 songs but high-energy genres (EDM, metal, pop) have 3–4 entries while others still have 1. A niche-genre user still hits the filter-bubble problem faster.
- **Parser is keyword-dependent**: "I want something to study to" doesn't detect "focused" or "lofi" because those exact words aren't in the query. The semantic retriever partially compensates, but the UserProfile remains incomplete, lowering confidence scores.
- **Tempo is still inferred from energy**: "fast classical" and "slow metal" remain edge cases where the tempo proxy fires incorrectly.

### Could this be misused?

A music recommender is relatively low-stakes, but the design patterns apply to higher-stakes systems. Filter bubbles — where the model amplifies existing preferences rather than broadening them — are the clearest risk. In a real deployment, a recommender that confidently surfaces only one genre could reduce exposure to diverse artists and create economic harm for underrepresented musicians. The diversity rule in this system is a deliberate counter-measure. The confidence score and low-confidence warning are another: they signal to the user (and any human reviewer) when the system is guessing rather than matching.

### What surprised me

Testing revealed that the semantic retriever's ordering was often *more* intuitive than the weighted scorer's output. For queries like "melancholic piano evening", the retriever surfaced classical and jazz songs correctly even though "melancholic" is in the mood list — but the weighted scorer then sometimes promoted a genre-matching song with the wrong energy above a perfect semantic match. The two components have genuine disagreements, which is both a flaw and an opportunity: the tension could be resolved with a reranking step that blends both signals.

### AI collaboration

During this project, Claude suggested using `difflib.get_close_matches` for fuzzy genre detection — a standard library solution I hadn't considered that avoided adding a heavy NLP dependency just for typo correction. That was directly useful.

One suggestion that didn't work as well: Claude initially proposed returning the diversity-capped results by filling remaining slots with the next-best songs regardless of genre, which would have quietly defeated the purpose of the diversity rule. After pushing back, the simpler approach — just return fewer results when diversity can't be met — proved cleaner and more honest about the system's limitations.

### Reflection Paragraph

VibeMatch 2.0 reflects how I approach applied AI, first I start with a working, explainable baseline, identify exactly where it fails through adversarial testing, and only add complexity where it earns its weight. The RAG retriever solves a real gap, the keyword matching failing silently and the confidence scorer turns an invisible failure mode into a visible signal, and the diversity rule addresses a documented bias without sacrificing transparency. I'm more interested in systems whose decisions can be read and challenged than in systems that simply perform well on average, because the average hides the cases that matter most. Building this taught me that the gap between "technically correct" and "actually useful" is where the real engineering work lives.

---

## File Structure

```
applied-ai-system-project/
├── data/
│   └── songs.csv              55-song catalog with descriptions
├── src/
│   ├── main.py                Conversational CLI loop
│   ├── recommender.py         Weighted scorer + Recommender class
│   ├── retriever.py           Semantic RAG retriever
│   ├── parser.py              Natural language → UserProfile
│   ├── evaluator.py           Confidence scoring
│   └── logger.py              Structured JSON Lines logging
├── tests/
│   ├── test_recommender.py
│   ├── test_retriever.py
│   ├── test_parser.py
│   └── test_evaluator.py
├── logs/
│   └── sessions.jsonl         Auto-created on first run
├── assets/
│   └── architecture.png       System diagram
├── model_card.md
├── reflection.md
├── requirements.txt
└── README.md
```
