"""Read-only update checker for the customized Mark LVII installation.

It reports remote metadata and never runs pull, merge, checkout or overwrite.
That separation is intentional: Brazilian translations, local configuration and
custom providers must be reviewed before an update can change the worktree.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

from core.tls import context as tls_context

DEFAULT_REPO = "FatihMakes/Mark-LVII"


def local_revision(root: str | Path) -> str:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root),
                             capture_output=True, text=True, timeout=5,
                             check=True)
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def check(repo: str = DEFAULT_REPO, root: str | Path = ".", timeout: int = 10) -> dict:
    """Return remote commit metadata without modifying local files."""
    repo = str(repo).strip().strip("/")
    if repo.endswith(".git"):
        repo = repo[:-4]
    url = f"https://api.github.com/repos/{repo}/commits?per_page=1"
    req = Request(url, headers={"Accept": "application/vnd.github+json",
                                "User-Agent": "JARVIS-Mark-LVII-update-check"})
    local = local_revision(root)
    try:
        with urlopen(req, timeout=timeout, context=tls_context()) as response:
            data = json.loads(response.read().decode("utf-8"))
        item = data[0] if isinstance(data, list) and data else {}
        remote = str(item.get("sha") or "")
        commit = item.get("commit") or {}
        return {
            "ok": bool(remote), "repository": repo, "local": local,
            "remote": remote, "update_available": bool(remote and remote != local),
            "message": str((commit.get("message") or "").splitlines()[0]),
        }
    except Exception as exc:
        return {"ok": False, "repository": repo, "local": local,
                "remote": "", "update_available": False,
                "error": f"{type(exc).__name__}: {exc}"}
