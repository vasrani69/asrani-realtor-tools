# Changelog

## 1.0.0
- Initial release: weekly HAR.com Matrix reverse-prospecting workflow, shipped as a `weekly-reverse-prospecting` skill plus a `/reverse-prospecting` command.
- Per-user config (`~/.claude/reverse-prospecting-config.json`) for identity, do-not-email list, activity-log location, and refresh window — no realtor-specific details baked into the plugin.
- "New + monthly refresh" cadence so agents aren't re-emailed every week.
- Per-listing wording approval gate before any send.
- Exclusions: your do-not-email list plus any agent with a confirmed ShowingSmart showing.
- Lean per-agent send loop and batched activity-log writes.
- Helper scripts: `cooldown_skips.py` (cadence filter), `log_sends.py` (batch logging), `init_log.py` (create the log).
