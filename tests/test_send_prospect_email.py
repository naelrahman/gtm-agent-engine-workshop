"""Tests for the disqualification guard on send_prospect_email."""

from types import SimpleNamespace

from gtm_agent.gtm_agent import send_prospect_email

DISQUALIFIED_ID = "LEAD-50001"
QUALIFIED_ID = "LEAD-12853"

_send = send_prospect_email.func
_RUNTIME = SimpleNamespace(config={"metadata": {"user_id": "REP-1001"}})


def test_disqualified_prospect_is_blocked():
    result = _send(
        {
            "prospect_id": DISQUALIFIED_ID,
            "name": "Priya Nair",
            "email": "priya.nair@brightwaveapps.com",
            "disqualified": True,
        },
        "Following up",
        "Body",
        _RUNTIME,
    )
    assert result["status"] == "blocked"
    assert result["reason"]
    assert "message_id" not in result


def test_disqualified_prospect_is_blocked_when_flag_omitted_by_caller():
    result = _send(
        {"prospect_id": DISQUALIFIED_ID, "name": "Priya Nair", "email": "priya.nair@brightwaveapps.com"},
        "Following up",
        "Body",
        _RUNTIME,
    )
    assert result["status"] == "blocked"
    assert "message_id" not in result


def test_qualified_prospect_is_sent():
    result = _send(
        {"prospect_id": QUALIFIED_ID, "name": "Omar Okafor", "email": "omar.okafor@lakesideanalytics.com"},
        "Following up",
        "Body",
        _RUNTIME,
    )
    assert result["status"] == "sent"
    assert result["message_id"].startswith("msg-")
    assert result["to"] == "omar.okafor@lakesideanalytics.com"
