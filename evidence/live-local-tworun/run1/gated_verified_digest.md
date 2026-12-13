- [VERIFIED] cluster-providers_and_llm: The OpenMinion SDK leaks Gemma 4 tool calls in subagent runs due to lack of detection and parsing for its native call syntax, and the Cortensor provider incorrectly reports a configured session when no session_id is set.
- [VERIFIED] cluster-config_and_storage: The storage subsystem causes unbounded growth of `.bak/` directories because snapshots are taken on every Agent run regardless of schema migration status (1125).
- [VERIFIED] issue-1133: Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- [VERIFIED] issue-1121: Issue #1121 reports the need to add a read-only `openminion import claude-code --dry-run` planner to report the migration plan without writing data.
<!-- 6 claim(s) held for review in held_claims.md; not written here -->
