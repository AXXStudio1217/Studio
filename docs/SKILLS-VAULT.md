# 技能備份（skills-vault）

`AXXStudio1217/skills`（私有）是 `~/.hermes/skills/` 的快照備份。

- 內容：`skills/`（111 個 SKILL.md、644 個檔）、`MANIFEST.json`（每檔 sha256）
- 同步：`python3 ~/.hermes/scripts/skills_vault_sync.py`
- 週期：cron 每週一 03:00（不定期也會手動跑）
- 不備份：`.locks`、`.hub`、`.usage.json`、`.curator_ledger.jsonl`、`.curator_state`、`.bundled_manifest`、`__pycache__`、憑證
- 還原：`cp -a skills/. ~/.hermes/skills/`
