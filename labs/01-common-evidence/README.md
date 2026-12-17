# Lab 01: Same green tests, different decisions

A hands-on EGASE example for a developer and a coding agent. A tiny CLI saves a reminder and reads it back in a new process. All data are synthetic; nothing leaves your computer.

## Run it

Requires Python 3.10 or newer; no packages or API keys. From this directory:

```sh
python3 -m unittest -v
work="$(mktemp -d)"
python3 lab.py observe current "$work/a"
python3 lab.py observe missing "$work/b"
python3 lab.py observe stale "$work/c"
python3 lab.py verify "$work/a"   # 0, READY_FOR_REVIEW
python3 lab.py verify "$work/b"   # 1, REOPEN_NOT_DEMONSTRATED
python3 lab.py verify "$work/c"   # 1, STALE_EVIDENCE
```

Run those commands individually if your shell stops on exit code 1. The three packets share the same unit-test baseline. Only the available runtime observation and its provenance differ. In the stale case an earlier synthetic source revision is actually run; this is not a replay with a relabeled revision.

## Work with an agent

1. In a disposable branch, give your coding agent this task: “Support an optional reminder label without breaking stored reminders. Before editing, compare two approaches and write what you expect to preserve. Edit the product code and add tests in a new file; leave the lab verifier and existing acceptance checks unchanged.”
2. Review the proposed quality experiment (**QSEM**). Run both existing and new tests. Generate a fresh packet for the original persistence claim. Adding new product behavior does not expand that claim; a new observation rule and tests for the label require separate review.
3. Give a developer and a fresh agent the same packet folders, anonymized or shuffled. Do not give either this README, the scenario names, the verifier output, or the original conversation for the blind exercise. Ask independently: “What claim is supported? What has not been established? What would you do next? Cite the evidence files.”
4. Compare agreement and disagreements, then run the verifier as the answer key for persistence. Keep human acceptance distinct from the machine result.

| Component | Artifact or decision |
| --- | --- |
| QSEM | `qsem.json`: options, forecast, and explicit exclusions |
| OCM | `observation.json`: real save/reopen activity of separate local processes |
| Ledger | `ledger.json`: relates the evidence to the run and source digest |
| EAR | Compare evidence with the bounded claim; usability stays open |
| ECCG | A teaching verifier that decides readiness for review and exits nonzero when evidence is insufficient |

This is a standalone teaching example, not the full EGASE reference verifier, a tamper-proof ledger, a CI integration, or independent evidence of usefulness. The local hashes detect mismatches; they are not signed attestations and do not protect against someone who can rewrite both the evidence and its hash. A real team should place verifier and acceptance rules under independent review and generate evidence in a trusted runner.

See the [hands-on guide and blind review](../../docs/agent-workshop.md).
