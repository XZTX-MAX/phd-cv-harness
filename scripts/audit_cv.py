"""Flag changes worth reading in a PhD CV. This is a local comparison, not a fact checker."""

import argparse
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path


# Keep spelling and units visible. An extra review is preferable to silently
# treating unlike measurements or publication stages as equivalent.
PATTERNS = {
    "quantity": re.compile(
        r"[+\-−]?\d+(?:,\d{3})*(?:\.\d+)?(?:[eE][+\-]?\d+)?"
        r"(?:\s*(?:%|‰|°C|[μµmkMG]?(?:Hz|W|V|A|Pa|Ω|s|m|g|J|Wh)(?![a-zA-Z])|"
        r"fold\b|倍|人|组|次|年|月|日|项|篇|台|套))?"
    ),
    "month": re.compile(
        r"\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
        r"aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b", re.I
    ),
    "publication": re.compile(
        r"\b(?:published|accepted|in press|forthcoming|submitted|under (?:peer )?review|"
        r"pre[- ]?print|in preparation|revise and resubmit|first[- ]author|co[- ]first|"
        r"corresponding author)\b|已?发表|已?录用|已?接收|在审|审稿中|已?投稿|"
        r"预印本|撰写中|准备中|第一作者|一作|通讯作者", re.I
    ),
    "role": re.compile(
        r"\b(?:led|lead|leading|co[- ]?led|managed|supervised|independently|"
        r"sole|principal investigator|assisted|contributed|collaborated|supported)\b|"
        r"独立|主导|牵头|带领|负责|协助|共同|参与", re.I
    ),
    "validation": re.compile(
        r"\b(?:offline|on[- ]?line|replay|simulat(?:e|ed|ion|ions)|bench(?:[- ]test(?:ed|ing)?)?|"
        r"hardware[- ]in[- ]the[- ]loop|hil|sil|real[- ]time|real[- ]world|in[- ]vehicle|"
        r"field[- ]test(?:ed|ing)?|deployed|deployment|validated|production)\b|"
        r"离线|在线|回放|仿真|台架|硬件在环|实车|实时|部署|量产|实测", re.I
    ),
    "qualification": re.compile(
        r"\b(?:expected|anticipated|planned|ongoing|proposed|in progress|preliminary|"
        r"pending|not|never|without|no|up to|at least|approximately)\b|"
        r"预计|拟于|计划|进行中|初步|尚未|未完成|至多|至少|约", re.I
    ),
    "direction": re.compile(
        r"\b(?:(?:increas|decreas|reduc|improv)(?:e|ed|es|ing)|higher|lower|"
        r"outperform(?:ed|s)?|worse|better)\b|上升|下降|降低|减少|增加|提高|提升|优于|低于|高于", re.I
    ),
    "identifier": re.compile(
        r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+|[\w.+-]+@[\w.-]+\.\w+|https?://[^\s<>]+", re.I
    ),
}

DRAFT_MARKER = re.compile(
    r"\b(?:TODO|TBD|FIXME|XX+)\b|\[(?:insert|add|your|fill in)\b|"
    r"\{\{[^{}]+\}\}|待补充|待核实|待确认|待填写", re.I
)


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    return " ".join(text.split())


def extract_pdf(path):
    # Some pdftotext builds omit entire CJK passages while still exiting 0.
    for command, flags in (
        ("pdftotext", ["-enc", "UTF-8", "-layout", str(path.resolve()), "-"]),
        ("mutool", ["draw", "-q", "-F", "txt", "-o", "-", str(path.resolve())]),
    ):
        extractor = shutil.which(command)
        if not extractor:
            continue
        result = subprocess.run([extractor, *flags], capture_output=True, timeout=45)
        if result.returncode or b"error" in result.stderr.lower():
            continue
        text = result.stdout.decode("utf-8")
        if text.strip():
            return text
    raise ValueError(
        f"Could not reliably extract {path.name}. Check pdftotext or mutool, "
        "then inspect the PDF or use a verified UTF-8 transcript."
    )


def read_cv(path):
    suffix = path.suffix.lower()
    pages = None
    if suffix == ".pdf":
        text = extract_pdf(path)
        sections = text.split("\f")
        if not sections[-1].strip():
            sections.pop()
        pages = len(sections)
        if any(not page.strip() for page in sections):
            raise ValueError(f"Page without extractable text in {path.name}. Inspect that page before comparing.")
    elif suffix in {".md", ".txt"}:
        text = path.read_text(encoding="utf-8-sig")
    else:
        raise ValueError(f"Use .md, .txt or a text PDF for {path.name}. Render source documents first.")
    text = normalize(text)
    if not text:
        raise ValueError(f"No readable text in {path.name}. Check the input or OCR it first.")
    return text, pages


def tokens(kind, pattern, text):
    counts = Counter()
    for match in pattern.finditer(text):
        value = match.group()
        if kind == "quantity":
            value = value.replace(" ", "").replace(",", "")
        elif kind == "identifier":
            value = value.rstrip(".,，。")
        else:
            value = value.casefold()
        counts[value] += 1
    return counts


def compare(before, after, location):
    issues = []
    for kind, pattern in PATTERNS.items():
        old = tokens(kind, pattern, before)
        new = tokens(kind, pattern, after)
        if old != new:
            issues.append({"location": location, "kind": kind,
                           "removed": old - new, "added": new - old})
    return issues


def compare_pairs(path, original, revised):
    pairs = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("Pairs must be a nonempty JSON list of {id, before, after} objects.")
    seen = set()
    issues = []
    for index, pair in enumerate(pairs, 1):
        if not isinstance(pair, dict) or any(
            not isinstance(pair.get(key), str) or not pair[key].strip()
            for key in ("id", "before", "after")
        ):
            raise ValueError(f"Pair {index} needs nonempty strings for id, before and after.")
        label = pair["id"].strip()
        if label in seen or label == "document":
            raise ValueError(f"Use a unique pair id other than 'document' at pair {index}.")
        seen.add(label)
        before = normalize(pair["before"])
        after = normalize(pair["after"])
        for side, excerpt, full in (("before", before, original), ("after", after, revised)):
            if full.count(excerpt) != 1:
                raise ValueError(f"Pair {label}: {side} must match exactly one excerpt. Include more context.")
        issues.extend(compare(before, after, label))
    return issues, len(pairs)


def run(args):
    original, _ = read_cv(args.original)
    revised, pages = read_cv(args.revised)
    issues = compare(original, revised, "document")
    count = 0
    if args.pairs:
        pair_issues, count = compare_pairs(args.pairs, original, revised)
        issues.extend(pair_issues)
    if args.max_pages is not None:
        if args.max_pages < 1:
            raise ValueError("Page limit must be positive.")
        if pages is None:
            issues.append({"kind": "page_count_unknown"})
        elif pages > args.max_pages:
            issues.append({"kind": "page_limit", "limit": args.max_pages, "actual": pages})
    for term in args.require:
        if not normalize(term):
            raise ValueError("Required text must not be empty.")
        if normalize(term) not in revised:
            issues.append({"kind": "missing_text", "text": term})
    for marker in sorted(set(DRAFT_MARKER.findall(revised))):
        issues.append({"kind": "draft_marker", "text": marker})
    return {"status": "review" if issues else "no_flags", "revised_pages": pages,
            "pairs_compared": count, "issues": issues}


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Exit 0: no flags. 1: review differences. 2: input or extraction error.",
    )
    parser.add_argument("original", type=Path, help="Original UTF-8 .txt, .md or searchable .pdf")
    parser.add_argument("revised", type=Path, help="Revised text or searchable PDF")
    parser.add_argument("--pairs", type=Path, help="JSON list of aligned exact excerpts with id, before and after")
    parser.add_argument("--max-pages", type=int, help="Check the revised PDF against a known limit")
    parser.add_argument("--require", action="append", default=[], help="Required case-sensitive text, repeatable")
    args = parser.parse_args()
    try:
        report = run(args)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(json.dumps({"status": "error", "message": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["issues"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
