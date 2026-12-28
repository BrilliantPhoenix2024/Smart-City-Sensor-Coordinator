"""Check reviewable repository text and local Markdown links without touching Git state."""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def repository_files():
    result = subprocess.run(
        ["git", "--git-dir=.git", "--work-tree=.", "ls-files", "-co", "--exclude-standard", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    return sorted({ROOT / value.decode("utf-8") for value in result.stdout.split(b"\0") if value})


def main():
    errors = []
    files = repository_files()
    for path in files:
        if not path.is_file():
            errors.append(f"Missing file: {path.relative_to(ROOT)}")
            continue
        data = path.read_bytes()
        if path.suffix in {".png", ".jpg", ".pdf", ".pptx", ".zip", ".whl"}:
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(f"Invalid UTF-8: {path.relative_to(ROOT)}")
            continue
        raw_xml = path.suffix == ".xml" and "evidence" in path.parts
        if not raw_xml and (
            data.startswith(b"\xef\xbb\xbf") or b"\r" in data or (data and not data.endswith(b"\n"))
        ):
            errors.append(
                f"Expected UTF-8 without BOM, LF and terminal newline: {path.relative_to(ROOT)}"
            )
        if path.suffix == ".md":
            for target in re.findall(r"\]\(([^)]+)\)", text):
                target = target.strip("<>")
                parsed = urlsplit(target)
                if parsed.scheme or not parsed.path:
                    continue
                if not (path.parent / unquote(parsed.path)).exists():
                    errors.append(f"Broken local link in {path.relative_to(ROOT)}: {target}")
    print(f"Inspected {len(files)} reviewable repository files (Git ignored caches excluded).")
    for error in errors:
        print(error)
    print(f"Text/link errors: {len(errors)}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
