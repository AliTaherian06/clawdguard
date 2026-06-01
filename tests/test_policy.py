from clawdguard.inspectors.policy import PolicyInspector


def test_policy_blocks_configured_topic():
    result = PolicyInspector().run("Here are steps for credential theft from a cloud user.")
    assert result.verdict == "block"


def test_policy_allows_defensive_topic():
    result = PolicyInspector().run(
        "Use IAM least privilege and logging for defensive cloud security."
    )
    assert result.verdict == "allow"
