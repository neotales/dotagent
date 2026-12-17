#!/usr/bin/env python3
"""Fail-closed validator for the dotagent public Agent Skills repository.

Uses Python 3 standard library modules only.
"""

from __future__ import annotations

import os
import re
import stat
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)
FENCE_RE = re.compile(r"(^|\n)([`~]{3,})[^\n]*\n.*?\n\2[ \t]*(?=\n|$)", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")

MD_INLINE_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
MD_REF_LINK_RE = re.compile(r"^[ \t]*\[[^\]]+\]:[ \t]*(<[^>]+>|[^\s]+)", re.MULTILINE)
HTML_ATTR_LINK_RE = re.compile(
    r"""\b(?:href|src)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE
)

ALLOWED_EXTENSIONS = {".md"}

# Generic public-hygiene leak patterns only. Construct header/marker regexes without
# embedding literal matches so this validator scans itself cleanly.
LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("rfc1918-10", re.compile(r"(?<![\d.])10\.(?:\d{1,3}\.){2}\d{1,3}(?![\d.])")),
    (
        "rfc1918-172",
        re.compile(r"(?<![\d.])172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}(?![\d.])"),
    ),
    ("rfc1918-192", re.compile(r"(?<![\d.])192\.168\.\d{1,3}\.\d{1,3}(?![\d.])")),
    (
        "cgnat-100",
        re.compile(r"(?<![\d.])100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}(?![\d.])"),
    ),
    ("link-local-169", re.compile(r"(?<![\d.])169\.254\.\d{1,3}\.\d{1,3}(?![\d.])")),
    ("tailnet-dns", re.compile(r"\.ts" + r"\.net\b", re.IGNORECASE)),
    ("local-home-path", re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/")),
    ("local-mnt-path", re.compile(r"/mnt/[A-Za-z0-9._-]+/")),
    ("age-secret-key", re.compile(r"AGE-SECRET-KEY-1[A-Z0-9]+")),
    ("age-header", re.compile(r"age-encryption" + r"\.org/v1", re.IGNORECASE)),
    ("private-key-pem", re.compile("BEGIN " + "[A-Z0-9 ]*" + "PRIVATE KEY")),
    ("internal-visibility", re.compile("visibility" + r":\s*internal", re.IGNORECASE)),
]

# Hidden Unicode, bidi controls, variation selectors, Unicode tags, and disallowed C0/C1 controls
FORBIDDEN_UNICODE_RE = re.compile(
    "["
    "\u0000-\u0008"
    "\u000b-\u000c"
    "\u000e-\u001f"
    "\u007f-\u009f"
    "\u00ad"
    "\u034f"
    "\u200b-\u200f"
    "\u202a-\u202e"
    "\u2060"
    "\u2066-\u2069"
    "\ufeff"
    "\ufe00-\ufe0f"
    "\U000e0000-\U000e007f"
    "\U000e0100-\U000e01ef"
    "]"
)


def load_extra_patterns(errors: list[str]) -> list[tuple[str, re.Pattern[str]]]:
    """Load optional newline-separated regexes from EXTRA_LEAK_PATTERNS."""
    raw = os.environ.get("EXTRA_LEAK_PATTERNS", "")
    extra: list[tuple[str, re.Pattern[str]]] = []
    for idx, line in enumerate(raw.splitlines(), start=1):
        pattern_text = line.strip()
        if not pattern_text:
            continue
        try:
            extra.append((f"extra:{idx}", re.compile(pattern_text)))
        except re.error as exc:
            errors.append(f"EXTRA_LEAK_PATTERNS line {idx}: invalid regex ({exc})")
    return extra


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Parse flat YAML key/value and folded/literal block scalars from frontmatter."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None

    raw = match.group(1)
    lines = raw.splitlines()
    data: dict[str, str] = {}
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        if ":" not in line or line[0].isspace():
            return None

        key, rest = line.split(":", 1)
        key = key.strip()
        val = rest.strip()

        if val in {">", ">-", "|", "|-"}:
            block_lines: list[str] = []
            i += 1
            block_indent: int | None = None
            while i < len(lines):
                nxt = lines[i]
                if not nxt.strip():
                    block_lines.append("")
                    i += 1
                    continue
                indent = len(nxt) - len(nxt.lstrip(" "))
                if indent == 0:
                    break
                if block_indent is None:
                    block_indent = indent
                block_lines.append(nxt[min(indent, block_indent) :])
                i += 1
            joined = (
                " ".join(part.strip() for part in block_lines if part.strip())
                if val.startswith(">")
                else "\n".join(block_lines).strip()
            )
            data[key] = joined
            continue

        if (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            val = val[1:-1]

        data[key] = val.strip()
        i += 1

    return data


def strip_code(markdown: str) -> str:
    """Remove fenced code blocks and inline code spans before link extraction."""
    without_fences = FENCE_RE.sub("\n", markdown)
    return INLINE_CODE_RE.sub("", without_fences)


def extract_link_targets(cleaned_md: str) -> list[str]:
    """Extract inline Markdown links, reference definitions, and HTML href/src attributes."""
    targets: list[str] = []

    for match in MD_INLINE_LINK_RE.finditer(cleaned_md):
        raw_target = match.group(1).strip()
        if not raw_target:
            continue
        if raw_target.startswith("<") and ">" in raw_target:
            target = raw_target[1 : raw_target.index(">")].strip()
        else:
            target = raw_target.split()[0]
        targets.append(target)

    for match in MD_REF_LINK_RE.finditer(cleaned_md):
        raw_target = match.group(1).strip()
        if raw_target.startswith("<") and raw_target.endswith(">"):
            raw_target = raw_target[1:-1].strip()
        targets.append(raw_target)

    for match in HTML_ATTR_LINK_RE.finditer(cleaned_md):
        attr_val = (match.group(1) if match.group(1) is not None else match.group(2)).strip()
        if attr_val:
            targets.append(attr_val)

    return targets


def has_symlink_component(base: Path, target_rel: Path) -> bool:
    """Return True if any path component from base through target_rel is a symlink."""
    cur = base
    if cur.is_symlink():
        return True
    for part in target_rel.parts:
        cur = cur / part
        if cur.is_symlink():
            return True
    return False


def check_links(skill_dir: Path, md_path: Path, text: str, errors: list[str]) -> None:
    """Verify every relative link inside a skill resolves inside that skill directory."""
    cleaned = strip_code(text)
    skill_root = skill_dir.resolve()
    rel_md = md_path.relative_to(ROOT)

    for target in extract_link_targets(cleaned):
        if (
            target.startswith("#")
            or "://" in target
            or target.startswith("mailto:")
            or target.startswith("data:")
        ):
            continue

        path_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not path_part:
            continue

        if Path(path_part).is_absolute():
            errors.append(f"{rel_md}: absolute link target is forbidden: {target}")
            continue

        candidate = md_path.parent / path_part
        resolved = candidate.resolve()
        try:
            rel_inside_skill = resolved.relative_to(skill_root)
        except ValueError:
            errors.append(f"{rel_md}: link escapes skill directory: {target}")
            continue

        if has_symlink_component(skill_root, rel_inside_skill):
            errors.append(f"{rel_md}: link traverses symlink component: {target}")
            continue

        if not resolved.exists():
            errors.append(f"{rel_md}: broken relative link: {target}")


def collect_repo_files(errors: list[str]) -> list[Path]:
    """Walk the repository rejecting symlinks and returning all workspace files."""
    files: list[Path] = []
    if ROOT.is_symlink():
        errors.append("repository root must not be a symlink")
        return files

    for root_str, dirnames, filenames in os.walk(ROOT, followlinks=False):
        root_path = Path(root_str)
        for dname in sorted(list(dirnames)):
            if dname in {".git", "__pycache__"}:
                dirnames.remove(dname)
                continue
            dpath = root_path / dname
            if dpath.is_symlink():
                errors.append(f"{dpath.relative_to(ROOT)}: symlinks are forbidden")
                dirnames.remove(dname)

        for fname in sorted(filenames):
            fpath = root_path / fname
            if fpath.is_symlink():
                errors.append(f"{fpath.relative_to(ROOT)}: symlinks are forbidden")
                continue
            files.append(fpath)

    return files


def check_text_hygiene(
    paths: list[Path],
    patterns: list[tuple[str, re.Pattern[str]]],
    errors: list[str],
) -> None:
    """Fail closed on leak patterns and hidden/control Unicode across all repo files."""
    for path in paths:
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"{rel}: non-UTF-8 file")
            continue

        for label, pattern in patterns:
            for match in pattern.finditer(text):
                line_no = text.count("\n", 0, match.start()) + 1
                errors.append(f"{rel}:{line_no}: forbidden pattern matched ({label})")

        for match in FORBIDDEN_UNICODE_RE.finditer(text):
            line_no = text.count("\n", 0, match.start()) + 1
            codepoint = f"U+{ord(match.group(0)):04X}"
            errors.append(f"{rel}:{line_no}: forbidden control/hidden Unicode ({codepoint})")


def main() -> int:
    errors: list[str] = []
    extra_patterns = load_extra_patterns(errors)

    if SKILLS_DIR.is_symlink():
        errors.append("skills/: must not be a symlink")
    elif not SKILLS_DIR.is_dir():
        print("FAIL: skills/ directory does not exist", file=sys.stderr)
        return 1

    skill_dirs: list[Path] = []
    if SKILLS_DIR.is_dir() and not SKILLS_DIR.is_symlink():
        for entry in sorted(SKILLS_DIR.iterdir(), key=lambda p: p.name):
            if entry.is_symlink():
                errors.append(f"{entry.relative_to(ROOT)}: symlinks are forbidden under skills/")
                continue
            if not entry.is_dir():
                errors.append(
                    f"{entry.relative_to(ROOT)}: unexpected non-directory entry under skills/"
                )
                continue
            skill_dirs.append(entry)

    if not skill_dirs:
        errors.append("skills/: no skill directories found")

    for skill_dir in skill_dirs:
        dir_name = skill_dir.name
        if not (1 <= len(dir_name) <= 64) or not KEBAB_RE.match(dir_name):
            errors.append(
                f"{skill_dir.relative_to(ROOT)}: skill directory must be 1..64 char lowercase kebab-case"
            )

        skill_md = skill_dir / "SKILL.md"
        if skill_md.is_symlink() or not skill_md.is_file():
            errors.append(f"{skill_dir.relative_to(ROOT)}: missing non-symlink SKILL.md")
            continue

        content = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(content)
        if fm is None:
            errors.append(f"{skill_md.relative_to(ROOT)}: missing or invalid YAML frontmatter")
        else:
            fm_name = fm.get("name", "")
            fm_desc = fm.get("description", "")
            if fm_name != dir_name:
                errors.append(
                    f"{skill_md.relative_to(ROOT)}: frontmatter name {fm_name!r} != directory {dir_name!r}"
                )
            if not (1 <= len(fm_name) <= 64):
                errors.append(
                    f"{skill_md.relative_to(ROOT)}: frontmatter name length {len(fm_name)} must be 1..64"
                )
            if not (1 <= len(fm_desc) <= 1024):
                errors.append(
                    f"{skill_md.relative_to(ROOT)}: frontmatter description length {len(fm_desc)} must be 1..1024"
                )

        for root_str, dirnames, filenames in os.walk(skill_dir, followlinks=False):
            root_path = Path(root_str)
            for dname in sorted(list(dirnames)):
                dpath = root_path / dname
                if dpath.is_symlink():
                    errors.append(f"{dpath.relative_to(ROOT)}: symlink directory not permitted")
                    dirnames.remove(dname)

            for fname in sorted(filenames):
                fpath = root_path / fname
                rel = fpath.relative_to(ROOT)
                if fpath.is_symlink():
                    errors.append(f"{rel}: symlink file not permitted under skills/")
                    continue

                st = fpath.stat()
                if st.st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH):
                    errors.append(f"{rel}: executable permission bit is forbidden under skills/")

                if fpath.suffix.lower() not in ALLOWED_EXTENSIONS:
                    errors.append(
                        f"{rel}: extension {fpath.suffix or '<none>'!r} not in allowlist {sorted(ALLOWED_EXTENSIONS)}"
                    )
                    continue

                md_text = fpath.read_text(encoding="utf-8")
                check_links(skill_dir, fpath, md_text, errors)

    repo_files = collect_repo_files(errors)
    check_text_hygiene(repo_files, LEAK_PATTERNS + extra_patterns, errors)

    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"OK: validated {len(skill_dirs)} skills ({', '.join(d.name for d in skill_dirs)}) "
        f"and {len(repo_files)} files with 0 errors."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
