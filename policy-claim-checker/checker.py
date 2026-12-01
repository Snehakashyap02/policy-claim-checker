"""Deterministic, no-API policy answer checker."""
from __future__ import annotations
import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "for",
    "from", "has", "have", "if", "in", "is", "it", "may", "of", "on",
    "or", "our", "shall", "should", "the", "their", "then", "there", "this",
    "to", "under", "we", "will", "with", "you", "your",
}
NEGATIONS = {"not", "never", "no", "cannot", "can't", "won't", "without"}
WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?", re.I)

@dataclass
class ClaimVerdict:
    claim: str
    verdict: str
    matched_terms: list[str]
    missing_terms: list[str]
    reason: str

def terms(text: str) -> set[str]:
    return {w.lower() for w in WORD_RE.findall(text)
            if w.lower() not in STOPWORDS and len(w) > 1}

def split_claims(answer: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", answer.strip())
    return [p.strip(" \t-•") for p in parts if p.strip(" \t-•")]

def check_claim(reference: str, claim: str) -> ClaimVerdict:
    ref_terms, claim_terms = terms(reference), terms(claim)
    if not claim_terms:
        return ClaimVerdict(claim, "UNCERTAIN", [], [], "No meaningful terms to compare.")
    matched = sorted(claim_terms & ref_terms)
    missing = sorted(claim_terms - ref_terms)
    coverage = len(matched) / len(claim_terms)
    ref_neg = bool(NEGATIONS & set(WORD_RE.findall(reference.lower())))
    claim_neg = bool(NEGATIONS & set(WORD_RE.findall(claim.lower())))
    if coverage >= 0.80 and ref_neg != claim_neg:
        verdict, reason = "UNCERTAIN", "Most terms appear, but negation differs; review manually."
    elif coverage >= 0.80:
        verdict = "SUPPORTED"
        reason = f"{len(matched)}/{len(claim_terms)} meaningful claim terms appear in the reference."
    elif coverage < 0.40:
        verdict = "NOT_SUPPORTED"
        reason = f"Only {len(matched)}/{len(claim_terms)} meaningful claim terms appear in the reference."
    else:
        verdict = "UNCERTAIN"
        reason = f"Partial lexical overlap: {len(matched)}/{len(claim_terms)} meaningful claim terms."
    return ClaimVerdict(claim, verdict, matched, missing, reason)

def check_answer(reference: str, answer: str) -> dict:
    claims = [check_claim(reference, c) for c in split_claims(answer)]
    overall = ("NOT_SUPPORTED" if any(c.verdict == "NOT_SUPPORTED" for c in claims)
               else "UNCERTAIN" if any(c.verdict == "UNCERTAIN" for c in claims)
               else "SUPPORTED")
    return {"overall": overall, "claims": [asdict(c) for c in claims]}

def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a policy reference.")
    parser.add_argument("--reference", required=True, help="Path to reference text file")
    parser.add_argument("--answer", required=True, help="Answer text, in quotes")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()
    reference = Path(args.reference).read_text(encoding="utf-8")
    result = check_answer(reference, args.answer)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Overall verdict: {result['overall']}")
        for i, claim in enumerate(result["claims"], 1):
            print(f"\n{i}. [{claim['verdict']}] {claim['claim']}")
            print(f"   {claim['reason']}")
            if claim["missing_terms"]:
                print("   Terms not found: " + ", ".join(claim["missing_terms"]))

if __name__ == "__main__":
    main()
