#!/usr/bin/env python3
"""Build the static profile site and Pandoc-rendered /notes/ archive into _site/."""

from __future__ import annotations

import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "notes"
OUT_DIR = ROOT / "_site"
TEMPLATE = ROOT / "templates" / "note.html"
PANDOC_BIN = os.environ.get("PANDOC_BIN", "pandoc")

FILENAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)$")
TITLE_RE = re.compile(r"^title\s*:\s*(.+)$", re.MULTILINE)
IAL_LINE_RE = re.compile(r"^\s*(?:>\s*)?\{:\s*\.[^}]+\}\s*$", re.MULTILINE)
IAL_INLINE_RE = re.compile(r"\{:\s*\.[^}]+\}")
BR_LINE_RE = re.compile(r"^\s*<br\s*/?>\s*$", re.MULTILINE)


def parse_post(path: Path) -> tuple[str, str, str, str]:
    """Return (date, slug, title, cleaned_markdown_body) for a note file."""
    raw = path.read_text(encoding="utf-8")
    m_name = FILENAME_RE.match(path.stem)
    if m_name:
        date, slug = m_name.group(1), m_name.group(2)
    else:
        date, slug = "", path.stem

    title = slug.replace("-", " ")
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            fm, body = parts[1], parts[2]
            m_title = TITLE_RE.search(fm)
            if m_title:
                val = m_title.group(1).strip()
                if (val.startswith('"') and val.endswith('"')) or (
                    val.startswith("'") and val.endswith("'")
                ):
                    val = val[1:-1]
                title = val

    body = IAL_LINE_RE.sub("", body)
    body = IAL_INLINE_RE.sub("", body)
    body = BR_LINE_RE.sub("", body)
    return date, slug, title, body.lstrip("\n")


def render_note(
    date: str, slug: str, title: str, body: str, out_file: Path
) -> None:
    """Render a single Markdown note to HTML using Pandoc."""
    out_file.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        PANDOC_BIN,
        "--from=gfm",
        "--to=html5",
        f"--template={TEMPLATE}",
        "--no-highlight",
        f"--metadata=title:{title}",
    ]
    if date:
        cmd.append(f"--metadata=date:{date}")
    cmd.extend(["-o", str(out_file)])

    subprocess.run(cmd, input=body, text=True, check=True)


def write_notes_index(entries: list[tuple[str, str, str]], out_file: Path) -> None:
    """Generate /notes/index.html listing all notes newest-first."""
    out_file.parent.mkdir(parents=True, exist_ok=True)
    items = []
    for date, slug, title in entries:
        esc_title = html.escape(title)
        esc_slug = html.escape(slug)
        date_span = (
            f'<span class="note-date">{html.escape(date)}</span> ' if date else ""
        )
        items.append(
            f'    <li>{date_span}<a href="/notes/{esc_slug}/">{esc_title}</a></li>'
        )
    list_html = "\n".join(items)
    content = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Notes &mdash; Hueok</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>

  <p class="note-nav"><a href="/">Home</a></p>
  <hr>

  <h1>Notes</h1>
  <ul class="note-list">
{list_html}
  </ul>

</body>
</html>
"""
    out_file.write_text(content, encoding="utf-8")


def copy_static_root() -> None:
    """Copy static root assets and images into _site/."""
    for name in ("index.html", "profile.jpg", "style.css", ".nojekyll"):
        src = ROOT / name
        if src.exists():
            shutil.copy2(src, OUT_DIR / name)
    img_src = ROOT / "images"
    if img_src.exists():
        shutil.copytree(img_src, OUT_DIR / "images")


def main() -> int:
    if shutil.which(PANDOC_BIN) is None and not Path(PANDOC_BIN).is_file():
        print(f"Error: pandoc binary not found ({PANDOC_BIN})", file=sys.stderr)
        return 1

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    copy_static_root()

    md_files = sorted(NOTES_DIR.glob("*.md"))
    entries: list[tuple[str, str, str]] = []
    for md_path in md_files:
        date, slug, title, body = parse_post(md_path)
        out_html = OUT_DIR / "notes" / slug / "index.html"
        render_note(date, slug, title, body, out_html)
        entries.append((date, slug, title))

    entries.sort(key=lambda e: (e[0], e[1]), reverse=True)
    write_notes_index(entries, OUT_DIR / "notes" / "index.html")
    print(f"Built {len(entries)} notes into {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
