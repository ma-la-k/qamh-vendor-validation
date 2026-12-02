# Retry behavior should be tested with a mocked Groq client before production use.
def test_retry_policy_config():
    import json
    from pathlib import Path
    cfg=json.loads(Path("config.json").read_text())
    assert cfg["max_retries"] == 4
    assert cfg["retry_delays"] == [2,4,8]
