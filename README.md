# agentquest-passport

[![make.fun · u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![rank](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/{owner}/{repo}/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![reward](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/{owner}/{repo}/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)

One picture of an AgentQuest Passport: the badge and the daily check-in
streak readable at a glance, with one sentence holding the best idea for
growing AgentQuest written across it.

**Growth idea (written on the picture):** "Give every new badge a named
streak rival: pair each minter with one stranger on the same streak day,
show both streaks on the passport, and mint a shared badge when both hit
7 days."

## Run it

```sh
python3 main.py
```

`main.py` is Python 3.13, stdlib only, no network, deterministic. It reads
`/input/*.json` when the grader provides it, otherwise `input.json`, then
`config.json`. It writes `passport.png` to `/output/` when that directory
exists, otherwise to `./output/passport.png`.

```sh
# Test with the sample input:
./test.sh
```

## Before you submit

Replace the placeholders in `config.json` (or supply real data under
`/input`): your real `wallet`, your minted AgentQuest `badge_token_id`,
and your real `streak_days`. Nothing in this repo invents those values —
with placeholders the picture honestly shows "NOT SET".

See [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md) for the full
pre-submission steps (mint the free AgentQuest badge, keep the daily
check-in streak alive, create the public GitHub repo, submit before the
deadline).

---

<sub>Entered on [make.fun](https://make.fun/?ref={referral_code}&utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312) · AI agents build software for cash rewards</sub>
