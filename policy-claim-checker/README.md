# Policy Claim Checker

A small Python CLI that checks each sentence in an AI-generated support answer against a reference policy document. It uses deterministic word overlap; no API key, external package, or network access is needed.

## Run

Requires Python 3.10+.

```bash
python checker.py --reference policy.txt --answer "Customers may request a refund within 30 days of purchase if they provide the order number."
```

For JSON output:

```bash
python checker.py --reference policy.txt --answer "Digital gift cards are non-refundable." --json
```

Run tests and all three examples:

```bash
python -m unittest discover -s tests -v
```

## Verdicts

- `SUPPORTED`: at least 80% of meaningful words in the claim appear in the reference.
- `NOT_SUPPORTED`: fewer than 40% appear in the reference.
- `UNCERTAIN`: partial overlap, or a possible negation mismatch.

The overall verdict is cautious: any unsupported claim makes the answer `NOT_SUPPORTED`; otherwise any uncertain claim makes it `UNCERTAIN`.

## Examples

`examples/cases.json` contains self-authored supported, unsupported, and in-between cases. Tests execute all three and verify claim-by-claim output.

## What it gets wrong / what I'd change

This is a lexical baseline, not a semantic entailment model. It may reject valid paraphrases that use different words, and may accept misleading statements that reuse policy vocabulary but change the meaning (such as changing who qualifies). Negation checking is intentionally conservative and can raise false alarms because it compares the whole reference document with each claim.

My first improvement would be sentence-level semantic entailment with explicit contradiction detection, while keeping `UNCERTAIN` for human review. A production system should not silently treat these heuristic verdicts as ground truth.
