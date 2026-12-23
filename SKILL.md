---
name: tenon-spec
version: 0.2.0
description: Apply Tenon cross-project engineering governance with source-of-truth documents, lessons learned, risk-based verification, review evidence, and continuous rule evolution.
---

# Tenon Spec

Use this skill when starting, changing, reviewing, merging, or releasing a software project.

## Required operating loop

1. Inspect the repository and locate the project entry, subsystem documents, verification commands, and `LESSONS.md`.
2. Read the relevant source-of-truth documents before proposing implementation.
3. State the goal, boundaries, invariants, affected owners, failure semantics, and acceptance evidence.
4. Check whether the change affects sibling implementations, consumers, documentation, tests, or release behavior.
5. Add a failing counterexample for a defect or new guard before implementing the fix.
6. Implement the smallest change that satisfies the contract.
7. Run the required checks through the real executable entry points. Record command, result, version, and evidence.
8. Review the diff independently against the documents and adjacent paths.
9. Update design documents, contracts, evidence, and lessons in the same change when semantics changed.
10. After merge or release, review what failed, was fixed again, or was verified too weakly. Add a lesson and promote repeated lessons into a durable rule and automated check.

## Non-negotiable checks

- Never claim completion from code inspection alone.
- Never treat a skipped, empty, stale, or self-authored result as independent verification.
- Never use a local record as proof of a remote CI, Git, review, merge, or release fact.
- Never silently overwrite a higher-level rule with a narrower project document.
- Never repeat a side-effecting operation when its previous result is unknown without first reconciling state.

## Deliverable format

For every completed change, report the goal, changed behavior, unchanged adjacent behavior, affected documents, risks and rollback, commands actually run, evidence, omitted checks, and review identity. If a reusable failure was found, link the lesson and the new guard.

## Repository assets

Use `docs/engineering.md` for the normative rules, `docs/consensus.md` for document layering, `docs/evidence.md` for evidence contracts, `templates/project/AGENTS.md` for project onboarding, and `templates/project/LESSONS.md` for the feedback loop.
