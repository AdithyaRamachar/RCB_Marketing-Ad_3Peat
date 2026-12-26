# Research design

## Research questions

1. What makes the creative work, given its visible AI flaws?
2. What does the film say explicitly, implicitly and about the brand?
3. What do viewers discuss, and what do they endorse with likes?
4. How far did the film win attention and engagement?
5. What did RCB do differently from rival teams using similar tools in the same week?

## Sources

| Source | Used for | How it was collected |
| --- | --- | --- |
| YouTube Data API | Film stats, 12,048 top-level comments, 100 recent videos per channel | `src/collect.py`, 26 December 2026 |
| Instagram and X | Views, likes, comments, reposts and shares | Read by hand from public posts, 26 December 2026 |
| [trendoday.com](https://trendoday.com/youtube/video/zaq7g6yji6w-mission-3peat-a-legacy-worth-fighting-for-ipl-2027-rcb) | RCB view history, hours 7 to 37 | Read from the public page |
| Press and published case studies | Rival films, Coca-Cola, Cadbury, McDonald's and Nike | Linked in the case study |

No surveys or interviews were run.

## How the film was scored

One viewer watched the full film, wrote [timestamped notes](scene-notes.md) and scored five dimensions from 1 to 5. The visual consistency score was set at 3 after the notes were reviewed, because they list several continuity errors.

## How comments were analysed

1. **Themes.** Each film has its own themes, counted only in its own comments. RCB's came from clustering comments by meaning. The other films' came from their most common words and most-liked comments. Two themes, film-like quality and uses of AI, are shared so that they can be compared.
2. **Sentiment.** An AI assistant labelled 950 comments: 400 for RCB, 250 for Punjab, 150 for Rajasthan and 150 for KKR. Each comment is judged against the film it was posted on. Praise for another team counts as neutral.
3. **AI attitudes.** A random sample of 120 comments that mention AI was read one by one.

| Film | Test comments | General model | Adapted model | Adapted macro F1 | Calling everything positive |
| --- | --- | --- | --- | --- | --- |
| RCB | 200 | 69% | 89% | 0.74 | 72% |
| Rajasthan | 100 | 67% | 88% | 0.85 | 75% |
| KKR | 100 | 69% | 86% | 0.79 | 46% |
| Punjab | 100 | 69% | 80% | 0.69 | 76% |

Punjab's first test scored 71%. Its rules were revised, and the 80% comes from 100 new comments. The same assistant labelled the comments and wrote the rules, so a second person's check would be a stronger test.

## How to read the claims

- **Fact:** seen directly in the film, the data or a cited source.
- **Interpretation:** the most reasonable reading of those facts.
- **Hypothesis:** plausible, but it needs a test.

## Limits

- Three levels of performance are kept apart: attention, engagement and brand impact. Public data cannot measure the third.
- Each platform counts a view differently, so totals are never added together.
- Paid promotion is not public and is not adjusted for.
- Punjab and KKR posted their Instagram films jointly with partner accounts, which may have raised their results.
- Rival films were described from descriptions, press coverage and comments, not from a scene-by-scene viewing.
- Keyword rules miss some spellings, so theme shares are approximate.

## Privacy

Usernames were never stored. Raw comments stay in a local folder that Git ignores. Published labels are keyed by a hash of the comment text.
