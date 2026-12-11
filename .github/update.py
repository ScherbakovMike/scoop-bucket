"""Point this repo's clai-reopen package at the latest GitHub release (version and SHA-256 checksums).

Run by .github/workflows/update.yml. Uses only the standard library; the checksums come from the
release's clai-reopen-<version>-SHA256SUMS.txt.
"""
import json
import os
import re
import urllib.request
from pathlib import Path

REPO = "ScherbakovMike/clai-reopen"


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "clai-reopen-packaging",
                                               "Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        # runners share addresses, so anonymous API calls run out; not passed on to redirects
        req.add_unredirected_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def latest() -> tuple[str, dict[str, str]]:
    rel = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/latest"))
    version = rel["tag_name"].removeprefix("v")
    asset = next(a for a in rel["assets"] if a["name"] == f"clai-reopen-{version}-SHA256SUMS.txt")
    sums = {}
    for line in get(asset["browser_download_url"]).decode().splitlines():
        parts = line.split()
        if len(parts) == 2 and len(parts[0]) == 64:
            sums[parts[1].lstrip("*")] = parts[0].lower()
    return version, sums


def update_scoop(path: Path, version: str, sums: dict[str, str]) -> None:
    m = json.loads(path.read_text("utf-8"))
    name = f"clai-reopen-{version}-windows-x64.zip"
    m["version"] = version
    m["architecture"]["64bit"] = {"url": f"https://github.com/{REPO}/releases/download/v{version}/{name}",
                                  "hash": sums[name]}
    path.write_text(json.dumps(m, indent=4) + "\n", "utf-8")


def update_cask(path: Path, version: str, sums: dict[str, str]) -> None:
    s = path.read_text("utf-8")
    s = re.sub(r'^  version "[^"]+"', f'  version "{version}"', s, count=1, flags=re.M)
    s = re.sub(r'arm:   "[0-9a-f]{64}"', f'arm:   "{sums[f"clai-reopen-{version}-macos-arm64.zip"]}"', s, count=1)
    s = re.sub(r'intel: "[0-9a-f]{64}"', f'intel: "{sums[f"clai-reopen-{version}-macos-x64.zip"]}"', s, count=1)
    path.write_text(s, "utf-8")


if __name__ == "__main__":
    version, sums = latest()
    for path, fn in ((Path("bucket/clai-reopen.json"), update_scoop), (Path("Casks/clai-reopen.rb"), update_cask)):
        if path.exists():
            fn(path, version, sums)
            print(f"{path}: {version}")
