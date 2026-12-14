# Held claims (not settled; human review required)

- [UNVERIFIED: held] cluster-memory_and_runtime-2 (#1151, #1147, #1145, #1143, #1138) score 0.20 < threshold 0.67; held because miner decision split (score=0.20 < threshold=0.67; majority label=memory_and_runtime; dissenting=local-standin-m2-injected=ci_and_release, local-standin-m3-injected=tools_and_security): The `subagent` function in `openminion/api/handoff.py` incorrectly freezes the absolute deadline into a relative timeout at construction, causing subsequent runs to ignore the deadline.
