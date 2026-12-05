# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/iamsettt1/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/iamsettt1/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page illustrated newspaper front page summing up Friday 4 December 2026: 44 verified stories from 9 regions — 13 drawn scene cards with headlines, context and verification tags, a numbers strip, a UTC timeline, a pinned world map, and briefs for the remaining 31 stories, sized to stay legible at thumbnail size.

## v4 — illustrated rebuild (design fix)

v3 failed its field panel decisively (0/10 wins, avg 0.250) against the real top 10. The date fix worked — criterion 1 was cited in only 1 of 20 calls — but the loss was structural: our text-only digest loses on craft/readability to every rival ("plain text list with no pictures", "dense wall of tiny text"). v4 is a full design rebuild on v3's verified content: masthead, FRIDAY IN NUMBERS strip, 3 lead scene cards + 10 small scene cards (all 13 scenes drawn with PIL primitives — flat vector-style illustrations, no photos), THE DAY IN UTC timeline with verified times, a WHERE IT HAPPENED map with numbered pins, ALSO ON briefs for the remaining 31 stories, and a CONFIRMED / OFFICIAL / CLAIM / REPORTED / TODAY legend. Content changes: Kyiv Day of Mourning, RBI +50bp hike to 6.00%, KOSPI −5.01%, and the Woolworths 14M-record breach all added as verified genuine 4-Dec events (see gate/audit_event_dates.md); Gaza Force Soon reframed to Mladenov's Friday AP interview; Bolton and Trump Forum marked TODAY / DUE, never asserted as done. 44 stories, 9 regions, 43 sources named on the page.

## v3 — date-discipline fix

v2 passed its alt panel 4/4, but an event-date audit found 24 of its 40 stories were predated — their events happened before Friday 4 December, which violates the judge's criterion 1 (one day's news, date named) against the real field. v3 is a content fix on the same design: 23 stories replaced with verified genuine 4-Dec events from named reporting (the Epstein files bill, Milei taking the Mercosur chair, Lula's fiscal plan and new security ministry, EU firearms rules, France's first SAFE payout, the Gaza force and storm, Turkana crude, the Abby Choi verdict, Duterte testifying, and more), 3 reframed to the genuine Dec 4 development of the same story (Papua toll now 62, 92 held in Sorong, Sydney 41.7C with Victoria spared), and 3 contexts corrected to the actual Dec 4 facts (US jobs −6,000 / 4.0%, Cool Japan abolition announced, chess 5.5–3.5). Every story on the page happened, or was first reported, on Friday 4 December 2026; the full audit (event date + first-report date + source per story) is in the workspace's `gate/audit_event_dates.md`, and the story list with verdicts in `gate/stories.json`.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=9j3w1sg2&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
