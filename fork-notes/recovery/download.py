"""Download and verify one group from the owner's private MoonRay recovery release."""

import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib import error, request
from urllib.parse import urlparse


class GitHubRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected and urlparse(req.full_url).netloc != urlparse(newurl).netloc:
            redirected.remove_header("Authorization")
        return redirected


def github_token():
    result = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True,
        text=True,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    )
    fields = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    if result.returncode == 0 and fields.get("password"):
        return fields["password"]
    raise SystemExit("Sign in to GitHub with your Git credential helper, then retry.")


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def main():
    with Path(__file__).with_name("archive-parts.tsv").open() as stream:
        parts = list(csv.DictReader(stream, delimiter="\t"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=sorted({part["group"] for part in parts}))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    opener = request.build_opener(GitHubRedirect())
    token = github_token()
    for part in parts:
        if part["group"] != args.group:
            continue
        name = part["file"]
        if Path(name).name != name or not part["asset_id"].isdecimal():
            raise SystemExit("Invalid archive index entry")
        dest = args.directory / name
        if dest.exists():
            if dest.is_file() and digest(dest) == part["sha256"]:
                print("Verified", name)
                continue
            raise SystemExit(f"An existing file has different contents: {dest}")
        url = "https://api.github.com/repos/gripeyes/openmoonray-recovery-private/releases/assets/" + part["asset_id"]
        req = request.Request(url, headers={
            "Accept": "application/octet-stream",
            "Authorization": "Bearer " + token,
            "User-Agent": "moonray-recovery",
        })
        temp = None
        try:
            with opener.open(req, timeout=120) as response:
                with tempfile.NamedTemporaryFile(dir=args.directory, delete=False) as out:
                    temp = Path(out.name)
                    shutil.copyfileobj(response, out, length=1024 * 1024)
            if temp.stat().st_size != int(part["bytes"]) or digest(temp) != part["sha256"]:
                raise SystemExit(f"Downloaded part failed verification: {name}")
            temp.replace(dest)
            print("Downloaded and verified", name, flush=True)
        except error.HTTPError as exc:
            raise SystemExit(f"GitHub returned HTTP {exc.code} for {name}. Check private repository access.")
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
