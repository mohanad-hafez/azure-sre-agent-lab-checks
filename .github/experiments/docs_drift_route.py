"""Route the unchanged source finder's result without a model call."""
import hashlib
import json
import os
from pathlib import Path
import sys


def decide(value):
    if not isinstance(value, dict):
        raise ValueError("Finder output must be a JSON object")
    count = value.get("stale_count")
    findings = value.get("findings")
    if type(count) is not int or count < 0:
        raise ValueError("stale_count must be a nonnegative integer")
    if not isinstance(findings, list) or count != len(findings):
        raise ValueError("stale_count must match the findings list")
    return count != 0


def main():
    finding_path = Path(sys.argv[1])
    raw = finding_path.read_bytes()
    value = json.loads(raw)
    has_work = decide(value)
    receipt = {
        "kind": "code_preflight_routing",
        "findings_sha256": hashlib.sha256(raw).hexdigest(),
        "stale_count": value["stale_count"],
        "has_work": has_work,
        "outcome": "continue_native_agent" if has_work else "no_work_no_pr",
        "model_called_by_preflight": False,
        "detector_verdict": None,
        "native_safe_output": None,
    }
    finding_path.with_name("route.json").write_text(json.dumps(receipt, indent=2) + "\n")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write("has_work=" + ("true" if has_work else "false") + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
