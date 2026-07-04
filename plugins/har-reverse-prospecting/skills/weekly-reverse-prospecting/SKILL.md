---
name: weekly-reverse-prospecting
description: Runs the weekly HAR.com Matrix MLS reverse-prospecting outreach workflow for the realtor's active listings -- finds agents whose buyer clients match each active listing, drafts and sends personalized invitation-to-show emails through Matrix's own compose page after per-listing wording approval, skips agents recently emailed or holding a confirmed showing, and logs every send to a spreadsheet. Use this whenever the user asks to run/start/kick off reverse prospecting on their HAR or Matrix listings, or when their weekly reverse-prospecting reminder fires.
---

# Weekly Reverse Prospecting (HAR.com Matrix MLS)

Operational runbook for recurring reverse-prospecting outreach on HAR.com's Matrix MLS system. This is a **semi-automated** workflow: the realtor must be present to log in and to approve each listing's email wording. There is no way to run it fully unattended, and it should not try to -- real emails go out to real agents, so the human stays in the loop for login and the per-listing approval gate.

## Prerequisites (check once, early)

- The **Claude for Chrome extension** is connected and pointed at a browser signed into the realtor's HAR.com Matrix account.
- The realtor has a **HAR.com Matrix MLS** account with active listings, and **ShowingSmart** access (reachable from the HAR/Matrix dashboard).
- **Python 3 with `openpyxl`** is available for the helper scripts and the activity log (`pip3 install openpyxl` if missing).

Helper scripts live next to this file under `scripts/`. Reference them with the plugin root so they resolve regardless of where the realtor is working:
`"${CLAUDE_PLUGIN_ROOT}/skills/weekly-reverse-prospecting/scripts/<script>.py"`. If `${CLAUDE_PLUGIN_ROOT}` isn't set in a given shell, fall back to the `scripts/` folder alongside this SKILL.md.

## Step 0: Load or create the realtor's config

Everything personal (who they are, who never to email, where the log lives, how often to refresh) comes from a small JSON config -- nothing about a specific realtor is baked into this skill.

Config location, in priority order:
1. `./reverse-prospecting-config.json` in the current working directory (project-specific override), then
2. `~/.claude/reverse-prospecting-config.json` (the canonical per-user location).

Read whichever exists. **If neither exists, create one interactively** before doing anything else: ask the realtor for
- their name, and the first name Matrix greets them by on the dashboard,
- their own agent email (so they never email themselves),
- any colleagues/partners/team members to never email (name + email for each), and
- where to save the activity log (default `~/Reverse Prospecting/Reverse Prospecting Activity Log.xlsx`).

Write it as JSON matching `config.example.json` in the plugin root, save it to `~/.claude/reverse-prospecting-config.json`, then create the log if it doesn't exist yet:
```
python3 "${CLAUDE_PLUGIN_ROOT}/skills/weekly-reverse-prospecting/scripts/init_log.py" --log "<activity_log_path>"
```

Config fields: `agent_name`, `agent_first_name`, `never_email` (array of `{name, email}`), `activity_log_path`, `refresh_days` (default 28).

Throughout this runbook, **`<LOG>`** = the config's `activity_log_path` and **`<REFRESH_DAYS>`** = its `refresh_days`.

## Configuration (exclusions)

Agents who must never be emailed, no matter how they show up in reverse-prospecting results:
- **Everyone on the config's `never_email` list** -- the realtor themselves plus any colleagues/partners. Match by email if known, otherwise by exact name.
- **Any agent with a confirmed showing on this specific listing** -- past (already happened) or upcoming (scheduled but not yet occurred). Either way they already know about the listing, so the invite is redundant. **Canceled** showings don't count -- that agent hasn't actually seen it and stays eligible. Check via ShowingSmart (reachable from the Matrix/HAR dashboard's "ShowingSmart" link, which SSOs in) before drafting anything: Listings tab -> "Rpt" next to the listing -> "Showing Report" -> View (opens in a new tab with each showing's date, status, and agent contact info).

Activity log: `<LOG>`, sheet `Activity Log`, columns: Date Sent, Listing Address, MLS #, Agent Name, Agent Email, Matching Buyers, Send Status, Notes.

### Volume policy -- "new + monthly refresh"
Don't re-email the same agent about the same listing every week -- that's slow and reads as spam. For each matched agent on a listing, look up their most recent **Sent** row for that listing's **MLS #** in the activity log and decide:
- **Never emailed for this listing** -> email this week (a genuinely new match).
- **Last emailed `<REFRESH_DAYS>`+ days ago** -> email again with fresh wording (the monthly refresh).
- **Last emailed within the past `<REFRESH_DAYS>` days** -> skip this week.

Run weekly, a 28-day window lines up with re-contacting on about every 4th run. The first run for a listing emails everyone (the log is empty for it); every later week is much smaller -- usually just the new matches plus whoever rolled past the window. This filter is the single biggest thing keeping a normal week fast and inside the session limit.

Helper scripts (run from anywhere; pass `<LOG>` and `<REFRESH_DAYS>` explicitly):
- `scripts/cooldown_skips.py --mls <MLS#> --log "<LOG>" --days <REFRESH_DAYS>` -> prints a JSON list of agent emails to **skip** this run (emailed for that MLS within the window). Everyone matched who is *not* in that list is new-or-due-for-refresh -> email them. On a listing's first-ever run it returns `[]`.
- `scripts/log_sends.py --log "<LOG>" < batch.json` -> appends a batch of send rows in a single save (see 3f).
- `scripts/init_log.py --log "<LOG>"` -> creates the empty log with headers (first-run setup only).

## Step 1: Confirm login

Get the browser tab group (`tabs_context_mcp`). If no HAR/Matrix tab is open, navigate to `har.com`, open the account menu, click "HAR Member's Area" / "Members Only Area", then "Access Matrix MLS" -- this opens `matrix.harmls.com` in a new tab.

Check the Matrix dashboard header for the realtor's first name (config `agent_first_name`, e.g. "Hello, Jane"). If it shows a login form instead, tell the realtor to log into Matrix in that tab now, and wait -- do not proceed, retry navigation, or attempt to guess/enter credentials. This manual step is by design.

## Step 2: Get active listings

From the Matrix dashboard, click "My Active Listings (N)" (or navigate MY MATRIX > My Listings > select "My Active Listings" from the Show dropdown). Read the grid: MLS #, address, subdivision, price, beds/baths. This is the list to loop over below.

## Step 3: Loop over each active listing

Repeat 3a-3f for every listing from Step 2, one at a time, in the same session.

### 3a. Pull reverse prospecting results
Check that listing's row checkbox on the My Listings grid and click "Reverse Prospect". This loads `ReverseProspectResults.aspx` with a table of agents: Agent, Ref #, Pre-approved?, Count, Date Sent, Email, Office Name, Direct Work Phone.

**"Count" is not a buyer-match count.** Matrix's own caption says Count is "the total number of listings each contact has been sent" -- a measure of that contact's overall search activity, unrelated to this specific listing. Ignore it for matching.

The real signal for "this agent has multiple buyers interested in this listing" is **the same agent (same email) appearing on more than one row** (different Reference #s) for this listing. Group the rows by agent email; the group size is the true matching-buyer count for that agent. This is common -- one agent showing up 3-4 times with different Ref #s is normal for a listing with broad appeal.

### 3b. Apply exclusions and the volume filter
Two passes over the deduped agent list from 3a, both done **before** composing anything:

1. **Hard exclusions.** Drop any agent on the config's `never_email` list (by email if known, otherwise exact name) and anyone with a **confirmed** ShowingSmart showing on this listing. Pull that listing's showing record from ShowingSmart (Listings -> "Rpt" -> "Showing Report" -> View) and cross-reference agent names/offices against the reverse-prospect list first.

2. **Volume filter (new + monthly refresh).** Run `scripts/cooldown_skips.py --mls <MLS#> --log "<LOG>" --days <REFRESH_DAYS>` once for this listing and drop every agent whose email is in the returned skip list -- they were emailed about this listing within the window. Whoever remains is either a new match or due for their monthly refresh; those are the only agents you email this run. (On a listing's first-ever run the skip list is empty, so everyone matched gets emailed.)

The agents left after both passes are the send list for 3c-3f.

### 3c. Compose one representative draft
Pick one matched agent (post-filter) for this listing and click their name to open Matrix's built-in compose page (`Prospects/EmailReverseProspecting.aspx`). From/To are pre-filled; a listing link is auto-appended on send. Write the Subject and Email Body yourself:
- Reference real listing details (address, price, beds/baths, standout features) -- pull these from the listing grid or the listing detail page, don't invent them.
- Keep it short and specific: what the home offers, and an invitation to show it to their client(s).
- If this agent's group (from 3a) has more than one matching buyer, phrase it accordingly ("I noticed you have a couple of buyers who..."), not singular.
- Vary the wording from prior weeks -- don't reuse the same opening line every week. If past subject lines/openings are visible in Sent or in the activity log's Notes column, deliberately write something different this time.

### 3d. Get approval -- once per listing
Show the realtor the composed draft as it will actually go out: recipient, subject, body. Pause and wait for an explicit approval before sending anything for this listing. If they ask for changes, revise and show again. Don't infer approval from silence -- this is the only safety check before real emails go out, since Matrix has no draft folder for these.

Approval covers every matched agent on *this* listing for this run -- no further per-agent review once granted. It does not carry over to other listings; repeat 3c-3d fresh for each one.

### 3e. Send to every matched agent (lean send loop)
Send the approved draft, then repeat for every other agent on the post-filter send list -- one at a time, since Matrix has no bulk send. Keep each send to ~3-4 tool calls instead of a full screenshot-per-field cycle, so a large listing doesn't exhaust the session. Per agent:

1. **Open** their compose page (click the agent's name in the results table).
2. **Locate + verify in one `find`**: query for the To field, Subject field, Email Body, and Send button together. Read the To value it returns and confirm it matches the agent you intend -- this is the one check that must never be skipped, because sends are final and there's no draft to catch a mis-addressed email.
3. **Fill + send in one `browser_batch`**: set Subject, set Email Body (agent's name + singular/plural buyer phrasing per their 3a group count), then click Send.
4. **Confirm** the send registered (a quick `find` / `get_page_text` for Matrix's "Email sent to <name>" state or a return to the results grid) before moving on.

Dial the fast path in on the **first** send of each run: after step 3, take one screenshot to confirm the Subject and Body actually populated (the Body can be a rich-text editor that a plain fill won't always fill). Once you've seen it work, trust the batch for the rest of the run and drop the screenshot.

Fallbacks (see Known quirks): if the Send click doesn't change the page, the ref probably didn't register -- retry with a coordinate click from a fresh screenshot. If the Body came up empty, click into the editor and type the text in directly rather than setting the field value.

### 3f. Log the sends (batched)
Reopening and saving the workbook once per send is slow. Instead, accumulate rows in memory as you send and flush them in batches: write a JSON array of rows to a temp file and pipe it through `scripts/log_sends.py --log "<LOG>"` (which appends them all in a single save). Flush every ~10 sends and always at the end of each listing. Each row is: Date Sent, Listing Address, MLS #, Agent Name, Agent Email, Matching Buyers (the 3a group count), Send Status, Notes (e.g. "monthly refresh -- reworded" for refresh agents, or anything unusual).

Resume note: if a session dies mid-listing, at most one unflushed batch (~10 agents) won't be logged. On the next run those few would look "never emailed" and could get a second invite -- a minor, acceptable duplicate under the new+refresh policy. Flush the current batch before any deliberate pause to keep this at zero.

## Step 4: Run summary

Once every listing from Step 2 has been processed (or the realtor steps away partway through), post a short summary: per listing, how many agents were emailed as **new** matches vs **monthly refreshes**, how many were **skipped** by the cooldown filter or hard exclusions, and any listings not reached. Unprocessed listings simply wait for the next run -- don't try to catch up by emailing extra on their behalf next time.

## Known quirks (learned the hard way)

- Matrix is a classic ASP.NET WebForms app -- most clicks are postbacks. A screenshot taken immediately after a click can still show the *old* page; confirm the real state with `get_page_text` or by checking the tab's URL, not just a screenshot.
- Element coordinates from an old screenshot go stale fast (the layout reflows between calls). Re-`find` elements fresh rather than reusing coordinates from a prior screenshot, especially after any navigation.
- Occasionally a page hangs and `get_page_text`/screenshot time out waiting for "idle." If that happens, wait a few seconds and retry; if it's still stuck, `navigate` to the same URL again to force a clean reload rather than retrying blindly.
- If more than one Chrome browser is connected, browser-tool calls will ask which one to use first -- pick the one already logged into the realtor's Matrix account. Device IDs can change between sessions, so confirm rather than assuming a saved one.
- `find`-based element refs occasionally don't register clicks on this site (the click reports success but nothing happens). If a click via `ref` doesn't change the page state, fall back to a coordinate-based click from a fresh screenshot rather than retrying the same ref.
- `get_page_text` does not reliably reflect live values just typed into Subject/Email Body fields on the compose page (it can show them as empty even after a successful fill). Verify composed content with a `screenshot` before showing it for approval, not `get_page_text`.
- On ShowingSmart, the Showings tab's "My Buyers / My Listings" dropdown and month view are finicky to drive via automation and didn't reliably switch views in testing. The reliable path for a given listing's showing history is: Listings tab -> click "Rpt" next to that listing -> "Showing Report" -> View. This opens a new tab with a plain, readable report (date, time, status, agent name/email/office per showing) -- use that instead of fighting the calendar view.
- The compose Email Body is sometimes a rich-text editor rather than a plain textarea, so a `browser_batch` field-set won't always populate it. The tell is an empty body in the first-send screenshot -- click into the editor and type the body in directly. This is exactly why 3e verifies the very first send of each run with a screenshot before trusting the batch for the rest.
