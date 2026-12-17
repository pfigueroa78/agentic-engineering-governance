# EGASE: a hands-on guide for developers and coding agents

Start in [Lab 01](../labs/01-common-evidence/README.md). It runs locally with Python 3.10+, no dependencies, API keys, or cloud accounts. The examples use an invented reminder and contain no customer data.

## Adopt it in an existing project

1. Pick one risky or frequently misunderstood change. Define a single claim precise enough to check. Example: “The candidate build returns the same reminder time after a fresh process opens it.”
2. Put the workflow and authority boundaries in repository instructions visible to both humans and agents. Agree who owns the acceptance criteria; use independently reviewed changes to modify those rules.
3. Before implementation, have the agent compare strategies and record a testable quality expectation (QSEM). Choose the smallest observation set that can decide the claim (OCM).
4. Build/run in a clean environment. Bind each observation to the actual version, run, and environment (Ledger). Keep failed runs and superseded evidence labeled; do not upgrade them to a new result.
5. Review one claim at a time (EAR). State what was demonstrated, what was not observed, and whose decision is still needed.
6. Enforce the prerequisites in CI or an equivalent trusted workflow (ECCG). On real projects, keep verification rules and evidence collection outside the implementer's sole control. This tutorial has only an offline teaching gate, not a deployed CI configuration or signed attestations.

Give your coding agent a concrete instruction:

> Compare two implementation choices before editing. Record the expected behavior, observation points, and stop conditions. Make the change and run its tests in a fresh process. Report the exact evidence, what it supports, and any missing proof. Do not modify the verifier or claim acceptance on your own.

## Exercise A: one workflow, five views

From `labs/01-common-evidence`:

```sh
python3 -m unittest -v
base="$(mktemp -d)"
python3 lab.py observe current "$base/current"
python3 lab.py observe missing "$base/missing"
python3 lab.py observe stale "$base/stale"
python3 lab.py verify "$base/current"
python3 lab.py verify "$base/missing"
python3 lab.py verify "$base/stale"
```

Run the last three individually in shells that stop on nonzero exit codes. Study the files before the verifier output:

| View | Do this | Expected outcome |
| --- | --- | --- |
| QSEM | In your own note, compare memory-only state with disk persistence. State a prediction and exclusions before the run. Afterwards compare it with the observed output. | Fresh processes can recover disk-backed state under the tested conditions; crash recovery was not tested. |
| OCM | Compare the last event in current and missing. | A save event alone cannot demonstrate a reopen. |
| Ledger | Compare the candidate and executed source digests in stale. In a separate disposable copy of a packet, add one trailing space to observation.json and rerun verify. | Stale evidence is still historical evidence; an altered observation fails integrity validation. This is a digest check, not a signed security claim. |
| EAR | Write two claim rows: “time restored” and “people know how to change it”. Include evidence, uncertainty, and owner of the next decision. | The first can be supported narrowly; the second remains pending a usability check. |
| ECCG | Record the CLI exit code for each scenario. | 0 opens review for current; both insufficient scenarios exit 1. The gate does not accept a release. |

## Exercise B: blind handoff

```sh
room="$(mktemp -d)"
python3 blind_review.py "$room/session"
```

The generator creates three neutrally named packets under `reviewer-packets/` and a separate `facilitator-key.json`. Share **only** the reviewer directory. A developer and a fresh agent each get the same instructions and evidence without the previous conversation, code, guide, scenario names, or answer key. This is blind to assigned scenario labels and outcomes, not to evidence fields. Do not lead reviewers to an answer. Record responses before showing the key.

| Reviewer | Packet | Supported claim | Outstanding claim | Next action | Evidence cited | Time | Unanswered questions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Developer or agent | 01, 02, 03 | | | | | | |

Score agreement separately for claim, uncertainty, and next action; distinguish agreement with each other from agreement with the facilitator's decision. Treat disagreement as a possible ambiguity in the artifacts. No human-agent performance result is supplied.

## Exercise C: put it into a real coding task without credentials

In a disposable local branch, ask Codex to add an optional reminder label while keeping existing records readable. Ask it to write the compatibility expectation before changing the program, add an independent test for old records, and preserve the existing gate tests. Generate a fresh packet for the original persistence claim. A new label's usability or end-to-end behavior requires its own evidence contract; the existing packet grants neither. Have someone else review without the original chat. Do not deploy this exercise.

Publication note: the starter lab and guide are experimental. Independent project validation and reference CI integration remain separate roadmap milestones.
