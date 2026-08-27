#!/usr/bin/env python3
"""Extract plain text from Office and HTML files for /SBcompiler.

The Read tool parses PDF/text/images natively but NOT Office formats (ZIP+XML),
and on HTML it returns the raw markup (styles/scripts = noise). This script
pulls the readable text out using only the Python standard library — no external
dependencies — so the compiler can turn .docx/.pptx/.xlsx/.html sources into
atomic notes just like a PDF, seeing the content and not the scaffolding.

Usage:
    python sbextract.py <file.docx|.pptx|.xlsx|.html|.htm>

Prints the extracted plain text to stdout (UTF-8). Paragraphs/cells separated by
newlines; slides separated by a "--- slide N ---" marker. For HTML, <style> and
<script> blocks are dropped and tags stripped, leaving the visible text. Exits
non-zero with a message on unsupported/corrupt files.

Home of all framework scripts: Second Brain/.claude/scripts/
"""
import sys
import os
import re
import zipfile
import html


def _clean(xml_text):
    """Turn a run of WordprocessingML/DrawingML XML into readable text."""
    # Paragraph / line / tab boundaries → whitespace before stripping tags.
    xml_text = re.sub(r"</w:p>|</a:p>|<w:br/>|<a:br/>", "\n", xml_text)
    xml_text = re.sub(r"<w:tab/>", "\t", xml_text)
    # Drop every remaining tag.
    text = re.sub(r"<[^>]+>", "", xml_text)
    text = html.unescape(text)
    # Collapse excess blank lines.
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_docx(z):
    with z.open("word/document.xml") as f:
        return _clean(f.read().decode("utf-8", "replace"))


def extract_pptx(z):
    slides = sorted(
        (n for n in z.namelist()
         if re.match(r"ppt/slides/slide\d+\.xml$", n)),
        key=lambda n: int(re.search(r"(\d+)", n).group(1)),
    )
    out = []
    for i, name in enumerate(slides, 1):
        with z.open(name) as f:
            txt = _clean(f.read().decode("utf-8", "replace"))
        if txt:
            out.append(f"--- slide {i} ---\n{txt}")
    return "\n\n".join(out)


def extract_xlsx(z):
    strings = []
    if "xl/sharedStrings.xml" in z.namelist():
        with z.open("xl/sharedStrings.xml") as f:
            data = f.read().decode("utf-8", "replace")
        for m in re.findall(r"<t[^>]*>(.*?)</t>", data, flags=re.S):
            strings.append(html.unescape(re.sub(r"<[^>]+>", "", m)))
    return "\n".join(s for s in strings if s.strip())


def extract_html(text):
    """Strip an HTML page down to its visible text (drops style/script/markup)."""
    text = re.sub(r"<script\b[^>]*>.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<style\b[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    # Pull the <title> up front if present.
    m = re.search(r"<title[^>]*>(.*?)</title>", text, flags=re.S | re.I)
    title = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else ""
    # Block-level tags → line breaks so structure survives.
    text = re.sub(r"</(p|div|h[1-6]|li|tr|section|article|header|footer|main|ul|ol|table)>",
                  "\n", text, flags=re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    body = text.strip()
    return (f"# {title}\n\n{body}" if title else body)


ZIP_EXTRACTORS = {".docx": extract_docx, ".pptx": extract_pptx, ".xlsx": extract_xlsx}


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python sbextract.py <file.docx|.pptx|.xlsx|.html|.htm>")
    path = sys.argv[1]
    ext = os.path.splitext(path)[1].lower()
    if not os.path.isfile(path):
        sys.exit(f"not a file: {path}")
    sys.stdout.reconfigure(encoding="utf-8")

    if ext in (".html", ".htm"):
        with open(path, encoding="utf-8", errors="replace") as f:
            print(extract_html(f.read()))
        return

    fn = ZIP_EXTRACTORS.get(ext)
    if not fn:
        sys.exit(f"unsupported format: {ext} (use .docx/.pptx/.xlsx/.html)")
    try:
        with zipfile.ZipFile(path) as z:
            print(fn(z))
    except zipfile.BadZipFile:
        sys.exit(f"not a valid Office (zip) file: {path}")


if __name__ == "__main__":
    main()
