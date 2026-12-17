"""Render a source-linked CV profile as editable LaTeX, PDF or Markdown."""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from audit_cv import DRAFT_MARKER, compare, normalize, read_cv


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "cv.tex"
TEX_ESCAPES = str.maketrans({
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
    "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
})


def string(value, location):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected nonempty text at {location}.")
    return " ".join(value.split())


def strings(values, location):
    if not isinstance(values, list):
        raise ValueError(f"Expected a list at {location}.")
    return [string(value, location) for value in values]


def records(values, location):
    if not isinstance(values, list) or not values or not all(isinstance(row, dict) for row in values):
        raise ValueError(f"Expected a nonempty list of objects at {location}.")
    return values


def evidence_text(evidence, folder):
    if not isinstance(evidence, dict) or not evidence:
        raise ValueError("Provide evidence keyed by source ID.")
    documents = {}
    excerpts = {}
    for key, item in evidence.items():
        if not isinstance(item, dict):
            raise ValueError(f"Expected a file and quote for {key}.")
        path = (folder / string(item.get("file"), f"{key}.file")).resolve()
        if path not in documents:
            documents[path], _ = read_cv(path)
        quote = normalize(string(item.get("quote"), f"{key}.quote"))
        if quote not in documents[path]:
            raise ValueError(f"Excerpt {key} does not match its source. Check extraction and wording.")
        excerpts[key] = quote
    return excerpts


def review_item(item, text, excerpts, location):
    refs = strings(item.get("refs"), f"{location}.refs")
    if not refs or any(key not in excerpts for key in refs):
        raise ValueError(f"Missing or unknown evidence reference at {location}.")
    source = " ".join(excerpts[key] for key in dict.fromkeys(refs))
    # Selection often omits figures. Retain warnings for missing qualifiers.
    issues = []
    for diff in compare(source, normalize(text), location):
        if diff["added"] or diff["kind"] in {"qualification", "publication", "validation", "role", "direction"}:
            issues.append(diff)
    return issues


def check_url(value):
    parts = urlsplit(value)
    if parts.scheme not in {"https", "http"} or not parts.hostname or parts.username is not None:
        raise ValueError("Use an HTTP(S) link without credentials.")
    if re.search(r"[\s{}\\]", value):
        raise ValueError("Encode whitespace and special characters in links.")


def prepare(profile, folder):
    if not isinstance(profile, dict) or not isinstance(profile.get("header"), dict):
        raise ValueError("Provide a profile with a header, evidence and sections.")
    excerpts = evidence_text(profile.get("evidence"), folder)
    header = profile["header"]
    name = string(header["name"], "header.name") if "name" in header else ""
    contacts = strings(header.get("contacts", []), "header.contacts")
    for contact in contacts:
        if contact.startswith(("https://", "http://")):
            check_url(contact)

    issues = []
    if name or contacts:
        issues.extend(review_item(header, " ".join([name, *contacts]), excerpts, "header"))
    if not name or not contacts:
        issues.append({"kind": "incomplete_header"})
    sections = []
    for number, section in enumerate(records(profile.get("sections"), "sections"), 1):
        title = string(section.get("title"), f"section {number}")
        entries = []
        for index, item in enumerate(records(section.get("entries"), title), 1):
            where = f"section {number}, entry {index}"
            entry = {"title": string(item.get("title"), where)}
            for key in ("detail", "date", "url"):
                if key in item:
                    entry[key] = string(item[key], f"{where}.{key}")
            if "url" in entry:
                check_url(entry["url"])
            bullets = strings(item.get("bullets", []), f"{where}.bullets")
            issues.extend(review_item(item, " ".join([*entry.values(), *bullets]), excerpts, where))
            entry["bullets"] = bullets
            entries.append(entry)
        sections.append((title, entries))
    return name, contacts, sections, issues


def tex(value):
    return value.translate(TEX_ESCAPES)


def tex_contact(value):
    if value.startswith(("https://", "http://")):
        return r"\url{" + value + "}"
    if re.fullmatch(r"[\w.+-]+@[\w.-]+\.\w+", value):
        return r"\href{mailto:" + tex(value) + "}{" + tex(value) + "}"
    return tex(value)


def render_tex(name, contacts, sections):
    lines = []
    if name:
        lines.append(r"{\sffamily\bfseries\LARGE " + tex(name) + r"\par}")
    if contacts:
        lines.append(r"{\small " + r"\quad ".join(map(tex_contact, contacts)) + r"\par}")
    for title, entries in sections:
        lines.append(r"\cvsection{" + tex(title) + "}")
        for entry in entries:
            lines.append(r"\cventry{" + tex(entry["title"]) + "}{" + tex(entry.get("date", "")) + "}")
            if "detail" in entry:
                lines.append(tex(entry["detail"]) + r"\par")
            if "url" in entry:
                lines.append(r"{\small " + tex_contact(entry["url"]) + r"\par}")
            if entry["bullets"]:
                lines.append(r"\begin{itemize}")
                lines.extend(r"\item " + tex(bullet) for bullet in entry["bullets"])
                lines.append(r"\end{itemize}")
    body = "\n".join(lines)
    language = ""
    if re.search(r"[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]", body):
        language = (r"\usepackage[scheme=plain,fontset=fandol]{ctex}" + "\n"
                    r'\xeCJKDeclareCharClass{Default}{"2013,"2014}')
    template = TEMPLATE.read_text(encoding="utf-8")
    return template.replace("%LANGUAGE%", language).replace("%CONTENT%", body)


def render_md(name, contacts, sections):
    lines = []
    if name:
        lines.extend(["# " + name, ""])
    if contacts:
        lines.extend(["  \n".join(contacts), ""])
    for title, entries in sections:
        lines.extend(["## " + title, ""])
        for entry in entries:
            heading = "**" + entry["title"] + "**"
            if "date" in entry:
                heading += " — " + entry["date"]
            lines.extend([heading, ""])
            for key in ("detail", "url"):
                if key in entry:
                    lines.extend([entry[key], ""])
            if entry["bullets"]:
                lines.extend("- " + point for point in entry["bullets"])
                lines.append("")
    return "\n".join(lines)


def compile_pdf(stage, markdown, issues):
    result = subprocess.run(
        ["xelatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "CV.tex"],
        cwd=stage, capture_output=True, timeout=75,
    )
    if result.returncode:
        tail = result.stdout.decode("utf-8", errors="replace")[-900:]
        raise ValueError(f"XeLaTeX failed. Check installed packages or use --format md.\n{tail}")
    log = (stage / "CV.log").read_text(encoding="utf-8", errors="replace")
    if "Missing character:" in log:
        issues.append({"kind": "missing_glyph"})
    if "Overfull " in log:
        issues.append({"kind": "layout_overflow"})
    text, pages = read_cv(stage / "CV.pdf")
    for diff in compare(normalize(markdown), text, "PDF"):
        if diff["removed"]:
            issues.append(diff)
    if re.findall(r"[\u3400-\u9fff]", markdown) != re.findall(r"[\u3400-\u9fff]", text):
        issues.append({"kind": "check_cjk_extraction"})
    return pages


def build(args):
    destination = args.output.resolve()
    if destination.exists():
        raise ValueError("Choose a new output directory to preserve previously generated files.")
    if args.max_pages is not None and args.max_pages < 1:
        raise ValueError("Page limits must be positive.")
    profile = json.loads(args.profile.read_text(encoding="utf-8-sig"))
    name, contacts, sections, issues = prepare(profile, args.profile.parent)
    markdown = render_md(name, contacts, sections)
    if DRAFT_MARKER.search(markdown):
        issues.append({"kind": "draft_marker"})
    pages = None
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp)
        ready = stage / "output"
        ready.mkdir()
        if args.format == "md":
            (ready / "CV.md").write_text(markdown, encoding="utf-8")
        else:
            source = stage / "CV.tex"
            source.write_text(render_tex(name, contacts, sections), encoding="utf-8")
            if args.format == "pdf":
                pages = compile_pdf(stage, markdown, issues)
                (stage / "CV.pdf").rename(ready / "CV.pdf")
            source.rename(ready / source.name)
        if args.max_pages is not None:
            if pages is None:
                issues.append({"kind": "page_count_unknown"})
            elif pages > args.max_pages:
                issues.append({"kind": "page_limit", "limit": args.max_pages, "actual": pages})
        ready.rename(destination)
    return {"status": "review" if issues else "no_flags", "pages": pages,
            "entries": sum(len(items) for _, items in sections), "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     epilog="0: no flags. 1: review draft. 2: input or build error.")
    parser.add_argument("profile", type=Path, help="Local JSON profile as described in references/creation.md")
    parser.add_argument("output", type=Path, help="New output directory")
    parser.add_argument("--format", choices=("pdf", "tex", "md"), default="pdf",
                        help="PDF includes XeLaTeX source. Requires xelatex and either pdftotext or mutool.")
    parser.add_argument("--max-pages", type=int, help="Limit from the user or program")
    args = parser.parse_args()
    try:
        report = build(args)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(json.dumps({"status": "error", "message": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["issues"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
