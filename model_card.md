# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name

**VibeMatch 1.0**

A rule-based music recommender that scores every song in a catalog against a user's taste profile and returns the top 5 matches with plain-language explanations.

---

## 2. Goal / Task

VibeMatch tries to answer one question: given what a user tells us about their taste, which songs in our catalog fit them best?

It takes four inputs — preferred genre, preferred mood, target energy level, and whether they like acoustic or electronic music. It scores every song against those inputs and returns the top 5, with a reason for each pick.

This is not a prediction model. It does not learn from listening history. It is a transparent scoring system built for classroom exploration.

**Intended use:** Learning how recommender systems work, not real music suggestions for real users.

**Not intended for:** Personalization, production use, or any decision that affects users in meaningful ways.

---

## 3. Algorithm Summary

Every song has five features: genre, mood, energy, acousticness, and tempo. The system computes a match score for each feature and adds them up using weights.

- **Genre:** Does the song's genre match the user's pick? Yes = full points, no = zero. No partial credit.
- **Mood:** Same idea — full points for a match, zero otherwise.
- **Energy:** How close is the song's energy to the user's target? Closer = higher score. It is a sliding scale, not a yes/no.
- **Acousticness:** Acoustic fans get higher scores for acoustic songs. Electronic fans get the opposite.
- **Tempo:** Faster songs score better for high-energy users. The system uses energy as a stand-in for tempo preference since no direct tempo input is collected.

The weights used (adjusted after experiments):

| Signal | Weight |
|---|---|
| Genre | 0.175 |
| Mood | 0.25 |
| Energy | 0.40 |
| Acousticness | 0.12 |
| Tempo | 0.055 |

All five weighted scores are added together. The result is a number between 0 and 1. Songs are sorted by that number and the top 5 are returned.

---

## 4. Data Used

The catalog has **18 songs**. Each song has: genre, mood, energy (0–1), tempo in BPM, acousticness (0–1), valence, and danceability.

Genres represented: pop, lofi, rock, ambient, jazz, synthwave, indie pop, hip-hop, classical, EDM, R&B, folk, blues, metal, chillwave.

Moods represented: happy, chill, intense, relaxed, moody, focused, dark, melancholic, euphoric, nostalgic, sad, dreamy.

**Limits of the data:**

- Most genres appear only once. A genre match almost always points to a single song.
- The catalog skews mid-to-high energy. Only 4 songs have energy below 0.40, so calm listeners are underserved.
- No K-pop, reggae, Latin, gospel, or country — large audiences with no representation.
- Valence and danceability are collected but not used in scoring yet.
- The data was built manually for this simulation. It does not reflect real listening trends.

---

## 5. Strengths

The system works well when a user's preferences are internally consistent — meaning the genre, mood, and energy they ask for all tend to go together naturally.

- A **pop / happy / high energy** user gets Sunrise City at #1 with a near-perfect score. That feels right.
- A **metal / dark / high energy** user gets Iron Cathedral. Clear, defensible, no surprises.
- When multiple songs share a genre and mood (like the three lofi/chill songs), energy and acousticness break the tie sensibly — the closest match by feel wins.
- Every recommendation shows exactly why it was chosen. Most real recommenders don't offer this. You can always read the score and push back on it.

---

## 6. Observed Behavior / Biases

**Discovered weakness — categorical lock-in creates a feel-blind filter bubble:**

The genre and mood signals together account for 60% of a song's score (0.35 + 0.25), and both are binary — a song either matches or it does not, with no middle ground. This means that if any song in the catalog shares a user's genre and mood label, it will almost certainly rank first regardless of how wrong it feels numerically. In adversarial testing, a user who asked for EDM + euphoric but with very low energy (0.05) and acoustic preferences was still served Solar Flare — a 138 BPM, fully electronic track — because the genre and mood labels alone contributed 0.60 points out of 0.68 total. The energy mismatch (0.90 difference) only cost 0.18 points, which was not enough to matter. This is a filter bubble in the truest sense: the system confidently re-serves the same labeled category even when every numeric signal says the song is the wrong fit, and users with contradictory or cross-genre preferences have no way to escape it.

**Other patterns observed:**

- If a user picks a genre that does not exist in the catalog (like "country"), all songs score zero on genre. The system gives no warning and just guesses from the remaining signals.
- Low-energy users are structurally penalized. The catalog has very few calm songs, so a user who wants energy 0.1 will always receive songs that are too intense.
- Gym Hero (pop / intense) kept appearing for pop users even when they asked for "happy" — because the genre label matched and the mood penalty was not large enough to drop it below other songs. A non-programmer would reasonably ask "why does the workout song keep showing up when I just want happy pop?" The answer is that pop is worth 0.175 points no matter what the mood is, which is often enough to beat a song with the right mood but the wrong genre.

---

## 7. Evaluation Process

**Profiles tested and findings:**

Six adversarial user profiles were designed specifically to push the scoring logic into corners where it might behave unexpectedly.

The **standard profile** (pop / happy / energy 0.8) confirmed the basic system works: Sunrise City ranked first with a near-perfect score, and all five results were reasonable matches. This gave a baseline to compare everything else against.

**The Paradox** (folk / sad / energy 0.9) was the first surprise. Broken Compass, a slow and very acoustic folk song, still ranked first — even though the user explicitly wanted high-energy and non-acoustic music. The folk and sad label match alone gave it enough points to win. The results felt technically correct but practically wrong: if someone asked for sad folk music at a party-level energy, they would be disappointed by what actually played.

**The Ghost Genre** (country / happy) revealed that the system has no graceful fallback when a genre does not exist in the catalog. Every song scored zero on genre, and the winner (Rooftop Lights) was an indie pop song that happened to be happy and close in energy. The system did not warn the user or suggest anything — it just silently gave its best guess.

**The Acoustic Headbanger** (metal / dark / energy 0.96 / likes acoustic) showed that Iron Cathedral, the only metal song, ranked first at a score of 0.90 despite having almost no acoustic quality at all. The genre, mood, and energy all matched so well that the acoustic penalty barely dented the score. This was expected but still striking — the system will confidently recommend the one available match even if that match contradicts one of your stated preferences.

**The Low-Energy Raver** (EDM / euphoric / energy 0.05) was the most revealing failure. Solar Flare — a 138 BPM, full-volume electronic track — still ranked first for a user who asked for calm, acoustic-leaning music. The genre and mood labels gave it a 0.60 head start that the energy and acoustic penalties could not overcome. A real listener given this recommendation would likely be baffled.

**The Phantom Mood** (pop / melancholic) showed that when the genre and mood labels can never both match the same song, the system defaults to prioritizing genre. Two pop songs ranked above Autumn Sonata No. 3, which actually had the right mood (melancholic) but the wrong genre (classical). From a purely emotional standpoint, the classical piece is the better answer — the system's label weighting disagreed.

The most surprising overall finding was how consistently the genre and mood weights dominated. Even in profiles where the numeric signals (energy, acousticness) were maximally wrong, the categorical labels kept pulling the same song to the top. Changing the energy weight to 0.40 and halving the genre weight to 0.175 partially corrected this, allowing feel-similar songs from unexpected genres to surface in the lower rankings.

---

## 8. Ideas for Improvement

**1. Replace binary genre matching with partial credit.**
Right now "pop" and "indie pop" score the same as "pop" vs. "death metal" — a mismatch is always zero. A better system would give partial credit to related genres. This would reduce the filter bubble and surface more discoveries.

**2. Add a direct tempo preference input.**
The system currently guesses tempo from energy. A slow, calm electronic song gets scored incorrectly because the system assumes high production energy means fast tempo. Letting users say "slow / medium / fast" directly would fix this.

**3. Introduce a diversity rule.**
The top 5 results can all come from the same genre right now. A simple cap — no more than 2 songs from the same genre in the top 5 — would expose the user to more of the catalog and reduce pure echo-chamber results. Real services do this deliberately.

---

## 9. Personal Reflection

**Biggest learning moment:**

The biggest surprise came from the adversarial profile tests, specifically the Low-Energy Raver. I expected the system to struggle with contradictory preferences, but I did not expect it to be that confident about a wrong answer. Solar Flare scored 0.68 for a user who wanted calm, acoustic, low-energy music. It was not even close. That moment made it clear that a scoring formula can look perfectly reasonable on paper and still produce results that feel completely broken in practice. The math was correct. The output was not useful. That gap between "technically right" and "actually helpful" is something I had not thought about before building this.

**How AI tools helped — and when I had to double-check:**

AI helped most during the planning and analysis phases. When I needed to figure out which adversarial profiles would expose real weaknesses rather than obvious ones, talking through the weight math helped me design tests that actually revealed something — like the fact that genre and mood together form a 60% floor that the numeric signals can almost never overcome. Where I had to double-check was the weight adjustment experiment. The original shift (doubling energy, halving genre) did not sum to 1.0, which would have silently made every score slightly wrong. Catching that required doing the arithmetic manually. AI suggested the approach; the verification had to be deliberate and human.

**What surprised me about simple algorithms feeling like recommendations:**

I expected a weighted formula to feel mechanical. What surprised me is how much the *explanations* changed that. When the output says "Energy close: song=0.82, target=0.80" and "Genre match: pop," it reads like reasoning — like something actually considered the song and decided it fit. It does not feel like arithmetic even though that is exactly what it is. That taught me something about how real recommendation apps work: a lot of what makes them feel intelligent is the framing around the result, not the result itself. Spotify's "Daily Mix" feels personal partly because it says "Based on your recent listening" — not because the underlying model is explaining itself any better than mine does.

**What I would try next:**

First, I would replace the binary genre match with a similarity score. Pop and indie pop should not be treated the same as pop and death metal — they are clearly closer, and the algorithm should reflect that. Second, I would add a small diversity rule so the top 5 can never all come from the same genre. Even one forced cross-genre result would push the system toward discovery rather than pure echo-chamber behavior. Third — and most ambitiously — I would want to add a feedback loop. Even something simple: if the user skips a recommendation, lower the weight for whatever signal drove that result. That is the step that turns a scoring formula into something that actually learns, and it is the core of how real platforms like Spotify and YouTube work at scale.
