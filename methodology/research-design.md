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


---

# Follow-up study: attention vs affinity (31 December 2026)

## Research questions

1. What did people stop scrolling for, and is it the same thing they endorsed?
2. Which signals in public behaviour and language indicate affinity rather than approval?
3. Where does each film sit on attention against affinity signals?
4. What can and cannot be measured along the journey from exposure to commercial action?
5. What should a brand do differently as a result?

## Sources

| Source | Used for | How it was collected |
| --- | --- | --- |
| YouTube Data API | 12,215 comments on four films, each with a salted hash of the commenter's channel id | `src/collect_affinity.py`, 31 December 2026 |
| YouTube Data API | 16,602 comments on 371 RCB videos before the film, 1,173 on 26 after; the same for three rival channels | `src/collect_affinity.py` |
| YouTube search | 475 videos referencing the four films | `src/collect_affinity.py fan` |
| Instagram | 1,256 comments loaded by scrolling the four public reels in a signed-in browser; 739 with readable text kept | By hand, 31 December 2026 |

No survey and no interviews were run, so no claim is made about viewers who did not write anything.

## Coding frame

Five fields, multi-label, applied by rules in `src/code_comments.py`: motivation, brand relationship,
behaviour, memory and confidence. Transliterated Kannada, Hindi, Punjabi and Bengali markers are included.
Original text is kept. The campaign chant is coded separately from identity, because repeating a call to
action is not the same as claiming membership.

## Agreement test

240 comments were hand-coded by one analyst: the 20 most-liked and 40 random for each film. The rules were
revised once using only the most-liked half, then tested on the 160 random comments held out from that
revision. Results are in `data/audit_agreement_random.csv`. Identity, memory and celebrity reached kappa
0.73 to 0.80 and their machine figures are used. Craft and the overall affinity judgement reached 0.52 and
0.54, so those machine figures are reported as floors and the hand-coded shares are quoted beside them.

One analyst coded the sample, so this is a consistency test rather than an inter-rater test.

## Privacy

Commenter identity is stored only as a salted hash of the channel id, in `private/`, which is not published.
Display names, profile links and raw comment text stay out of this repository.

## Known limits

1. Commenting is a minority behaviour: about one viewer in 800 commented on RCB's film.
2. "Unseen" is a ceiling on new fans, not an estimate of them.
3. The return window is 11 days and contains no second campaign event.
4. The four films differ in length, release date and promotion, and paid spend is not public.
5. The two indices are relative to these four films only.

## Addendum, 31 December 2026: call-to-action uptake

Added at Adithya's request, to ask how many new and returning viewers picked up the call to action or
hashtag each club promoted.

**What counts as the call to action.** Only words the club put in front of viewers: the YouTube title,
description or tags, and the Instagram caption of that club's own film. Two of the four films carried no
hashtag on either platform, and none of the four had a pinned comment from the club on its own video,
checked across the 300 most relevant comments on each.

**Measurement.** Each phrase is matched with a case-insensitive regular expression against three
populations: the channel's comments in the six months before the film (baseline), the film's own comments
(uptake), and the channel's comments on other videos in the 11 days after (carry). Uptake is counted by
person, not by comment, and split by whether that person had commented on the channel before the film, so
the same known / unseen cohorts as the retention analysis are used throughout.

**Reading the result.** A phrase with a pre-film baseline is a standing slogan, so a low uptake score means
the film gave fans nothing new to say rather than that fans ignored it. The link between using a club's
words and returning to its channel is association only: fans who already cared are likelier to do both.
Regular expressions over-match on short phrases such as "most wanted" and "12th man".

**Affinity index.** Uptake of the club's promoted words was added as a sixth component. The five-component
version is kept in the same file as `affinity_index_5` so the effect of adding it stays visible.
