"""Tests for the GTM data-access layer."""

import os

# The agent module builds a ChatOpenAI client at import time; the tests never
# call a model, so a placeholder credential is enough.
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ["LANGSMITH_TRACING"] = "false"

import pytest

from gtm_agent import data_service
from gtm_agent.gtm_agent import build_prospect_profile
from gtm_agent.gtm_records import PROSPECTS

PROSPECT_ID = "LEAD-39002"


@pytest.fixture
def prospect_id():
    original = list(PROSPECTS[PROSPECT_ID]["tech_stack"])
    data_service._PROFILES.pop(PROSPECT_ID, None)
    yield PROSPECT_ID
    PROSPECTS[PROSPECT_ID]["tech_stack"] = original
    data_service._PROFILES.pop(PROSPECT_ID, None)


def test_update_prospect_info_persists_technology(prospect_id):
    assert "Kafka" not in data_service.fetch_tech_stack(prospect_id)
    # Prime the profile cache so a stale profile would be served on re-read.
    build_prospect_profile.invoke({"prospect_id": prospect_id})

    result = data_service.update_prospect_info(prospect_id, "Kafka")

    assert result["updated"] is True
    assert result["persisted"] is True
    assert "Kafka" in result["tech_stack"]
    assert "Kafka" in data_service.fetch_tech_stack(prospect_id)
    profile = build_prospect_profile.invoke({"prospect_id": prospect_id})["prospect_profile"]
    assert "Kafka" in profile["tech_stack"]


def test_update_prospect_info_unknown_prospect():
    assert data_service.update_prospect_info("LEAD-00000", "Kafka") == {
        "updated": False,
        "found": False,
    }
