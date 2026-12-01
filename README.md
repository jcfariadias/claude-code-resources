# claude-code-resources

Plugins and skills for [Claude Code](https://claude.com/claude-code) and Claude (Cowork / claude.ai), packaged as a plugin marketplace.

## Install

```
/plugin marketplace add jcfariadias/claude-code-resources
/plugin install <plugin-name>@claude-code-resources
```

## Plugins

| Plugin | Description | Language |
|---|---|---|
| [registo-alimentar](plugins/registo-alimentar) | Log meals, workouts and macros to your own spreadsheet (Google Sheets, Excel/Microsoft 365 or a local `.xlsx`) with the Portuguese INSA food composition table bundled. Daily and weekly calorie/protein/deficit balance. | 🇵🇹 Português |

## Layout

```
.claude-plugin/marketplace.json   # marketplace manifest
plugins/<name>/
  .claude-plugin/plugin.json      # plugin manifest
  skills/<skill>/SKILL.md         # skills (+ references/, scripts/, templates/)
```

To add a plugin: create `plugins/<name>/` with a `.claude-plugin/plugin.json`, then add an entry to `.claude-plugin/marketplace.json`.

## License

Code and docs: [MIT](LICENSE). Bundled third-party data keeps its own terms (see LICENSE and each plugin's README).
