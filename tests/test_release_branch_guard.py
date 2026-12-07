"""Release branch guard behavior must stay safe for main pull requests."""

import os
from pathlib import Path
import shutil
import subprocess

import pytest


WORKFLOW = (
    Path(__file__).resolve().parents[1]
    / ".github"
    / "workflows"
    / "release-branch-guard.yml"
)


def load_guard_script():
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    run_line = lines.index("        run: |")
    script_lines = []
    for line in lines[run_line + 1 :]:
        if line.startswith("          "):
            script_lines.append(line[10:])
        elif not line.strip():
            script_lines.append("")
        else:
            break
    assert script_lines
    return "\n".join(script_lines)


@pytest.mark.parametrize(
    ("branch", "head_repository", "author", "allowed"),
    [
        ("release/1.2.3", "Azure/agent-app-ingestion", "octocat", True),
        ("release/v1.2.3", "Azure/agent-app-ingestion", "octocat", False),
        ("release/1.2.3", "fork/agent-app-ingestion", "octocat", False),
        (
            "dependabot/npm_and_yarn/frontend/cross-spawn-7.1.2",
            "Azure/agent-app-ingestion",
            "dependabot[bot]",
            True,
        ),
        (
            "dependabot/npm_and_yarn/frontend/cross-spawn-7.1.2",
            "Azure/agent-app-ingestion",
            "octocat",
            False,
        ),
        (
            "dependabot/npm_and_yarn/frontend/cross-spawn-7.1.2",
            "fork/agent-app-ingestion",
            "dependabot[bot]",
            False,
        ),
        ("feature/change", "Azure/agent-app-ingestion", "dependabot[bot]", False),
    ],
)
def test_release_guard_allows_releases_and_same_repository_dependabot_updates(
    branch, head_repository, author, allowed
):
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "PULL_REQUEST_AUTHOR: ${{ github.event.pull_request.user.login }}" in workflow
    assert "branches: [main]" in workflow
    process = subprocess.run(
        [shutil.which("bash"), "-c", load_guard_script()],
        env={
            **os.environ,
            "HEAD_REF": branch,
            "HEAD_REPOSITORY": head_repository,
            "BASE_REPOSITORY": "Azure/agent-app-ingestion",
            "PULL_REQUEST_AUTHOR": author,
        },
        capture_output=True,
        text=True,
    )
    assert (process.returncode == 0) is allowed, process.stderr
