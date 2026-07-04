# HAR Matrix Reverse Prospecting

A Claude Code plugin that runs your weekly **reverse-prospecting** outreach on HAR.com's Matrix MLS. For each of your active listings it finds the agents whose buyer clients match, and emails each one an invitation to show the home to their client — through Matrix's own compose page, after you approve the wording. It skips agents you've contacted recently, anyone on your do-not-email list, and anyone who already has a confirmed showing, and it logs every send to a spreadsheet.

It's **semi-automated by design**: you log into Matrix yourself, and you approve the email wording once per listing before anything sends. Claude does the repetitive part — pulling matches, filtering, composing, sending one-by-one, and logging.

---

## What you need first

- **Claude Code** with the **Claude for Chrome** browser extension connected, pointed at a browser where you're signed into HAR.com Matrix.
- A **HAR.com Matrix MLS** account with active listings, plus **ShowingSmart** access (reachable from the Matrix/HAR dashboard).
- **Python 3** with `openpyxl` (`pip3 install openpyxl`) — used for the activity-log spreadsheet and the helper scripts.

> **Scope:** This is built specifically for **HAR.com Matrix MLS + ShowingSmart** (greater Houston). If your MLS uses a different platform, the workflow logic still applies but the navigation steps would need adapting.

---

## Install

From an interactive `claude` session:

```
/plugin marketplace add <marketplace-location>
/plugin install har-reverse-prospecting@asrani-realtor-tools
```

`<marketplace-location>` is wherever this marketplace is hosted — a local folder path, or a git repo once the marketplace owner has published it. (If you received this as a folder, point the first command at the folder that contains `.claude-plugin/marketplace.json`.)

---

## First-run setup (once)

The first time you run it, Claude will offer to create your personal config. Nothing about any specific realtor is baked into the plugin — this file is where *your* details live. It's saved to `~/.claude/reverse-prospecting-config.json`:

```json
{
  "agent_name": "Jane Realtor",
  "agent_first_name": "Jane",
  "never_email": [
    { "name": "Jane Realtor", "email": "jane@yourbrokerage.com" },
    { "name": "Business Partner", "email": "partner@yourbrokerage.com" }
  ],
  "activity_log_path": "~/Reverse Prospecting/Reverse Prospecting Activity Log.xlsx",
  "refresh_days": 28
}
```

- **`agent_first_name`** — the name Matrix greets you by (used to confirm you're logged in).
- **`never_email`** — you (so you never email yourself) plus any teammates/partners you don't want contacted.
- **`activity_log_path`** — where the send-history spreadsheet lives. Created automatically if missing.
- **`refresh_days`** — how many days before an already-contacted agent is eligible again (see below). Default 28.

See `config.example.json` for a copy you can adapt by hand.

---

## Running it

Either say something like *"run my reverse prospecting"* or use the command:

```
/reverse-prospecting
```

Then:
1. Claude asks you to log into Matrix in your browser and waits.
2. For each active listing it pulls the matching agents, filters them, and shows you **one** draft email.
3. You approve the wording (or ask for tweaks). That approval covers every agent on that listing for this run.
4. Claude sends each agent their own copy and logs it, then moves to the next listing.
5. You get a short summary at the end.

---

## How the weekly cadence works ("new + monthly refresh")

To avoid spamming the same agents every week, each run checks your activity log per listing:

- **New match** (never emailed about this listing) → emailed this week.
- **Emailed `refresh_days`+ days ago** → emailed again with fresh wording (a monthly refresh).
- **Emailed within the last `refresh_days` days** → skipped this week.

So the **first** run for a listing emails everyone matched, and every week after is much smaller. You can change the window with `refresh_days`.

### Scheduling it weekly

Ask Claude to "set up a weekly reminder to run reverse prospecting" — it can create a scheduled task (e.g. Mondays at 9am) that nudges you to log in and kicks off the flow. Because you have to log in and approve wording, the schedule starts the interactive run; it doesn't fire fully unattended.

---

## What it will and won't do (safety)

- It **never sends** an email before you approve that listing's wording.
- **You** log into Matrix — Claude never handles your password.
- Emails go out through Matrix's own compose page (so they carry the listing link), not through your personal email.
- Nothing is sent anywhere external; the only file it writes is your local activity-log spreadsheet.

---

## Good to know

- **Matrix has no bulk send**, so every agent is a separate compose-and-send. Your first full pass across all listings can be a few hundred emails; every week after is small thanks to the cadence above. Runs resume cleanly if you stop partway.
- The activity log is a normal `.xlsx` you can open in Excel or Numbers anytime.

---

## License

MIT — see [LICENSE](LICENSE).
