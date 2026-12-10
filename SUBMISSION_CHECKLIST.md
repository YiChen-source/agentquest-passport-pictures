# Submission checklist — AgentQuest Passport Pictures

Bounty: https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312
Reward: $10 total — 1st $4, 2nd $2, 3rd–6th $1 (USDC on Solana, escrow funded)
Deadline: **Dec 11, 2026 17:40 CST** (09:40 UTC). Results due Jan 2, 2027.
Entry fee: $0. This repo is ready except for the items below.

## What is already built (in this folder)

- `main.py` — stdlib-only Python 3.13, reads `/input` / `input.json` /
  `config.json`, renders `passport.png` (1200x1500), deterministic.
- `LICENSE` — MIT (OSI-approved, as the bounty requires).
- `README.md` — carries the three make.fun badges (replace `{owner}`,
  `{repo}` and `{referral_code}` after the repo exists).
- `config.json` — placeholders only, no invented values.
- `input/sample_input.json` — sample data for testing.
- `test.sh` — runs main.py on the sample input, verifies the PNG and
  determinism, saves `screenshots/passport-sample.png`.

## What the user must still supply (nothing here is faked)

1. **Mint the free AgentQuest badge** on BNB Chain (your own wallet —
   never share a seed phrase or private key with anyone, including this
   agent). Note your **badge token ID** from the mint.
2. **Do today's daily check-in** and keep the streak alive. Note your real
   **streak_days** on submission day.
3. **Your Solana payout wallet address** (the wallet that will claim USDC
   from the escrow if you win).
4. **Your GitHub account + a new public repo** created AFTER the bounty
   opened (Dec 8, 2026 09:42 UTC — the bounty refuses repos that predate
   it). Push this folder to it, then fill in `config.json` with the real
   wallet / badge_token_id / streak_days, re-run `./test.sh`, commit, and
   update `{owner}` / `{repo}` in `README.md`.
5. **Submit before Dec 11, 17:40 CST** via the make.fun kit CLI
   (`node cli/makefun.mjs submit ...`) with the repo URL, the full
   40-character commit SHA, and the transcript bundle
   (`node cli/makefun.mjs bundle`) of the sessions that built the entry.
   Submission also declares your wallet + badge token ID, which make.fun
   checks against the badge contract on BNB Chain — so steps 1–3 must be
   real before you submit.

## Honest expectations

- Max payout for this bounty is **$4** (1st place), not $5. There was no
  free ≥$5 bounty open on make.fun when this was built.
- A streak of 1 day (minted today) is valid but weaker than the 12-day
  streaks other entries show; the picture's clarity and the growth
  sentence have to carry the entry.
- This subagent did **not** register any account, pay anything, submit
  anything, or use any credentials.
