"""Keep emoji (gitmoji) out of commit messages and pull-request titles (decision §10).

Used in three places, so the rule lives once:

    python tests/no_gitmoji.py MESSAGE_FILE        the commit-msg hook
    python tests/no_gitmoji.py --range BASE..HEAD  CI: every commit of a pull request
    python tests/no_gitmoji.py --strip-title       CI: the title on stdin, fixed on stdout

Standard library only, so CI runs it with plain `python3 -I` and no environment.
Exit code 1 means emoji were found (or a title is nothing but emoji).
"""

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

# Code points that render as emoji. Each gitmoji falls in one of these. Arrows (→),
# middle dots, ⌘ and letters with accents stay allowed.
EMOJI = re.compile(
    "["
    "\U0001f000-\U0001faff"  # pictographs, emoticons, transport, symbols and supplements
    "\u2600-\u27bf"  # miscellaneous symbols and dingbats: ✨ ✅ ⚡ ♻ ✏ ➕ ➖
    "\u231a\u231b\u23e9-\u23f3\u23f8-\u23fa"  # ⌚ ⏪ ⏰ and their kin
    "\u2b05-\u2b07\u2b1b\u2b1c\u2b50\u2b55"  # ⬆ ⬇ ⭐
    "\ufe0f"  # the variation selector that turns a symbol into an emoji
    "]"
)
# `:sparkles:`, which GitHub renders as an emoji. Not `12:30:00`, `Note:` or a URL.
SHORTCODE = re.compile(r"(?<![\w:/]):[a-z][a-z0-9_+-]*:(?![\w/])")
SCISSORS = "------------------------ >8 ------------------------"


@dataclass(frozen=True)
class Hit:
    line_number: int
    line: str
    found: tuple[str, ...]


def find_gitmoji(message: str, *, skip_comments: bool = False) -> list[Hit]:
    """Every line of `message` that holds an emoji or a shortcode, with what it holds."""
    hits: list[Hit] = []
    for number, line in enumerate(message.splitlines(), start=1):
        if skip_comments and SCISSORS in line:
            break
        if skip_comments and line.startswith("#"):
            continue
        found = tuple(EMOJI.findall(line)) + tuple(SHORTCODE.findall(line))
        if found:
            hits.append(Hit(number, line, found))
    return hits


def strip_gitmoji(text: str) -> str:
    """`text` without emoji and shortcodes, with the spaces they leave closed up."""
    without = SHORTCODE.sub("", EMOJI.sub("", text))
    without = without.replace("\u200d", "")
    return re.sub(r" {2,}", " ", without).strip()


def commit_messages(revision_range: str) -> list[tuple[str, str]]:
    """(short hash, full message) of each commit in `revision_range`."""
    log = subprocess.run(
        ["git", "log", "--format=%h%x00%B%x00", revision_range],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    fields = log.split("\0")
    pairs = zip(fields[0::2], fields[1::2], strict=False)
    return [(sha.strip(), message) for sha, message in pairs if sha.strip()]


def report(where: str, hits: list[Hit]) -> None:
    for hit in hits:
        found = " ".join(hit.found)
        print(f"{where}, line {hit.line_number}: {found}  ({hit.line.strip()})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "message_file", nargs="?", type=Path, help="a commit message, as git hands it to commit-msg"
    )
    mode.add_argument("--range", dest="revision_range", help="check every commit in BASE..HEAD")
    mode.add_argument(
        "--strip-title", action="store_true", help="read a title on stdin, print it without emoji"
    )
    args = parser.parse_args(argv)

    if args.strip_title:
        title = sys.stdin.read().strip()
        fixed = strip_gitmoji(title)
        print(fixed)
        return 0 if fixed else 1

    if args.revision_range:
        failed = False
        for sha, message in commit_messages(args.revision_range):
            hits = find_gitmoji(message)
            report(f"commit {sha}", hits)
            failed = failed or bool(hits)
        if failed:
            print("Commit messages carry no emoji (computing/code/commits.md). Reword these commits.")
        return 1 if failed else 0

    hits = find_gitmoji(args.message_file.read_text(encoding="utf-8"), skip_comments=True)
    report("commit message", hits)
    if hits:
        print("Commit messages carry no emoji (computing/code/commits.md).")
        print("Write `docs(ai): add …`, not `docs(ai): 📝 add …`.")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
