"""Build a journal-facing manuscript candidate from the internal Markdown draft."""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@dataclass
class BibEntry:
    key: str
    entry_type: str
    fields: dict[str, str]
    citation_year: str = ""


def parse_bib(text: str) -> dict[str, BibEntry]:
    entries: dict[str, BibEntry] = {}
    pattern = re.compile(r"@(?P<type>\w+)\{(?P<key>[^,]+),(?P<body>.*?)(?=\n@|\Z)", re.S)
    field_pattern = re.compile(r"\n\s*(?P<name>[a-zA-Z_]+)\s*=\s*\{(?P<value>.*?)\}\s*,?", re.S)
    for match in pattern.finditer(text):
        fields = {
            field.group("name").lower(): re.sub(r"\s+", " ", field.group("value")).strip()
            for field in field_pattern.finditer(match.group("body"))
        }
        key = match.group("key").strip()
        entries[key] = BibEntry(key=key, entry_type=match.group("type"), fields=fields)
    return entries


def split_authors(author_field: str) -> list[str]:
    protected = re.sub(r"\{\{([^{}]+)\}\}", r"\1", author_field)
    return [part.strip().strip("{}") for part in protected.split(" and ") if part.strip()]


def clean_author(author: str) -> str:
    return re.sub(r"\s+", " ", author.strip().strip("{}")).strip()


def surname(author: str) -> str:
    author = clean_author(author)
    if author in {"OpenAQ", "NASA POWER"}:
        return author
    if "," in author:
        return author.split(",", 1)[0].strip()
    parts = author.split()
    if any("." in part for part in parts) or any(part.lower() in {"bureau", "administration", "agency", "power"} for part in parts):
        return author
    return parts[-1] if parts else author


def initials(given: str) -> str:
    parts = [part for part in re.split(r"[\s.-]+", given.strip()) if part]
    return " ".join(f"{part[0]}." for part in parts)


def apa_author_name(author: str) -> str:
    author = clean_author(author)
    if author in {"OpenAQ", "NASA POWER"} or "U.S." in author:
        return author
    if "," not in author:
        return author
    last, first = [part.strip() for part in author.split(",", 1)]
    init = initials(first)
    return f"{last}, {init}" if init else last


def apa_author_list(authors: list[str]) -> str:
    formatted = [apa_author_name(author) for author in authors]
    if not formatted:
        return ""
    if len(formatted) == 1:
        return formatted[0]
    if len(formatted) == 2:
        return f"{formatted[0]}, & {formatted[1]}"
    return f"{', '.join(formatted[:-1])}, & {formatted[-1]}"


def citation_label(entry: BibEntry) -> str:
    authors = split_authors(entry.fields.get("author", ""))
    year = entry.citation_year or entry.fields.get("year", "n.d.")
    if not authors:
        return year
    first = surname(authors[0])
    if len(authors) == 1:
        return f"{first}, {year}"
    if len(authors) == 2:
        return f"{first} & {surname(authors[1])}, {year}"
    return f"{first} et al., {year}"


def replace_citations(text: str, entries: dict[str, BibEntry]) -> str:
    def repl(match: re.Match[str]) -> str:
        content = match.group(1)
        keys = [part.strip().lstrip("@") for part in content.split(";")]
        labels = [citation_label(entries[key]) for key in keys if key in entries]
        return f"({'; '.join(labels)})"

    return re.sub(r"\[(@[A-Za-z0-9_]+(?:;\s*@[A-Za-z0-9_]+)*)\]", repl, text)


def sentence_case(title: str) -> str:
    if not title:
        return title
    return title[0].upper() + title[1:]


def doi_or_url(fields: dict[str, str]) -> str:
    doi = fields.get("doi")
    if doi:
        return f"https://doi.org/{doi}"
    return fields.get("url", "")


def with_terminal_period(text: str) -> str:
    text = text.strip()
    if not text:
        return text
    return text if text.endswith(".") else f"{text}."


def page_range(pages: str) -> str:
    return pages.replace("--", "\u2013")


def pages_or_article(pages: str) -> str:
    pages = page_range(pages)
    if pages.isdigit() and len(pages) >= 5:
        return f"Article {pages}"
    return pages


def reference_line(entry: BibEntry) -> str:
    fields = entry.fields
    authors = apa_author_list(split_authors(fields.get("author", "")))
    year = entry.citation_year or fields.get("year", "n.d.")
    title = sentence_case(fields.get("title", ""))
    suffix = doi_or_url(fields)

    if entry.entry_type.lower() == "article":
        journal = fields.get("journal", "")
        volume = fields.get("volume", "")
        number = fields.get("number", "")
        pages = pages_or_article(fields.get("pages", ""))
        vol = volume
        if number:
            vol = f"{vol}({number})" if vol else f"({number})"
        journal_bits = ", ".join(bit for bit in [journal, vol, pages] if bit)
        core = f"{authors} ({year}). {title}. {journal_bits}."
    elif entry.entry_type.lower() == "inproceedings":
        booktitle = fields.get("booktitle", "")
        volume = fields.get("volume", "")
        pages = page_range(fields.get("pages", ""))
        publisher = fields.get("publisher", "")
        if pages:
            core = f"{authors} ({year}). {title}. In {booktitle} (pp. {pages})."
            if publisher:
                core = f"{core} {publisher}."
        else:
            venue = ", ".join(bit for bit in [booktitle, volume] if bit)
            core = f"{authors} ({year}). {title}. {venue}."
    else:
        descriptor = " [dataset]" if fields.get("type", "").lower() == "dataset" else ""
        core = f"{authors} ({year}). {title}{descriptor}."
        url = fields.get("url", "")
        accessed = fields.get("accessed", "")
        if url and accessed:
            return f"{core} Retrieved from {url}. Accessed {accessed}."

    if suffix:
        return with_terminal_period(f"{core} {suffix}")
    return with_terminal_period(core)


def reference_list(entries: dict[str, BibEntry]) -> str:
    ordered = sorted(entries.values(), key=lambda item: (surname(split_authors(item.fields.get("author", ""))[0]).lower(), item.fields.get("year", ""), item.fields.get("title", "")))
    lines = ["## References", ""]
    lines.extend(reference_line(entry) for entry in ordered)
    return "\n".join(lines)


def add_year_suffixes(entries: dict[str, BibEntry]) -> None:
    grouped: dict[tuple[str, str], list[BibEntry]] = {}
    for entry in entries.values():
        authors = split_authors(entry.fields.get("author", ""))
        first_author = surname(authors[0]) if authors else ""
        year = entry.fields.get("year", "n.d.")
        grouped.setdefault((first_author, year), []).append(entry)

    for (_, year), group in grouped.items():
        if len(group) == 1:
            group[0].citation_year = year
            continue
        for index, entry in enumerate(sorted(group, key=lambda item: item.fields.get("title", ""))):
            entry.citation_year = f"{year}{chr(ord('a') + index)}"


def strip_internal_control(text: str) -> str:
    text = re.sub(r"\n## Draft Control Note\n.*\Z", "", text, flags=re.S).rstrip()
    text = re.sub(r"\nAcademic-pipeline status:.*\n", "\n", text, count=1)
    return text.strip()


def add_submission_sections(text: str) -> str:
    disclosure = """## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work, the author used OpenAI Codex as a human-directed coding assistant for script implementation and debugging, and as a support tool for literature organization and wording refinement. The author directed the research design, data analysis decisions, interpretation, manuscript claims, and final revisions, and takes full responsibility for the content of the manuscript.
"""
    return f"{text}\n\n{disclosure.strip()}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="manuscript/pm25_transfer_mlwa_draft_v0_4.md")
    parser.add_argument("--bib", default="references/sources.bib")
    parser.add_argument("--out", default="manuscript/pm25_transfer_mlwa_submission_candidate.md")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = ROOT / args.input
    bib_path = ROOT / args.bib
    out_path = ROOT / args.out

    entries = parse_bib(bib_path.read_text(encoding="utf-8"))
    add_year_suffixes(entries)
    text = input_path.read_text(encoding="utf-8")
    text = strip_internal_control(text)
    text = replace_citations(text, entries)
    text = add_submission_sections(text)
    text = f"{text}\n\n{reference_list(entries)}\n"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    print(f"Wrote submission candidate to {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
