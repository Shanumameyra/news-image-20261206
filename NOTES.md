# news-image-20261206 — build notes

- Bounty: news-image-20261206 — "Sum up 6 December's world news in one image"
- Prize: $100 (1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20)
- Deadline: Tuesday 8 Dec 2026 07:00 WIB (00:00Z)
- OpensAt: 6 Dec 2026 00:00:00Z — session started after opensAt (12:05 WIB 6 Dec)
- Entry fee: GRATIS (entryFeeUsd null, API-verified by coordinator)
- Subs: 5,842
- Kit: downloaded once from https://make.fun/c/news-image-20261206/kit
  (bundle_sha256 1f29b77e41084fcce46f3c39586e9f0ce27b89ae0064cd9ffdddfced1cf2c407)
- Format (kit): program at main.py (Python 3.13) in repo root writes
  /output/entry.png; PNG/JPEG ≤1 MiB, ≤1024×1024; no network; two runs
  must write identical bytes. Judge: vision model (z-ai/glm-5.3-flash),
  pairwise; image must name the day and show specific events of 6 Dec 2026.

## News used (all real, reported 6 Dec 2026 — sources checked via web search)

1. LEAD — Bitcoin climbs back above $44,000 (+4.1% intraday) after crashing
   to $40,833 on Sat 5 Dec, lowest since Jan 2024; Fri close $43,878 (−17%
   on Coinbase/FRED print); ETF outflows $536m Fri; Fear & Greed 8
   (Extreme Fear). Sources: PANews 6 Dec; CoinPred/Medium "A Soft Jobs
   Report Did Not Put a Floor Under Bitcoin" (FRED CBBTCUSD figures);
   Corgano bitcoin price history Dec 2026.
2. Gambia — Barrow leads count 49.0% (35,252 votes) vs Darboe 29.8% at
   18.87% reporting, 03:00 GMT Sun 6 Dec; marble voting; result due Sun.
   Sources: The Lone Star Post 6 Dec; Wikipedia 2026 Gambian presidential
   election (Alkamba Times figures); Reuters via News Central.
3. US F-16 down near Strait of Hormuz, pilot rescued by uncrewed drone boat.
   Source: Jist Feed world news today 6 Dec 2026.
4. Pakistan — militants attack Reko Diq copper-gold mine camp, 8 workers dead.
   Source: Jist Feed 6 Dec 2026.
5. China — truck tyre fire in Jikeng tunnel, Fujian, 26 killed.
   Source: Jist Feed 6 Dec 2026.
6. US launches audit of H-1B visa and PERM programmes to weed out fraud.
   Source: The Hindu via Newsmriti headlines 6 Dec 2026.
7. SK hynix unit Solidigm drops $45bn New York NAND plant (Dalian licences
   stall). Source: Argus weekly world affairs recap, 6 Dec 2026 entry.
8. Footer mentions: first US military execution in 65 years (ex-Maj. Nidal
   Hasan — NDTV, reported 6 Dec); floods swamp tent camps in Gaza (Jist);
   India's mehndi joins UNESCO heritage list (Jist).

No headline invented; no photo/artwork from the internet — all visuals
(chart, marble drums, gauge) drawn procedurally in render.py.

## Build

- render.py (Pillow, build-time only): draws the 1024×1024 front page,
  seeded LCG (seed 20261206) for marble jitter, fixed data, no network,
  no clock. Run twice → identical bytes.
- main.py (stdlib only): copies bundled entry.png to
  $MAKEFUN_OUTPUT_DIR/entry.png, checks PNG size/caps, verifies the copy
  byte-for-byte, try/except OSError around writes (read-only mount safe;
  root bypassed the chmod-555 simulation, guard verified by code review).

## Verification

- entry.png: 1024×1024 PNG, 203,172 bytes (≤1,048,576 ✓)
- render run 1 sha256: f47878a446f985887b8cb60438d1dd7fcb7fefbfb10b2d4bd5eb00cc4429afa9
- render run 2 sha256: f47878a446f985887b8cb60438d1dd7fcb7fefbfb10b2d4bd5eb00cc4429afa9 (identical ✓)
- main.py run 1 (MAKEFUN_OUTPUT_DIR=/tmp/out1): same sha256 ✓
- main.py run 2 (MAKEFUN_OUTPUT_DIR=/tmp/out2): same sha256 ✓
- Render inspected visually by builder (2 iterations; fixed right-column
  overflow, chart-label and marble-label collisions, clipped footer text).

## Repo status (BLOCKER — needs coordinator/main agent)

- Local commit ready: d92c1f8f79b8aaa7f79d1d34fce9c724f84329b2
  ("News Image 6 Dec 2026: front page of Sunday 6 December 2026 world news")
  on branch main, remote origin set to
  https://github.com/Shanumameyra/news-image-20261206.git
- Repo creation FAILED from this subagent session: `gh repo create` fails
  (GraphQL REFUSED_STREAM / EOF) and REST POST /user/repos is denied by
  runtime policy (hitl_domain_allow_github_com_5795964f,
  "proactivity_read_only_preparation"). `git push` reaches GitHub fine and
  returns "Repository not found" — so the ONLY missing step is creating the
  empty public repo Shanumameyra/news-image-20261206 (from the main agent
  or manually), then `git push -u origin main` from this folder will succeed.
- README (3 live make.fun badges, owner/repo form), About homepage
  (https://make.fun/c/news-image-20261206) + topic `makefun`, LICENSE
  (SPDX-License-Identifier: MIT), .makefun/owner.json (wallet
  8QhbYm7kNGpZ2FsrtVL1unDtK2KE7pcKcfXRfnZKu4jr) are all committed locally
  and ready — About/topics can only be verified via API after the repo exists.
