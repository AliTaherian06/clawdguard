from clawdguard.inspectors.pii_scanner import PiiScanner


def test_input_pii_flags_not_blocks():
    result = PiiScanner("input").run("Contact me at student@example.com")
    assert result.verdict in {"flag", "allow"}
    if result.verdict == "flag":
        assert "EMAIL_ADDRESS" in result.reason


def test_output_pii_blocks():
    result = PiiScanner("output").run("The SSN is 123-45-6789.")
    assert result.verdict == "block"
