# Data dictionary

All counts are a snapshot from 26 December 2026. Rates are percentages.

| File | One row per | Contents |
| --- | --- | --- |
| `films.csv` | Film | YouTube counts and descriptions for four team films |
| `scorecard.csv` | Film | YouTube counts with calculated rates and channel baselines |
| `channel_baseline.csv` | Video | 100 recent uploads from each team channel |
| `instagram.csv` | Film | Instagram counts, read by hand; large counts are rounded by Instagram |
| `instagram_scorecard.csv` | Film | Instagram counts with calculated rates |
| `platforms.csv` | Platform | RCB's film on Instagram, YouTube and X |
| `views_tracker.csv` | Reading | RCB YouTube views, hours 7 to 37 after release |
| `reach_timepoints.csv` | Checkpoint | Views and comments at 1, 3, 12, 24 and 36 hours; views are estimates |
| `comment_curve.csv` | Film and hour | Cumulative top-level YouTube comments |
| `themes.csv` | Theme and film | Each film's own themes, as a share of its own comments and comment likes |
| `topics_exploratory.csv` | Topic | Clusters used to find RCB's themes |
| `scene_mentions.csv` | 30 seconds of film | Timestamps cited in RCB comments |
| `sentiment.csv` | Film and class | Sentiment in the labelled sample and the full set |
| `sentiment_validation.json` | Film and model | Test results |
| `ai_stance.csv` | Stance | What 120 comments that mention AI say |
| `labels.csv` | Comment | Labels by film, keyed by a hash of the comment text |
| `women_channel.csv` | Content type | Women's team share of RCB's 2026 YouTube videos |
| `titles.csv` | Title | RCB's IPL and WPL wins |
| `creative_scores.csv` | Dimension | Scores from one viewing |
| `brand_cases.csv` | Brand | AI advertising cases, with sources |
| `opportunities.csv` | Action | Ratings from 1 to 3, set by judgement |
| `summary.json` | None | Totals quoted in the case study |

## Formulas

| Metric | Formula |
| --- | --- |
| Like rate | Likes / views × 100 |
| Comment rate | Comments / views × 100 |
| Engagement rate | (Likes + comments) / views × 100 |
| Share rate | Shares / views × 100 |
| Views per subscriber or follower | Views / audience size |

## Attention vs affinity study, 31 December 2026

| File | One row per | Contents |
| --- | --- | --- |
| `attention_affinity.csv` | Film | Attention and affinity components and the two relative indices |
| `cohort_return.csv` | Film and group | Commenters by group, how many returned, and the ratio to that channel's regulars |
| `cohort_mix.csv` | Film | Known and first-seen commenters, and how much the channel published afterwards |
| `drivers.csv` | Platform, film and label | Share of a film's own comments carrying each coded label |
| `journey.csv` | Stage | The five-stage journey, what is observable and what is missing |
| `fan_videos.csv` | Film | Fan uploads referencing each film, official channels removed |
| `fan_videos_raw.csv` | Video | The search results behind it |
| `rcb_uploads.csv` | Video | RCB's 400 most recent uploads, used to build the before and after windows |
| `instagram_sample.csv` | Film | How many Instagram comments were loaded and how many carry text |
| `hand_codes.csv` | Field | The comment ids hand-coded as positive, by field |
| `hand_shares_random.csv`, `hand_shares_top.csv` | Film | Hand-coded shares, random and most-liked strata |
| `audit_agreement.csv`, `audit_agreement_random.csv` | Field | Agreement between the machine coding and the hand coding |

### Definitions

| Term | Meaning |
| --- | --- |
| Known | Commented on that channel in the six months before the film |
| Unseen | Did not. A ceiling on new fans, not a count of them |
| Returned | Commented on a video the channel published after the film, within 11 days of release |
| vs regulars | A group's return rate divided by that channel's recent commenters' return rate |

### Call-to-action uptake (added 31 December 2026)

| File | What it holds |
| --- | --- |
| `cta_terms.csv` | One row per promoted or fan phrase: where it came from, how often it appeared on the channel before the film, on the film, and on the channel's other videos in the 11 days after, and who used it |
| `cta_uptake.csv` | One row per team: how many of the film's commenters used the club's promoted words, split into people who had commented on the channel before and people who had not, with each group's return rate |
| `cta_timeline.csv` | Weekly share of each channel's comments that carry that club's promoted words, from 1 October. Weeks with fewer than 30 comments are dropped |
| `cta_fan_titles.csv` | Fan uploads whose titles carry the club's campaign words. Search-based and capped, so counts are floors |

Definitions used in these files. **Promoted**: the club put the phrase in the film's YouTube title,
description or tags, or in the Instagram caption. **Campaign**: a phrase this film introduced or led with.
**Standing**: the club's existing slogan, which fans were already using. **Baseline**: the phrase's share of
that channel's comments in the six months before the film. **Carry**: its share of the comments on the
channel's other videos in the 11 days after. A phrase with a baseline was not created by the campaign.

### The same phrases on Instagram (added 31 December 2026)

| File | What it holds |
| --- | --- |
| `cta_platform.csv` | Each phrase's share of comments and share of likes on YouTube and on Instagram, side by side |
| `like_weighted.csv` | For each coding label, its share of comments and its share of likes, per team and per platform, with the lift between them |

Instagram comments were kept without any identity, so these two files answer prevalence and endorsement
only. No cohort, return rate or baseline exists for Instagram. Its like shares are fragile: the five
most-liked comments hold 64% to 75% of each reel's likes.
