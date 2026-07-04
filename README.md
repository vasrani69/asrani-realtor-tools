# Asrani Realtor Tools — Claude Code plugin marketplace

This folder is a **Claude Code plugin marketplace** in the standard format. It currently contains one plugin:

- **`har-reverse-prospecting`** — weekly reverse-prospecting outreach for HAR.com Matrix MLS. See [`plugins/har-reverse-prospecting/README.md`](plugins/har-reverse-prospecting/README.md) for the full write-up.

```
reverse-prospecting-marketplace/
├── .claude-plugin/
│   └── marketplace.json                # marketplace catalog (lists the plugin)
└── plugins/
    └── har-reverse-prospecting/         # the plugin itself
        ├── .claude-plugin/plugin.json   # plugin manifest
        ├── skills/weekly-reverse-prospecting/
        │   ├── SKILL.md                 # the workflow runbook
        │   └── scripts/                 # cooldown filter, batch logger, log creator
        ├── commands/reverse-prospecting.md   # /reverse-prospecting command
        ├── config.example.json
        ├── README.md
        ├── CHANGELOG.md
        └── LICENSE
```

## Try it locally

From an interactive `claude` session, point the marketplace-add command at this folder (the one containing `.claude-plugin/marketplace.json`):

```
/plugin marketplace add /path/to/reverse-prospecting-marketplace
/plugin install har-reverse-prospecting@asrani-realtor-tools
```

Then run `/reverse-prospecting` (or just ask Claude to "run my reverse prospecting"). On first run it will help you create your personal config.

## For marketplace maintainers (e.g. augmentclaude)

To list this plugin in your own marketplace, drop the `plugins/har-reverse-prospecting/` folder into your marketplace repo and add an entry to your `marketplace.json`. Adjust `source` to wherever you place it:

```json
{
  "name": "har-reverse-prospecting",
  "source": "./plugins/har-reverse-prospecting",
  "description": "Weekly reverse-prospecting outreach for HAR.com Matrix MLS: match buyer's agents to your active listings and invite them to show, with per-listing wording approval and send logging.",
  "version": "1.0.0",
  "author": { "name": "Vic Asrani", "email": "vasrani@gmail.com" }
}
```

`source` also accepts a GitHub repo (`{ "source": "github", "repo": "vasrani69/asrani-realtor-tools" }`) or a git URL if you'd rather host it separately. The bundled `.claude-plugin/marketplace.json` here is a complete, valid example you can copy from.

## Adding more tools later

This marketplace is built to hold multiple plugins. To add another tool:

1. Create a new folder under `plugins/` (e.g. `plugins/my-next-tool/`) with its own `.claude-plugin/plugin.json` and components.
2. Add an entry to the `plugins` array in `.claude-plugin/marketplace.json` pointing at it:
   ```json
   { "name": "my-next-tool", "source": "./plugins/my-next-tool", "description": "...", "version": "1.0.0" }
   ```
3. Commit and push. Users pick up the new plugin with `/plugin marketplace update` and install it with `/plugin install my-next-tool@asrani-realtor-tools`.

## Notes

- The marketplace name in `.claude-plugin/marketplace.json` is `asrani-realtor-tools`.
- Author and license (`MIT`) are set in the plugin manifest and `LICENSE`; edit them if you're redistributing under different terms.
