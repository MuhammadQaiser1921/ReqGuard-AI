from app.agents.statement_agent import StatementSegmentationAgent


def test_segment_agent_creates_ids_and_statements() -> None:
    text = """
    1. The system should be fast.
    2. Response time shall be under 200 ms.
    """
    agent = StatementSegmentationAgent()
    out = agent.segment(text)

    assert len(out) == 2
    assert out[0].id == "R001"
    assert "system should be fast" in out[0].text.lower()


def test_segment_agent_splits_single_line_sentences() -> None:
    text = "The system should be fast. Response time shall be under 200 ms. Logs shall be retained for 30 days."
    agent = StatementSegmentationAgent()
    out = agent.segment(text)

    assert len(out) == 3
    assert out[2].id == "R003"


def test_segment_agent_splits_paragraph_into_statements() -> None:
    text = (
        "The system shall allow users to register and log in; "
        "the system shall send an email verification link. "
        "The platform shall maintain 99.9% uptime."
    )
    agent = StatementSegmentationAgent()
    out = agent.segment(text)

    assert len(out) >= 3
    assert out[0].id == "R001"
    assert "register" in out[0].text.lower()
