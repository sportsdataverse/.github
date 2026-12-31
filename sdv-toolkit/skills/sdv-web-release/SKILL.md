---
name: sdv-web-release
description: Verify a sportsdataverse-web PR before and after merge, including the tested commit, review threads, evidence checks, deployment and route content.
---

# Verify a SportsDataverse web release

Use this read-only workflow with sdv-review-pr for sportsdataverse-web. It does not authorize merging, posting, redeploying or deleting branches.

1. Capture the PR head and base. Compare the diff to the requested scope. Run the local library, script, type, lint and affected browser checks. Confirm the tested tree after integrating concurrent changes.
2. Run `python scripts/web_receipt.py NUMBER --head FULL_SHA` from this skill directory using an authenticated gh CLI. Read the report even on a nonzero exit. It reports the latest head's checks and unresolved reviews. Exit 1 means incomplete evidence or a discrepancy. Exit 2 means the lookup failed. Inspect bot summaries, rate limits and warnings in the evidence comment. A neutral result or skipped review supplies no approval. Follow the user's merge instructions and actual branch protection.
3. After merge rerun the receipt. Require the merge commit's production deployment record. A previous deployment can be superseded. Verify the current public route separately on the canonical host. Check meaningful content or a walkthrough at that URL after rollout. HTTP 200 or a deployment event alone cannot prove the requested content is live.
4. Compare mobile and desktop screenshots, transfer sizes and timings. Check evidence videos against the reviewed head. Investigate flagged regressions even if the job succeeded. Use sdv-access-matrix for gated routes and sdv-export-parity for data tools. Distinguish a signed-out screen from its authenticated application.
5. Record findings, remaining risks, review coverage, test and production outcomes separately. If asked to update a private roadmap, preserve access and distinguish merged, live and verified. Only clean up owned worktrees after checking tracked and untracked changes and preserving any outstanding patch.
