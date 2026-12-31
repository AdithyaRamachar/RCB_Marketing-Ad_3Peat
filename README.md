# Why RCB's AI film worked: Mission 3PEAT

**A consumer insights case study on how fans respond to AI-generated advertising.**

[**Open the live dashboard**](https://adithyaramachar.github.io/RCB_Marketing-Ad_3Peat/) · [Read the case study](report/case-study.md) · [Download the PDF](report/case-study.pdf)

**Follow-up study:** [The attention–affinity gap](report/attention-affinity.md) — a campaign can win the algorithm without winning the consumer. 94.6% of the people who commented on RCB's film had never commented on the channel before, and 0.83% of them came back.

![Dashboard overview](report/images/dashboard-overview.png)

## The question

Many people distrust AI-generated ads. In December 2026, Royal Challengers Bengaluru (RCB) released an 11.5-minute AI action film, [Mission 3PEAT](https://www.youtube.com/watch?v=ZAq7g6YjI6w), and fans embraced it. Why did it work, and what should other brands take from it?

## The answer

**The film worked because it told RCB fans a story about themselves.** AI made the spectacle possible, but it was not what most viewers talked about.

| Insight | Evidence |
| --- | --- |
| Meaning beat polish | 5.6% of comments mentioned AI, and they drew 0.8% of comment likes |
| The fan base did much of the work | RCB's longer videos already earn a typical 2.7% engagement rate; the film reached 3.8% on YouTube |
| Likeness matters more than flawless visuals | 306 comments mention Bhuvneshwar Kumar, and most ask where he is |
| Each film won its own fans differently | Punjab's viewers endorsed Hardik Pandya's entrance and Rajasthan's a joke; RCB's endorsed the film, its history and its goal |
| RCB is one club with two teams | The women won the club's first title, and their videos earned 21% of the channel's 2026 views |

RCB did not lead on everything. It had the most views, but Punjab and KKR earned higher engagement rates on Instagram.

| Film | Instagram views | Instagram engagement | YouTube views | YouTube engagement |
| --- | --- | --- | --- | --- |
| **RCB** | **26.5M** | 7.8% | **6.67M** | **3.8%** |
| Punjab Kings | 9.1M | **9.7%** | 3.56M | 1.6% |
| Rajasthan Royals | 12.2M | 3.9% | 1.98M | 1.3% |
| KKR | 8.5M | 8.7% | 1.53M | 1.1% |

*Engagement is likes plus comments, as a share of views. Collected on 26 December 2026.*

## What I would recommend

1. **Release a players' reaction video.** It was the most-liked request in the comments.
2. **Give the women's team its own film for the WPL.** Fans asked for one.
3. **Carry the AI label beyond the opening card.** In a sample of 120 comments about AI, 18% asked if the film was real.
4. **Add name cards and a likeness check,** so that fans recognise every player.

The [case study](report/case-study.md#module-06-strategic-recommendations) has the full list, with a test and a metric for each action.

![Competitive benchmarks](report/images/dashboard-benchmarks.png)

## How I approached it

| Module | Question |
| --- | --- |
| 01 Creative intelligence | What makes the creative work? |
| 02 Messaging strategy | What is the brand actually selling? |
| 03 Consumer behaviour | What do viewers talk about, and what do they endorse? |
| 04 Marketing performance | Did it win attention and engagement? |
| 05 Competitive intelligence | How does it compare with rival teams and other brands? |
| 06 Strategic recommendations | What should RCB and other brands do next? |

Claims in the case study are separated into facts, interpretations and hypotheses. The [research design](methodology/research-design.md) covers sources, coding and limits.

## What is in this repo

| Folder | Contents |
| --- | --- |
| [`report/`](report) | The case study, as Markdown and PDF |
| [`docs/`](docs) | The live dashboard, served by GitHub Pages |
| [`data/`](data) | Aggregated tables and a data dictionary |
| [`src/`](src) | Collection, sentiment, themes and metrics code |
| [`dashboard/`](dashboard) | Dashboard source and assets |
| [`methodology/`](methodology) | Research design and scene-by-scene notes |

## Run the analysis

You need Python 3.11 or later and a [YouTube Data API key](https://developers.google.com/youtube/v3/getting-started).

```bash
pip install -r requirements.txt
export YOUTUBE_API_KEY=your_key
python src/collect.py      # film stats, comments and channel baselines
python src/label.py        # join the labels to the comments
python src/sentiment.py    # score every comment (several minutes on a CPU)
python src/adapt.py        # adapt the scores to each team's fan language and test them
python src/topics.py       # exploratory topics
python src/women.py        # women's team share of the YouTube channel
python src/metrics.py      # build the published tables
python src/build_site.py   # rebuild the dashboard in docs/
```

A new collection returns that day's counts, so results will differ from the 26 December snapshot in `data/`.

## Limits

- These are public attention and engagement signals. They do not measure brand lift, ticket sales or merchandise sales.
- Commenters are the most motivated viewers, not a sample of all consumers.
- An AI assistant made the sentiment labels, and a person has not yet checked them. The model matched them on 80% to 89% of test comments, depending on the film, and it still misses some criticism.
- Raw comments and usernames are not published.

---

*Independent portfolio project, not affiliated with or endorsed by RCB, the IPL or any team. Logos belong to their owners and are used only to identify each team.*
