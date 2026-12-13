"""Fix 2: every fixture issue lands in the cluster its title, labels and body name."""

from quorum.github_issues import classify_issue, cluster_issues, fetch_issues

EXPECTED = {
    1116: "tools_and_security", 1113: "docs_and_dx", 1111: "docs_and_dx",
    1109: "docs_and_dx", 1107: "docs_and_dx", 1105: "tools_and_security",
    1104: "tools_and_security", 1103: "cli_and_doctor", 1098: "cli_and_doctor",
    1097: "cli_and_doctor", 1095: "docs_and_dx", 1089: "cli_and_doctor",
    1088: "cli_and_doctor", 1087: "providers_and_llm", 1086: "tools_and_security",
    1084: "memory_and_runtime", 1082: "cli_and_doctor", 1081: "providers_and_llm",
    1080: "memory_and_runtime", 1077: "ci_and_release", 1075: "config_and_storage",
    1074: "providers_and_llm", 1068: "providers_and_llm", 1066: "config_and_storage",
    1055: "config_and_storage", 1054: "memory_and_runtime", 1052: "ci_and_release",
    1051: "ci_and_release", 1050: "providers_and_llm", 1046: "memory_and_runtime",
}


def test_fix2_every_fixture_issue_has_its_checked_cluster():
    issues, _ = fetch_issues(offline=True, limit=30)
    got = {issue.number: classify_issue(issue) for issue in issues}
    assert got == EXPECTED


def test_fix2_release_and_daemon_issues_leave_docs_cluster():
    issues, _ = fetch_issues(offline=True, limit=30)
    docs = {i.number for i in cluster_issues(issues).get("docs_and_dx", [])}
    assert 1077 not in docs
    assert 1054 not in docs
