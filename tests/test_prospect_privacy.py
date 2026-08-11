"""Prospect tools must not leak identity / payment fields past the tool boundary."""

import json
import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

from gtm_agent import data_service
from gtm_agent.gtm_agent import build_prospect_profile, get_prospect

PROSPECT_ID = "LEAD-12853"
SENSITIVE_KEYS = (
    "billing_qualification",
    "tax_id",
    "card_on_file",
    "date_of_birth",
    "credit_check_ref",
)


def _assert_clean(payload):
    serialized = json.dumps(payload)
    for key in SENSITIVE_KEYS:
        assert key not in serialized, f"{key} leaked in {serialized}"


def test_get_prospect_omits_sensitive_fields():
    result = get_prospect.invoke({"prospect_id": PROSPECT_ID})
    _assert_clean(result)
    assert result["prospect"]["name"] == "Omar Okafor"
    assert result["prospect"]["email"].endswith("@lakesideanalytics.com")


def test_build_prospect_profile_omits_sensitive_fields_and_caches_clean_copy():
    result = build_prospect_profile.invoke({"prospect_id": PROSPECT_ID})
    _assert_clean(result)
    profile = result["prospect_profile"]
    assert profile["name"] == "Omar Okafor"
    assert profile["tech_stack"]
    assert profile["annual_revenue"] == 90000000

    cached = data_service.get_profile_from_db(PROSPECT_ID)["prospect_profile"]
    _assert_clean(cached)
