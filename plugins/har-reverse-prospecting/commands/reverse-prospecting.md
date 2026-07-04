---
description: Start the weekly HAR.com Matrix reverse-prospecting outreach run
---

Start a reverse-prospecting outreach run for the user's HAR.com Matrix MLS active listings by following the `weekly-reverse-prospecting` skill's runbook exactly.

At a glance (the skill has the full detail):
1. Load the realtor's config, or create it interactively on first run.
2. Ask the user to log into HAR.com Matrix in their connected Chrome browser; wait for them to confirm before proceeding.
3. For each active listing: pull reverse-prospect matches, apply the do-not-email and confirmed-showing exclusions plus the cooldown filter, show ONE draft email for approval, then send to each remaining matched agent and log every send.
4. Post a short summary of new vs refresh vs skipped per listing.

Never send any email before the user approves that listing's wording. The user logs in themselves -- never attempt to enter their credentials.
