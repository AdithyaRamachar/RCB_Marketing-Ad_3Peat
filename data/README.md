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
