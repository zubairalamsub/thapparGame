#!/usr/bin/env python3
"""
ctest.py - C-test generator and practice tool for TOEFL "Complete the Words".

The 2026 TOEFL Reading section opens with a C-test: a short passage where the
second half of selected words is deleted and you restore them. Almost nobody
practises it, because almost nobody sells practice for it. This makes unlimited
practice from any text you like.

Commands
  generate <file>     Print a gapped passage and its answer key
  practice [file]     Interactive drill: scored, timed, misses logged
  html <file>         Export a self-contained HTML drill (works on a phone)
  log                 Review your miss log

Run `python ctest.py <command> -h` for options.

No dependencies. Python 3.8+.
"""

from __future__ import annotations

import argparse
import csv
import datetime as _dt
import html as _html
import json
import os
import random
import re
import sys
import time
import unicodedata
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_TEXTS = HERE / "texts"
# The miss log is personal, so it lives in your home directory rather than in
# this folder - this folder is the website, and a deploy uploads all of it.
# Set TOEFL_MISS_LOG to put it somewhere else.
MISS_LOG = Path(os.environ.get("TOEFL_MISS_LOG")
                or Path.home() / ".toefl-prep" / "miss-log.csv")

# A word is letters, optionally with internal apostrophes (don't, student's).
WORD_RE = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")
# End of sentence: . ! ? possibly followed by closing quotes/brackets, then space.
SENT_END_RE = re.compile(r"[.!?][\"'’”)\]]*\s")

# Smart punctuation -> ASCII, so terminals and answer-checking behave.
_PUNCT_MAP = {
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "-", "…": "...", " ": " ",
}


# --------------------------------------------------------------------------
# Text handling
# --------------------------------------------------------------------------

def normalise(text: str) -> str:
    """Flatten smart punctuation and collapse whitespace runs."""
    text = unicodedata.normalize("NFC", text)
    for bad, good in _PUNCT_MAP.items():
        text = text.replace(bad, good)
    # Keep paragraph breaks, collapse everything else.
    paragraphs = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    return "\n\n".join(p for p in paragraphs if p)


@dataclass
class Gap:
    """One damaged word."""
    index: int          # 1-based, in presentation order
    start: int          # char offset of the word in the source text
    end: int
    word: str           # the full original word
    kept: str           # the part left visible
    missing: str        # the part removed

    @property
    def prompt(self) -> str:
        return self.kept + "_" * len(self.missing)


def damage(word: str) -> tuple[str, str]:
    """Classic C-test split: keep ceil(n/2) letters, delete the rest."""
    keep = (len(word) + 1) // 2
    return word[:keep], word[keep:]


def build(text: str, every: int = 2, min_len: int = 3,
          max_gaps: int = 25, intact_lead: bool = True) -> tuple[str, list[Gap]]:
    """
    Return (gapped_text, gaps).

    Classic C-test construction: the first sentence is left whole to establish
    context, then every `every`-th eligible word is damaged.
    """
    text = normalise(text)

    # Where does damage become legal?
    offset = 0
    if intact_lead:
        m = SENT_END_RE.search(text)
        if m:
            offset = m.end()
        # No sentence break found: damage from the start rather than refusing.

    words = [m for m in WORD_RE.finditer(text) if m.start() >= offset]
    eligible = [m for m in words if len(m.group()) >= min_len and "'" not in m.group()]

    candidates = [m for i, m in enumerate(eligible) if i % every == every - 1]

    # If the text offers more candidates than we want gaps, spread the gaps
    # evenly across the whole passage instead of taking the first N, which
    # would leave the back half untouched.
    if max_gaps and len(candidates) > max_gaps:
        stride = len(candidates) / max_gaps
        candidates = [candidates[int(i * stride)] for i in range(max_gaps)]

    gaps: list[Gap] = []
    for m in candidates:
        word = m.group()
        kept, missing = damage(word)
        if not missing:          # nothing to remove (shouldn't happen at min_len>=3)
            continue
        gaps.append(Gap(len(gaps) + 1, m.start(), m.end(), word, kept, missing))

    # Rebuild the text with gaps substituted, right to left so offsets hold.
    out = text
    for g in reversed(gaps):
        out = out[:g.start] + g.prompt + out[g.end:]

    return out, gaps


def context_of(text: str, gap: Gap, width: int = 36) -> str:
    """A short window around a gap, for prompting during practice."""
    left = text[max(0, gap.start - width):gap.start].lstrip()
    right = text[gap.end:gap.end + width].rstrip()
    if gap.start - width > 0:
        left = "..." + left
    if gap.end + width < len(text):
        right = right + "..."
    return f"{left}[{gap.prompt}]{right}"


# --------------------------------------------------------------------------
# Sources
# --------------------------------------------------------------------------

def read_source(path: Path) -> str:
    try:
        raw = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raw = path.read_text(encoding="utf-8", errors="replace")
    if not raw.strip():
        raise SystemExit(f"{path} is empty.")
    return raw


def pick_source(arg: str | None) -> Path:
    """A file, a directory to choose randomly from, or the bundled texts."""
    if arg:
        p = Path(arg)
        if p.is_file():
            return p
        if p.is_dir():
            return _random_from(p)
        raise SystemExit(f"No such file or directory: {arg}")
    if DEFAULT_TEXTS.is_dir():
        return _random_from(DEFAULT_TEXTS)
    raise SystemExit(
        "No source given and no texts/ folder found.\n"
        "Pass a file: python ctest.py practice myarticle.txt"
    )


def _random_from(d: Path) -> Path:
    files = sorted(f for f in d.glob("*.txt") if f.is_file())
    if not files:
        raise SystemExit(f"No .txt files in {d}")
    return random.choice(files)


# --------------------------------------------------------------------------
# Miss log
# --------------------------------------------------------------------------

LOG_FIELDS = ["date", "source", "correct", "given", "context"]


def log_misses(rows: list[dict]) -> None:
    if not rows:
        return
    MISS_LOG.parent.mkdir(parents=True, exist_ok=True)
    new = not MISS_LOG.exists()
    with MISS_LOG.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=LOG_FIELDS)
        if new:
            w.writeheader()
        w.writerows(rows)


def load_misses() -> list[dict]:
    if not MISS_LOG.exists():
        return []
    with MISS_LOG.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# --------------------------------------------------------------------------
# Commands
# --------------------------------------------------------------------------

def cmd_generate(args) -> int:
    path = pick_source(args.source)
    gapped, gaps = build(read_source(path), args.every, args.min_len,
                         args.gaps, not args.no_lead)
    if not gaps:
        print("No gaps produced - the text may be too short.", file=sys.stderr)
        return 1

    print(f"# C-test  ({path.name}, {len(gaps)} gaps)\n")
    print(gapped)
    if not args.no_key:
        print("\n" + "-" * 60 + "\nANSWER KEY\n")
        for g in gaps:
            print(f"{g.index:>3}. {g.prompt:<18} {g.word}")
    return 0


def cmd_practice(args) -> int:
    path = pick_source(args.source)
    text = normalise(read_source(path))
    gapped, gaps = build(text, args.every, args.min_len, args.gaps, not args.no_lead)
    if not gaps:
        print("No gaps produced - the text may be too short.", file=sys.stderr)
        return 1

    print(f"\n  C-TEST  -  {path.name}  -  {len(gaps)} gaps")
    print("  Target: about 2 minutes per 80-word passage.")
    print("  Enter to skip, Ctrl-C to abort.\n")
    print("=" * 68)
    print(gapped)
    print("=" * 68 + "\n")

    started = time.time()
    correct = 0
    misses: list[dict] = []
    today = _dt.date.today().isoformat()

    try:
        for g in gaps:
            print(f"[{g.index}/{len(gaps)}]  {context_of(text, g)}")
            try:
                given = input(f"     {g.prompt}  > ").strip()
            except EOFError:
                print("\n  Input closed - stopping early.\n")
                break

            # Accept either the missing part or the whole word.
            whole = given.lower()
            tail = given.lower()
            if (whole == g.word.lower()
                    or tail == g.missing.lower()
                    or (g.kept.lower() + tail) == g.word.lower()):
                correct += 1
                print("     correct\n")
            else:
                shown = given if given else "(skipped)"
                print(f"     -> {g.word}   (you wrote: {shown})\n")
                misses.append({
                    "date": today,
                    "source": path.name,
                    "correct": g.word,
                    "given": given,
                    "context": context_of(text, g, 24),
                })
    except KeyboardInterrupt:
        print("\n\n  Stopped.\n")

    attempted = correct + len(misses)
    if attempted == 0:
        return 0

    elapsed = time.time() - started
    pct = 100 * correct / attempted
    print("-" * 68)
    print(f"  Score: {correct}/{attempted}  ({pct:.0f}%)")
    print(f"  Time:  {elapsed / 60:.1f} min  ({elapsed / attempted:.1f}s per gap)")

    if misses:
        log_misses(misses)
        print(f"  Logged {len(misses)} miss(es) to {MISS_LOG}")
        print("\n  Words to review:")
        for m in misses:
            print(f"    {m['correct']}")
    else:
        print("  Clean sweep.")
    print()
    return 0


def cmd_log(args) -> int:
    rows = load_misses()
    if not rows:
        print(f"No misses logged yet ({MISS_LOG} not found).")
        return 0

    counts: dict[str, int] = {}
    for r in rows:
        key = r["correct"].lower()
        counts[key] = counts.get(key, 0) + 1

    recent = rows[-args.recent:] if args.recent else rows
    by_date: dict[str, int] = {}
    for r in rows:
        by_date[r["date"]] = by_date.get(r["date"], 0) + 1

    print(f"\n  MISS LOG  -  {len(rows)} total, {len(counts)} distinct words\n")

    repeated = sorted(((n, w) for w, n in counts.items() if n > 1), reverse=True)
    if repeated:
        print("  Repeat offenders (drill these first):")
        for n, w in repeated[:20]:
            print(f"    {n}x  {w}")
        print()

    print("  By day:")
    for d in sorted(by_date)[-14:]:
        bar = "#" * min(by_date[d], 40)
        print(f"    {d}  {by_date[d]:>3}  {bar}")

    if args.words:
        print("\n  All distinct words:")
        print("    " + ", ".join(sorted(counts)))

    print(f"\n  Recent {len(recent)}:")
    for r in recent:
        print(f"    {r['date']}  {r['correct']:<18} (wrote: {r['given'] or '-'})")
    print()
    return 0


HTML_TEMPLATE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>C-test &ndash; __NAME__</title>
<style>
  :root {
    --bg: #fbfaf8; --fg: #1c1b19; --muted: #6b6760; --line: #e2ded7;
    --ok: #1d7a4c; --bad: #b4342a; --accent: #2f5fa8; --field: #fff;
  }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) {
      --bg: #17171a; --fg: #e9e7e3; --muted: #9a958d; --line: #33322f;
      --ok: #5fcf96; --bad: #f08a80; --accent: #8db2ee; --field: #212125;
    }
  }
  :root[data-theme="dark"] {
    --bg: #17171a; --fg: #e9e7e3; --muted: #9a958d; --line: #33322f;
    --ok: #5fcf96; --bad: #f08a80; --accent: #8db2ee; --field: #212125;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 24px 16px 64px; background: var(--bg); color: var(--fg);
    font: 17px/1.75 Georgia, "Iowan Old Style", "Times New Roman", serif;
  }
  .wrap { max-width: 42rem; margin: 0 auto; }
  h1 { font-size: 1.15rem; letter-spacing: .02em; text-transform: uppercase;
       color: var(--muted); font-weight: 600; margin: 0 0 4px; }
  .meta { color: var(--muted); font-size: .85rem; margin-bottom: 28px;
          font-family: ui-sans-serif, system-ui, sans-serif; }
  p.passage { margin: 0 0 1.25em; }
  input.gap {
    font: inherit; background: transparent; color: var(--fg);
    border: 0; padding: 0; margin: 0; text-align: left;
    vertical-align: baseline;
  }
  input.gap::placeholder { color: var(--accent); opacity: .7; }
  input.gap:focus { outline: none; background: var(--field);
                    box-shadow: 0 2px 0 0 var(--accent); }
  input.gap.ok  { color: var(--ok); }
  input.gap.bad { color: var(--bad); text-decoration: line-through; }
  .kept { white-space: nowrap; }
  .bar { position: fixed; left: 0; right: 0; bottom: 0; background: var(--bg);
         border-top: 1px solid var(--line); padding: 12px 16px;
         display: flex; gap: 12px; align-items: center; justify-content: center;
         font-family: ui-sans-serif, system-ui, sans-serif; font-size: .9rem; }
  button { font: inherit; padding: 8px 18px; border-radius: 6px; cursor: pointer;
           border: 1px solid var(--line); background: var(--field); color: var(--fg); }
  button.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
  #score { color: var(--muted); min-width: 9rem; }
  .answers { margin-top: 28px; padding-top: 18px; border-top: 1px solid var(--line);
             font-family: ui-sans-serif, system-ui, sans-serif; font-size: .9rem;
             color: var(--muted); }
  .answers span { display: inline-block; margin-right: 14px; }
</style></head><body>
<div class="wrap">
  <h1>Complete the Words</h1>
  <div class="meta">__NAME__ &middot; __COUNT__ gaps &middot; <span id="timer">0:00</span></div>
  <div id="passage">__BODY__</div>
  <div class="answers" id="answers" hidden></div>
</div>
<div class="bar">
  <span id="score">&nbsp;</span>
  <button class="primary" id="check">Check</button>
  <button id="reveal">Reveal</button>
  <button id="again">Reset</button>
</div>
<script>
const ANSWERS = __ANSWERS__;
const inputs = [...document.querySelectorAll("input.gap")];
const t0 = Date.now();
setInterval(() => {
  const s = Math.floor((Date.now() - t0) / 1000);
  document.getElementById("timer").textContent =
    Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
}, 1000);

inputs.forEach((el, i) => {
  el.addEventListener("keydown", e => {
    if (e.key === "Enter") { e.preventDefault(); (inputs[i + 1] || el).focus(); }
  });
});

function norm(s) { return (s || "").trim().toLowerCase(); }

function grade() {
  let ok = 0;
  inputs.forEach((el, i) => {
    const want = ANSWERS[i], kept = el.dataset.kept.toLowerCase();
    const v = norm(el.value);
    const hit = v === want.missing.toLowerCase()
             || v === want.word.toLowerCase()
             || (kept + v) === want.word.toLowerCase();
    el.classList.toggle("ok", hit);
    el.classList.toggle("bad", !hit);
    if (hit) ok++;
  });
  document.getElementById("score").textContent =
    ok + " / " + inputs.length + "  (" + Math.round(100 * ok / inputs.length) + "%)";
  const missed = ANSWERS.filter((a, i) => !inputs[i].classList.contains("ok"));
  const box = document.getElementById("answers");
  if (missed.length) {
    box.hidden = false;
    box.innerHTML = "<strong>Review:</strong> " +
      missed.map(a => "<span>" + a.word + "</span>").join("");
  } else {
    box.hidden = false;
    box.innerHTML = "<strong>Clean sweep.</strong>";
  }
}

document.getElementById("check").addEventListener("click", grade);
document.getElementById("reveal").addEventListener("click", () => {
  inputs.forEach((el, i) => { el.value = ANSWERS[i].missing; });
  grade();
});
document.getElementById("again").addEventListener("click", () => {
  inputs.forEach(el => { el.value = ""; el.classList.remove("ok", "bad"); });
  document.getElementById("score").innerHTML = "&nbsp;";
  document.getElementById("answers").hidden = true;
  inputs[0] && inputs[0].focus();
});
inputs[0] && inputs[0].focus();
</script>
</body></html>
"""


def cmd_html(args) -> int:
    path = pick_source(args.source)
    text = normalise(read_source(path))
    _, gaps = build(text, args.every, args.min_len, args.gaps, not args.no_lead)
    if not gaps:
        print("No gaps produced - the text may be too short.", file=sys.stderr)
        return 1

    # Rebuild as HTML with <input> at each gap, right to left.
    pieces: list[str] = []
    cursor = len(text)
    for g in reversed(gaps):
        pieces.append(_html.escape(text[g.end:cursor]))
        n = len(g.missing)
        pieces.append(
            f'<span class="kept">{_html.escape(g.kept)}'
            f'<input class="gap" type="text" autocomplete="off" '
            f'autocapitalize="off" autocorrect="off" spellcheck="false" '
            f'size="{max(2, n)}" style="width:{n * 0.62 + 0.4:.2f}em" '
            f'placeholder="{"_" * n}" '
            f'data-kept="{_html.escape(g.kept)}"></span>'
        )
        cursor = g.start
    pieces.append(_html.escape(text[:cursor]))
    body = "".join(reversed(pieces))
    body = "".join(f"<p class='passage'>{p}</p>"
                   for p in body.split("\n\n") if p.strip())

    answers = json.dumps([{"word": g.word, "missing": g.missing} for g in gaps])
    out_html = (HTML_TEMPLATE
                .replace("__BODY__", body)
                .replace("__ANSWERS__", answers)
                .replace("__COUNT__", str(len(gaps)))
                .replace("__NAME__", _html.escape(path.stem.replace("-", " "))))

    dest = Path(args.out) if args.out else HERE / f"ctest-{path.stem}.html"
    # Never clobber the website's own pages.
    protected = {(HERE / n).resolve() for n in ("index.html", "drill.html")}
    if dest.resolve() in protected:
        print(f"Refusing to overwrite {dest.name} - it is part of the website. "
              f"Pick another name, e.g. -o ctest-mine.html", file=sys.stderr)
        return 1
    dest.write_text(out_html, encoding="utf-8")
    print(f"Wrote {dest}  ({len(gaps)} gaps)")
    return 0


# --------------------------------------------------------------------------

def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="ctest",
        description="C-test generator and practice tool for TOEFL Complete the Words.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
               "  python ctest.py practice                 # random bundled text\n"
               "  python ctest.py practice article.txt\n"
               "  python ctest.py generate article.txt --gaps 30\n"
               "  python ctest.py html article.txt\n"
               "  python ctest.py log --words\n")
    sub = p.add_subparsers(dest="cmd", required=True)

    def shared(sp):
        sp.add_argument("source", nargs="?",
                        help="text file, or a folder to pick from (default: texts/)")
        sp.add_argument("--every", type=int, default=2, metavar="N",
                        help="damage every Nth eligible word (default 2)")
        sp.add_argument("--min-len", type=int, default=3, metavar="N",
                        help="shortest word that may be damaged (default 3)")
        sp.add_argument("--gaps", type=int, default=25, metavar="N",
                        help="maximum number of gaps (default 25)")
        sp.add_argument("--no-lead", action="store_true",
                        help="damage from the first sentence too")

    g = sub.add_parser("generate", help="print a gapped passage and answer key")
    shared(g)
    g.add_argument("--no-key", action="store_true", help="omit the answer key")
    g.set_defaults(func=cmd_generate)

    pr = sub.add_parser("practice", help="interactive drill, scored and logged")
    shared(pr)
    pr.set_defaults(func=cmd_practice)

    h = sub.add_parser("html", help="export a self-contained HTML drill")
    shared(h)
    h.add_argument("-o", "--out", help="output path")
    h.set_defaults(func=cmd_html)

    lg = sub.add_parser("log", help="review your miss log")
    lg.add_argument("--recent", type=int, default=15, metavar="N",
                    help="how many recent misses to list (default 15)")
    lg.add_argument("--words", action="store_true",
                    help="also print every distinct missed word")
    lg.set_defaults(func=cmd_log)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print()
        sys.exit(130)
