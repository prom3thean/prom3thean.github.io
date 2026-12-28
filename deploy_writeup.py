#!/usr/bin/env python3

import curses
import json
import locale
import os
import re
import shlex
import shutil
import sys
from pathlib import Path
from urllib.parse import quote, unquote
from dotenv import load_dotenv

# ==========================================
# CONFIGURATION
# ==========================================

SCRIPT_DIR = Path(__file__).resolve().parent

ENV_FILE = SCRIPT_DIR / ".env"

if not ENV_FILE.is_file():
    raise SystemExit(f"Configuration file not found: {ENV_FILE}")

load_dotenv(ENV_FILE)

VAULT_PATH = Path(os.environ["VAULT_PATH"]).expanduser().resolve()
REPO_PATH = Path(os.environ["REPO_PATH"]).expanduser().resolve()

WRITEUPS_PATH = REPO_PATH / "docs/src/writeups"
INDEX_PATH = REPO_PATH / "docs/src/index.md"
PUBLIC_PATH = REPO_PATH / "docs/src/public"
CONFIG_PATH = REPO_PATH / "docs/.vitepress/config.mts"

SKIP_DIRS = {"assets"}

# Fenced code blocks and inline code
CODE_RE = re.compile(
    r"^[ \t]*(`{3,}|~{3,})[\s\S]*?(?:^[ \t]*\1[`~]*[ \t]*$|\Z)|`[^`\n]+`",
    re.MULTILINE,
)


# ==========================================
# HELPERS
# ==========================================

def ask(prompt, default=None):
    if default:
        return input(f"{prompt} [{default}]: ").strip() or default
    return input(f"{prompt}: ").strip()


def yaml_string(value):
    return json.dumps(value, ensure_ascii=False)


def generate_frontmatter(title, description):
    t, d = yaml_string(title), yaml_string(description)
    return f"""---
title: {t}
description: {d}
head:
  - - meta
    - property: og:type
      content: article
  - - meta
    - property: og:site_name
      content: Prom3thean
  - - meta
    - property: og:title
      content: {t}
  - - meta
    - property: og:description
      content: {d}
---

"""


# ==========================================
# FILE BROWSER
# ==========================================

def find_writeups():
    files = []
    for f in VAULT_PATH.rglob("*"):
        parts = f.relative_to(VAULT_PATH).parts
        if any(p.startswith(".") or p in SKIP_DIRS for p in parts[:-1]):
            continue  # .obsidian, .trash, assets
        if f.is_file() and f.suffix.lower() == ".md":
            files.append(f)
    return sorted(files, key=lambda f: str(f).lower())


def list_entries(files, current, search):
    """Search results, or the folders and files inside current."""
    if search:
        words = search.lower().split()
        return [
            f for f in files
            if all(w in str(f.relative_to(VAULT_PATH)).lower() for w in words)
        ]

    folders, here = set(), []
    for f in files:
        if current not in f.parents:
            continue
        parts = f.relative_to(current).parts
        if len(parts) == 1:
            here.append(f)
        else:
            folders.add(current / parts[0])
    return sorted(folders, key=lambda p: p.name.lower()) + here


def browse(screen, files):
    try:
        curses.curs_set(0)
    except curses.error:
        pass

    current, search, cursor, top = VAULT_PATH, "", 0, 0

    def put(row, text, style=curses.A_NORMAL):
        height, width = screen.getmaxyx()
        if 0 <= row < height and width > 1:
            screen.addnstr(row, 0, text, width - 1, style)

    while True:
        entries = list_entries(files, current, search)
        cursor = max(0, min(cursor, len(entries) - 1))

        height, _ = screen.getmaxyx()
        visible = max(1, height - 3)
        top = min(top, cursor)
        top = max(top, cursor - visible + 1)

        screen.erase()
        if search:
            put(0, f"Search: {search}  ({len(entries)} results)", curses.A_BOLD)
        else:
            folder = current.relative_to(VAULT_PATH).as_posix()
            put(0, "Folder: /" + ("" if folder == "." else folder), curses.A_BOLD)

        for row, entry in enumerate(entries[top:top + visible]):
            if search:
                label = str(entry.relative_to(VAULT_PATH))
            else:
                label = entry.name + ("/" if entry.is_dir() else "")
            selected = top + row == cursor
            put(row + 1, ("> " if selected else "  ") + label,
                curses.A_REVERSE if selected else curses.A_NORMAL)

        put(height - 1, "Up/Down move  Enter open  Left back  type=search  Esc quit")
        screen.refresh()

        key = screen.get_wch()

        if key == curses.KEY_UP:
            cursor -= 1
        elif key == curses.KEY_DOWN:
            cursor += 1
        elif key == curses.KEY_PPAGE:
            cursor -= visible
        elif key == curses.KEY_NPAGE:
            cursor += visible
        elif key in ("\n", "\r", curses.KEY_ENTER, curses.KEY_RIGHT):
            if entries:
                chosen = entries[cursor]
                if not chosen.is_dir():
                    return chosen
                current, cursor, top = chosen, 0, 0
        elif key == curses.KEY_LEFT or (
            key in (curses.KEY_BACKSPACE, "\x7f", "\b") and not search
        ):
            if search:
                search, cursor, top = "", 0, 0
            elif current != VAULT_PATH:
                # Keep the folder we came from highlighted
                child, current = current, current.parent
                cursor = list_entries(files, current, "").index(child)
                top = 0
        elif key in (curses.KEY_BACKSPACE, "\x7f", "\b"):
            search, cursor, top = search[:-1], 0, 0
        elif key == "\x1b":
            if not search:
                return None
            search, cursor, top = "", 0, 0
        elif isinstance(key, str) and key.isprintable():
            search, cursor, top = search + key, 0, 0


def select_writeup():
    files = find_writeups()
    if not files:
        raise SystemExit("No Markdown files found.")

    locale.setlocale(locale.LC_ALL, "")
    os.environ.setdefault("ESCDELAY", "25")

    selected = curses.wrapper(browse, files)
    if selected is None:
        raise SystemExit("Cancelled.")
    return selected


# ==========================================
# DEPLOYMENT CONFIGURATION
# ==========================================

def get_deployment_config():
    print("\n--- Deployment Configuration ---\n")

    if WRITEUPS_PATH.exists():
        existing = sorted(p.name for p in WRITEUPS_PATH.iterdir() if p.is_dir())
        if existing:
            print("Existing folders:", ", ".join(existing))

    directory = ask("Destination directory").strip("/")
    category = ask("Sidebar category", directory)

    if not category or not directory:
        raise SystemExit("Category and directory are required.")

    parts = Path(directory).parts
    if not parts or ".." in parts or any(c in directory for c in "\\#?%"):
        raise SystemExit("Invalid destination directory.")

    return category, Path(directory).as_posix()


def build_config(name, category, category_dir):
    """Return the new config text (None if unchanged). Writes nothing."""
    config = CONFIG_PATH.read_text(encoding="utf-8")
    link = f"/writeups/{category_dir}/{name}"

    # Match the link with or without .md, quoted with ' or "
    if re.search(r"['\"]" + re.escape(link) + r"(\.md|\.html)?['\"]", config):
        print("[!] Config entry already exists.")
        return None

    # No braces/brackets between text and items, so the match
    # cannot jump into a different category
    pattern = (
        r"text\s*:\s*(['\"])" + re.escape(category)
        + r"\1\s*,[^{}\[\]]*?items\s*:\s*\["
    )
    matches = list(re.finditer(pattern, config))

    if len(matches) != 1:
        raise SystemExit(
            f"Expected one '{category}' items array in config.mts, "
            f"found {len(matches)}."
        )

    end = matches[0].end()
    entry = (
        "\n                    {\n"
        f"                        text: {yaml_string(name)},\n"
        f"                        link: {yaml_string(link)}\n"
        "                    },"
    )
    return config[:end] + entry + config[end:]


def build_index(name, category_dir):
    """Return index.md with a new row on top (None if unchanged)."""
    index = INDEX_PATH.read_text(encoding="utf-8")
    header = re.search(
        r"^\|[ \t]*Machine[ \t]*\|[ \t]*Platform[ \t]*\|[ \t]*Focus[ \t]*\|[ \t]*\n"
        r"\|[ \t:|-]+\n",
        index,
        re.MULTILINE,
    )
    if not header:
        raise SystemExit("Machine | Platform | Focus table not found in index.md.")

    folder = f"/writeups/{quote(category_dir)}/"
    link = folder + quote(name)

    if f"]({link})" in index or f"]({link}.md)" in index:
        print("[!] Index entry already exists.")
        return None

    # Reuse the platform name from an earlier row in the same folder
    previous = re.search(
        r"\]\(" + re.escape(folder) + r"[^)]*\)[ \t]*\|([^|\n]*)\|", index
    )

    print("\n--- Index Table ---\n")
    platform = ask("Platform", previous.group(1).strip() if previous else None)
    focus = ask("Focus (comma separated)")

    if not platform or not focus:
        raise SystemExit("Platform and focus are required.")

    platform, focus = (v.replace("|", "\\|") for v in (platform, focus))
    row = f"| [{name}]({link}) | {platform} | {focus} |\n"
    return index[:header.end()] + row + index[header.end():]


# ==========================================
# MARKDOWN PROCESSING
# ==========================================

def split_code(content):
    """Yield (is_code, text) chunks."""
    last = 0
    for m in CODE_RE.finditer(content):
        yield False, content[last:m.start()]
        yield True, m.group()
        last = m.end()
    yield False, content[last:]


def process_markdown(content, source):
    """Collect problems. The content itself is not changed."""
    assets = source.parent / "assets" / source.stem
    warnings = []

    output = []
    for is_code, text in split_code(content):
        if not is_code:
            for ref in re.findall(r"!\[[^\]\n]*\]\(([^)\n]+)\)", text):
                ref = re.sub(r"\s+[\"'].*[\"']$", "", ref.strip())
                if ref.startswith(("http://", "https://", "data:")):
                    continue
                if " " in ref and not ref.startswith("<"):
                    warnings.append(f"Space in image path (use %20): {ref}")
                path = unquote(ref.strip("<>"))
                if path.startswith("/"):
                    if not (PUBLIC_PATH / path.lstrip("/")).is_file():
                        warnings.append(f"Missing in public/: {path}")
                    continue
                image = (source.parent / path).resolve()
                if not image.is_file():
                    warnings.append(f"Missing image: {path}")
                elif assets.resolve() not in image.parents:
                    warnings.append(f"Image won't be copied: {path}")

            for tag in re.findall(r"<[A-Za-z][\w.-]*>", text):
                warnings.append(f"{tag} outside code may break the build")
            if "{{" in text:
                warnings.append("'{{' outside code is run by Vue")
        output.append(text)

    return "".join(output), warnings


# ==========================================
# PREPARE WRITEUP
# ==========================================

def prepare_writeup(source, category, category_dir):
    name = source.stem
    destination_dir = WRITEUPS_PATH / category_dir
    destination = destination_dir / source.name
    source_assets = source.parent / "assets" / name
    destination_assets = destination_dir / "assets" / name

    # ---- Check everything BEFORE writing anything ----

    if destination.exists():
        raise SystemExit(f"Writeup already exists: {destination}")

    if source_assets.is_dir() and destination_assets.exists():
        raise SystemExit(f"Assets already exist: {destination_assets}")

    content = source.read_text(encoding="utf-8-sig")

    if re.match(r"---[ \t]*\n[\s\S]*?\n---[ \t]*(\n|$)", content):
        raise SystemExit(
            "Source already contains frontmatter. "
            "Review it manually before deployment."
        )

    new_config = build_config(name, category, category_dir)
    content, warnings = process_markdown(content, source)

    if warnings:
        print("\n--- Warnings ---")
        for warning in dict.fromkeys(warnings):
            print(f"[!] {warning}")
        if ask("Continue anyway? (y/n)", "n").lower() != "y":
            raise SystemExit("Deployment cancelled. Nothing changed.")

    print("\n--- Writeup Metadata ---\n")

    title = ask("Page title", f"{category} {name} Writeup | Prom3thean")
    description = ask("SEO description")

    if not description:
        raise SystemExit("Description cannot be empty.")

    new_index = build_index(name, category_dir)

    # ---- Write, undoing on failure ----

    destination_dir.mkdir(parents=True, exist_ok=True)
    created_assets = False
    # Originals, so shared files can be restored
    backups = {p: p.read_bytes() for p in (CONFIG_PATH, INDEX_PATH)}

    try:
        if source_assets.is_dir():
            destination_assets.parent.mkdir(parents=True, exist_ok=True)
            created_assets = True
            shutil.copytree(source_assets, destination_assets)
            print(f"[+] Assets copied: {destination_assets}")
        else:
            print("[!] No associated assets directory found.")

        destination.write_text(
            generate_frontmatter(title, description) + content,
            encoding="utf-8",
        )
        print(f"[+] Markdown copied: {destination}")

        if new_config is not None:
            CONFIG_PATH.write_text(new_config, encoding="utf-8")
            print("[+] Config updated.")

        if new_index is not None:
            INDEX_PATH.write_text(new_index, encoding="utf-8")
            print("[+] Index table updated.")

    except BaseException:
        for path, data in backups.items():
            path.write_bytes(data)
        destination.unlink(missing_ok=True)
        if created_assets:
            shutil.rmtree(destination_assets, ignore_errors=True)
        raise

    return destination


# ==========================================
# MAIN
# ==========================================

def main():
    print("=" * 55)
    print("          PROM3THEAN WRITEUP DEPLOYER")
    print("=" * 55)

    for label, path in (
        ("Vault", VAULT_PATH),
        ("Repository", REPO_PATH),
        ("Config file", CONFIG_PATH),
        ("Index page", INDEX_PATH),
    ):
        if not path.exists():
            raise SystemExit(f"{label} not found: {path}")

    source = select_writeup()
    print(f"\nSelected: {source}")

    if any(c in source.stem for c in "#?%"):
        raise SystemExit("Rename the file: # ? % break URLs.")

    category, category_dir = get_deployment_config()

    print(f"""
Source:           {source}
Sidebar category: {category}
Destination:      {WRITEUPS_PATH / category_dir / source.name}
""")

    if ask("Proceed with deployment? (y/n)", "n").lower() != "y":
        print("\nDeployment cancelled.")
        return

    destination = prepare_writeup(source, category, category_dir)
    message = shlex.quote(f"Add {category} - {source.stem} writeup")

    print(f"""
Writeup: {destination}

Next steps (MANUAL):
  cd {shlex.quote(str(REPO_PATH))}
  npm run docs:build      # catches errors dev mode can miss
  npm run docs:dev        # check in browser
  git status && git diff
  git add docs
  git commit -m {message}
  git push

No Git operations were performed.
""")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nInterrupted by user.")
        sys.exit(1)
