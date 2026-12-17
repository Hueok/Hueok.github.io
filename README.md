# hueok.github.io

Minimal static profile (`index.html` + `style.css`) with a Pandoc-built `/notes/` archive from Markdown files in `notes/`.

## Adding a note

Place a Markdown file in `notes/` named `YYYY-MM-DD-slug.md` with YAML frontmatter:

```markdown
---
title: "Note Title"
---
```

## Local build

```bash
python3 scripts/build_notes.py
python3 -m http.server -d _site 8000
```
