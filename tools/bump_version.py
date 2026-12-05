"""Bumps the version of the apworld and the mod, commits it and tags the commit.

Usage: python tools/bump_version.py 0.1.3
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FILES = {
    "apworld/promenade/__init__.py": r'(WORLD_VERSION = ")[^"]*(")',
    "apworld/promenade/archipelago.json": r'("world_version": ")[^"]*(")',
    "mod/APPromenade/Plugin.cs": r'(public const string Version = ")[^"]*(")',
}


def git(*args: str) -> None:
    subprocess.run(["git", "-C", str(ROOT), *args], check=True)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/bump_version.py <version>")
    version = sys.argv[1]

    for relative_path, pattern in FILES.items():
        path = ROOT / relative_path
        # newline="" keeps the file's line endings as they are.
        with path.open(encoding="utf-8", newline="") as f:
            content = f.read()
        content, count = re.subn(pattern, rf"\g<1>{version}\g<2>", content)
        if count == 0:
            sys.exit(f"Version not found in {relative_path}")
        with path.open("w", encoding="utf-8", newline="") as f:
            f.write(content)

    git("add", "--", *FILES)
    git("commit", "-m", f"\N{BOOKMARK} Release {version}")
    git("tag", version)

    print()
    print(f"Tagged {version}. To publish the release, run:")
    print(f"  git push origin main {version}")


if __name__ == "__main__":
    main()
