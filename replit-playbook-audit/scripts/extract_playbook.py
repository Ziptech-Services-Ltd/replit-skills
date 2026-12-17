#!/usr/bin/env python3
"""
Zero-dependency extractor for the Ziptech Replit Development Standardisation Playbook.
Supports .docx (via stdlib zipfile + xml.etree.ElementTree), .md, and .txt files.
Outputs clean structured text (headings, paragraphs, and markdown-style tables) to stdout.
"""

import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _para_text(p_elem) -> str:
    parts = []
    for node in p_elem.iter():
        tag = node.tag
        if tag == f"{W_NS}t" and node.text:
            parts.append(node.text)
        elif tag == f"{W_NS}tab":
            parts.append("\t")
        elif tag == f"{W_NS}br":
            parts.append("\n")
    return "".join(parts).strip()


def extract_docx(path: Path) -> str:
    with zipfile.ZipFile(path, "r") as zf:
        xml_bytes = zf.read("word/document.xml")

    root = ET.fromstring(xml_bytes)
    body = root.find(f"{W_NS}body")
    if body is None:
        return ""

    out_lines = []
    for child in body:
        if child.tag == f"{W_NS}p":
            txt = _para_text(child)
            if txt:
                out_lines.append(txt)
        elif child.tag == f"{W_NS}tbl":
            rows = []
            for tr in child.findall(f"{W_NS}tr"):
                cells = []
                for tc in tr.findall(f"{W_NS}tc"):
                    cell_paras = [_para_text(p) for p in tc.findall(f"{W_NS}p")]
                    cell_txt = " / ".join(p for p in cell_paras if p).replace("\n", " ")
                    cells.append(cell_txt)
                if any(cells):
                    rows.append(cells)
            if rows:
                out_lines.append("")
                for r_idx, row in enumerate(rows):
                    out_lines.append("| " + " | ".join(row) + " |")
                    if r_idx == 0 and len(rows) > 1:
                        out_lines.append("| " + " | ".join(["---"] * len(row)) + " |")
                out_lines.append("")
    return "\n".join(out_lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 extract_playbook.py <path-to-playbook.docx|md|txt>", file=sys.stderr)
        sys.exit(1)

    p = Path(sys.argv[1])
    if not p.exists():
        print(f"Error: file not found: {p}", file=sys.stderr)
        sys.exit(1)

    suffix = p.suffix.lower()
    if suffix == ".docx":
        print(extract_docx(p))
    elif suffix in (".md", ".txt", ".markdown"):
        print(p.read_text(encoding="utf-8", errors="replace"))
    else:
        print(f"Unsupported format '{suffix}'. Supported: .docx, .md, .txt", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
