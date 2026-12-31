"""Collect a read-only receipt for one sportsdataverse-web pull request."""

import argparse
import json
import re
import subprocess
import sys

REPO = "sportsdataverse/sportsdataverse-web"
QUERY = """
query($number: Int!) {
  repository(owner: "sportsdataverse", name: "sportsdataverse-web") {
    pullRequest(number: $number) {
      url state baseRefName headRefOid reviewDecision mergeCommit { oid }
      reviewThreads(first: 100) { nodes { isResolved path } pageInfo { hasNextPage } }
      commits(last: 1) { nodes { commit {
        oid statusCheckRollup { contexts(first: 100) {
          nodes {
            ... on CheckRun { name status conclusion }
            ... on StatusContext { context state }
          }
          pageInfo { hasNextPage }
        } }
      } } }
    }
  }
}
"""


def gh(*args):
    result = subprocess.run(
        ["gh", "api", *args],
        capture_output=True,
        encoding="utf-8",
        timeout=45,
        check=True,
    )
    return json.loads(result.stdout)


def receipt(pr, head, deployment):
    problems = []
    if pr["baseRefName"] != "main":
        problems.append("Base is not main")
    if pr["headRefOid"] != head:
        problems.append("Reviewed head changed")
    commit = pr["commits"]["nodes"][0]["commit"]
    if commit["oid"] != head:
        problems.append("Checks belong to another revision")
    threads = pr["reviewThreads"]
    unresolved = [t["path"] for t in threads["nodes"] if not t["isResolved"]]
    if unresolved or pr.get("reviewDecision") == "CHANGES_REQUESTED":
        problems.append("Review needs attention")
    contexts = (commit.get("statusCheckRollup") or {}).get("contexts") or {}
    if any(c.get("pageInfo", {}).get("hasNextPage") for c in (threads, contexts)):
        problems.append("Partial GitHub data. Inspect the remaining pages")
    checks = []
    for item in contexts.get("nodes", []):
        name = item.get("name") or item.get("context") or "Unknown"
        status = (
            item.get("conclusion")
            or item.get("state")
            or item.get("status")
            or "UNKNOWN"
        )
        checks.append({"name": name, "result": status})
        if status not in {"SUCCESS", "SKIPPED", "NEUTRAL"}:
            problems.append(f"{name} reported {status}")
    for required in ("lib", "evidence"):
        if not any(c["name"] == required and c["result"] == "SUCCESS" for c in checks):
            problems.append(f"No successful {required} result")
    merge = (
        (pr.get("mergeCommit") or {}).get("oid") if pr["state"] == "MERGED" else None
    )
    if not merge:
        problems.append("No confirmed merge")
    elif (
        not deployment
        or deployment.get("sha") != merge
        or deployment.get("state") != "success"
    ):
        problems.append("No successful production deployment record for this merge")
    return {
        "url": pr["url"],
        "state": pr["state"],
        "base": pr["baseRefName"],
        "head": pr["headRefOid"],
        "reviewed": head,
        "merge": merge,
        "deployment": deployment,
        "checks": checks,
        "unresolved_paths": unresolved,
        "attention": problems,
        "route_verified": False,
    }


def collect(number, head):
    data = gh("graphql", "-f", "query=" + QUERY, "-F", f"number={number}")
    if data.get("errors"):
        raise ValueError("Incomplete GitHub response")
    pr = data["data"]["repository"]["pullRequest"]
    deployment = None
    if pr["state"] == "MERGED" and pr["headRefOid"] == head:
        sha = (pr.get("mergeCommit") or {}).get("oid")
        if sha and re.fullmatch("[a-f0-9]{40}", sha):
            path = f"repos/{REPO}/deployments"
            rows = gh(f"{path}?environment=Production&sha={sha}&per_page=1")
            if rows:
                row = rows[0]
                statuses = gh(f"{path}/{int(row['id'])}/statuses?per_page=1")
                deployment = {
                    "sha": row["sha"],
                    "id": row["id"],
                    "state": statuses[0]["state"] if statuses else "pending",
                }
    return receipt(pr, head, deployment)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int)
    parser.add_argument("--head", required=True, help="Reviewed full PR head SHA")
    args = parser.parse_args()
    if args.number <= 0 or not re.fullmatch("[0-9a-f]{40}", args.head):
        parser.error("Expected a positive PR number and full lowercase head SHA")
    try:
        report = collect(args.number, args.head)
    except (
        OSError,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        subprocess.SubprocessError,
    ) as error:
        print(
            f"Receipt unavailable ({type(error).__name__}). Check gh access and PR number.",
            file=sys.stderr,
        )
        return 2
    print(json.dumps(report, indent=2))
    return int(bool(report["attention"]))


if __name__ == "__main__":
    sys.exit(main())
