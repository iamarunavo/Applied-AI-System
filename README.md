# 🎵 Music Recommender Simulation

## Project Summary

VibeMatch 1.0 scores every song in an 18-song catalog against four user inputs — preferred genre, mood, target energy level, and acoustic vs. electronic preference — using a weighted formula that combines five signals: genre match, mood match, energy proximity, acousticness match, and tempo proximity. Genre and mood are binary (match or no match), while the numeric signals use a sliding scale where closer always scores higher. The weights, adjusted through experimentation, are energy 0.40, mood 0.25, genre 0.175, acousticness 0.12, and tempo 0.055. Every recommendation comes with a plain-language explanation of exactly why that song was chosen, making the system fully transparent — you can always see the math and push back on it.

---

## How The System Works

Real-world recommenders like Spotify and YouTube work in two stages: they first score every candidate song against what they know about the user, then rank those scores to surface the best matches. The scoring itself draws on two kinds of signals — categorical signals like genre and mood that act as hard filters, and continuous numeric signals like energy, valence, and danceability that measure how closely a song's feel matches what the user is looking for. Platforms combine hundreds of such signals using weighted models trained on billions of listening events. This simulation strips that down to its essential logic.

This version prioritizes **transparency over complexity**. Each song in `data/songs.csv` is represented by its genre, mood, energy, valence, danceability, acousticness, and tempo. A user profile stores a preferred genre, mood, target energy level, and whether they prefer acoustic or electronic production. The recommender scores every song against the user profile using a weighted sum of five signals, ranks all scores, and returns the top-k results with a plain-language explanation of why each one was chosen. The goal is a system whose every decision can be read, reasoned about, and challenged — which is something real production systems rarely offer.

### Algorithm Recipe

**Step 1 — Compute five signal scores for each song:**

| Signal | Formula | Weight |
|---|---|---|
| Genre match | `1.0` if genre matches, else `0.0` | **0.35** |
| Mood match | `1.0` if mood matches, else `0.0` | **0.25** |
| Energy proximity | `1 - \|song_energy − target_energy\|` | **0.20** |
| Acoustic match | `1 - \|song_acousticness − acoustic_target\|` where `acoustic_target = 0.8` if `likes_acoustic` else `0.2` | **0.12** |
| Tempo proximity | `1 - \|norm_tempo − target_energy\|` where `norm_tempo = (bpm − 40) / 160` | **0.08** |

Proximity scores use the formula `1 − |difference|` so that a perfect match scores 1.0 and a maximum mismatch scores 0.0 — closer always means higher, with no cliff edges.

Tempo has no direct user target, so `target_energy` is used as a soft proxy: high-energy users tend to prefer faster tempos. Tempo is normalized to the range 40–200 BPM before comparison.

**Step 2 — Compute the weighted sum:**

```
score = 0.35 × genre + 0.25 × mood + 0.20 × energy + 0.12 × acoustic + 0.08 × tempo
```

The result is clamped to `[0.0, 1.0]`. A perfect match across all signals scores 1.0; a song with no categorical matches and opposite numerics scores around 0.20.

**Step 3 — Rank and return:**

All 18 songs are scored, sorted descending by score, and the top-k are returned with an explanation string describing which signals matched and by how much.

### Known Biases and Limitations

- **Genre sparsity bias.** Most genres appear only once in the 18-song catalog. A genre match adds 0.35 points — enough to lift that single song above most non-matching songs regardless of how well the numerics align. Users with niche genre preferences get one strong match and then a long tail of genre-miss songs ranked by feel alone.
- **Mood sparsity bias.** Same issue at 0.25 weight. With 10 of 12 moods appearing only once, mood match is nearly binary: you either hit the one song or you don't.
- **Tempo is inferred, not stated.** The system derives a tempo target from `target_energy` as a proxy. This works for the general case (calm users prefer slow songs, energetic users prefer fast ones) but breaks for edge cases like slow, heavy metal or fast classical music — the signal will fire incorrectly.
- **`likes_acoustic` is coarse.** A boolean maps to a soft target of 0.8 or 0.2. A user who moderately likes acoustic sound but not exclusively has no way to express that nuance.
- **No diversity or novelty.** The system always returns the closest matches. A user who likes EDM will always get EDM first, with no mechanism to surface an unexpected discovery that might expand their taste.

### Sample Output

![Top recommendations terminal output](recommendations_demo.png)

#### Adversarial / Edge Case Profiles

![Profile 1 — The Paradox: folk + sad + energy 0.9 + non-acoustic](edgecase1.png)

![Profile 2 — The Ghost Genre: country + happy (no country songs in catalog)](edgecase2.png)

![Profile 3 — The Acoustic Headbanger: metal + dark + energy 0.96 + likes_acoustic](edgecase3.png)

![Profile 4 — The Lofi Indecision: lofi + chill + energy 0.38 + non-acoustic](edgecase4.png)

![Profile 5 — The Low-Energy Raver: EDM + euphoric + energy 0.05 + acoustic](edgecase5.png)

![Profile 6 — The Phantom Mood: pop + melancholic (no pop/melancholic song exists)](edgecase6.png)

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Experiments You Tried

**Experiment 1 — Weight shift: doubled energy, halved genre**

Starting weights were genre 0.35, energy 0.20. We doubled energy to 0.40 and halved genre to 0.175, trimming tempo from 0.08 to 0.055 to keep the sum exactly 1.0. For the standard pop/happy profile, Rooftop Lights (indie pop/happy, energy 0.76) jumped above Gym Hero (pop/intense, energy 0.93) at #2 — a more accurate result since Rooftop Lights actually feels like what a happy-pop listener wants. At spots #4 and #5, cross-genre songs like Night Drive Loop (synthwave) and Concrete Shadows (hip-hop) appeared purely because their energy was close to 0.80. Energy became a real tiebreaker instead of a footnote.

**Experiment 2 — Six adversarial user profiles**

Six profiles were designed to push the scoring into edge cases:

- **The Paradox** (folk / sad / energy 0.9 / non-acoustic): Broken Compass ranked #1 despite being low-energy and highly acoustic — the genre+mood bonus was too large to overcome.
- **The Ghost Genre** (country / happy): "country" has no songs in the catalog. Every song scored zero on genre. The winner was an indie pop song that happened to be happy and close in energy.
- **The Acoustic Headbanger** (metal / dark / energy 0.96 / likes acoustic): Iron Cathedral ranked #1 at 0.90 despite having acousticness of 0.04 — nearly opposite of the acoustic target. Genre, mood, and energy alignment was strong enough to absorb the penalty.
- **The Lofi Indecision** (lofi / chill / energy 0.38 / non-acoustic): Two songs tied on genre and mood. Midnight Coding beat Library Rain because its energy (0.42) was closer to 0.38 and its acousticness (0.71) was less extreme than Library Rain's (0.86).
- **The Low-Energy Raver** (EDM / euphoric / energy 0.05 / acoustic): Solar Flare — a 138 BPM, fully electronic track — still ranked #1 despite a 0.90 energy mismatch. The genre+mood labels contributed 0.425 of its 0.681 total score. The energy penalty only cost 0.16 points.
- **The Phantom Mood** (pop / melancholic): No pop song is melancholic, and the only melancholic song is classical. Genre won the trade-off — two wrong-mood pop songs ranked above the right-mood classical one.

**Key finding across both experiments:** genre and mood labels dominated every ranking. Even after doubling the energy weight, the #1 result rarely changed. The numeric signals (energy, acousticness, tempo) function more as tiebreakers than as real drivers of the outcome.

---

## Limitations and Risks

- Small, skewed catalog — 18 songs, most genres appear once, only 4 songs below energy 0.40, and major audiences like country and Latin have no representation.
- Labels override feel — genre and mood are binary and together dominate the score, so a song can rank #1 even when its energy and acoustics are maximally wrong.
- Silent failures — missing genres, inferred tempo, and coarse acoustic preference all fail quietly with no warning to the user.
- No learning or diversity — the system never updates from feedback, and the top 5 can all come from the same genre with no mechanism to surface anything unexpected.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

The biggest thing this project taught me is that a recommender does not actually "understand" anything — it just measures distances. When you tell it you want happy pop music, it does not picture a vibe or imagine what would feel right. It converts your preference into numbers, converts each song into numbers, and finds the shortest gap between them. What surprised me is how often that gap-finding produces something that genuinely feels like a good pick — not because the algorithm is smart, but because songs that share a genre and mood label tend to actually feel similar. The formula gets lucky more than it gets it right.

The bias question hit hardest when we ran the adversarial profiles. The system was not biased toward pop because it likes pop — it was biased toward pop because pop was one of the few genres with more than one song, and because the binary genre weight is large enough to anchor the entire ranking. Bias in a recommender is rarely a villain making bad choices. It is usually a design decision — which signals to weight, which categories to include, whose taste shaped the training data — that quietly advantages some users and ignores others. A calm listener, a country fan, or anyone whose preferences conflict with the catalog's assumptions just gets a worse experience, with no error message and no explanation.

---

## 7. `model_card_template.md`

Combines reflection and model card framing from the Module 3 guidance. :contentReference[oaicite:2]{index=2}  

```markdown
# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Give your recommender a name, for example:

> VibeFinder 1.0

---

## 2. Intended Use

- What is this system trying to do
- Who is it for

Example:

> This model suggests 3 to 5 songs from a small catalog based on a user's preferred genre, mood, and energy level. It is for classroom exploration only, not for real users.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider
- What information about the user does it use
- How does it turn those into a number

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`
- Did you add or remove any songs
- What kinds of genres or moods are represented
- Whose taste does this data mostly reflect

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders
- Where do you think human judgment still matters, even if the model seems "smart"

