"""Check the professor's repository layout from a Git working tree."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def main():
    tracked = set(subprocess.check_output(
        ["git","ls-files","-z"], cwd=ROOT
    ).decode().rstrip("\0").split("\0"))
    allowed = {"README.md", ".gitignore"}
    sessions = {"td1", "td2", "td3", "reports"}
    unexpected = [p for p in tracked if p not in allowed and p.split("/")[0] not in sessions]
    assert not unexpected, f"Unexpected root paths: {unexpected}"
    required = {"README.md", "td1/README.md", "td2/README.md", "td3/README.md"}
    required |= {f"reports/td{i}.md" for i in range(1,4)}
    for pair in ("A-quorum","B-consensus","C-routing"):
        required |= {f"td2/{pair}/{name}" for name in ("README.md","review-1.md","review-2.md")}
    assert required <= tracked, f"Missing required tracked files: {sorted(required-tracked)}"
    assert all((ROOT/p).is_file() for p in required)
    print("PASS: expected repository layout and all required READMEs/review files.")
if __name__ == "__main__":
    main()
