"""Hybrid fusion of rules + LLM."""
from src.extractor import detect


def test_hybrid_agreement_bumps_confidence(by_id):
    # m02: rules and the (mock) LLM both say meeting -> confidence nudged up.
    det = detect(by_id["m02"])
    assert det.is_meeting
    assert det.agreement is True
    assert det.info.confidence >= 0.93


def test_hybrid_recovers_rule_miss(by_id):
    # m11: rules miss it, LLM catches it -> hybrid still returns meeting,
    # and records that the two detectors disagreed.
    det = detect(by_id["m11"])
    assert det.is_meeting is True
    assert det.rule_says_meeting is False
    assert det.agreement is False


def test_hybrid_rejects_rule_false_positive(by_id):
    # m13: rules fire, LLM rejects -> hybrid trusts the LLM.
    det = detect(by_id["m13"])
    assert det.rule_says_meeting is True
    assert det.is_meeting is False
    assert det.agreement is False
