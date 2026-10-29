""".docx transport with the stdlib (zipfile + xml.etree): read text in, write text out.

read_text(path)  -> paragraphs joined by blank lines (tables are skipped)
write_text(path, text, title=None) -> a valid minimal Word document
This lets every command take a .docx input. Formatting is out of scope: the
docx skill builds the final submission.
"""
import re
import zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = "{%s}" % W_NS
XML_INVALID = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")

CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '</Types>')
ROOT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/></Relationships>')


def is_docx(path):
    return str(path).lower().endswith(".docx")


def _paragraph_text(p):
    parts = []
    for node in p.iter():
        if node.tag == W + "t" and node.text:
            parts.append(node.text)
        elif node.tag == W + "tab":
            parts.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            parts.append("\n")
    return "".join(parts).strip()


def _collect(node, out):
    """Walk body children; skip tables; descend into content controls (w:sdt)."""
    for child in node:
        if child.tag == W + "tbl":
            continue
        if child.tag == W + "p":
            text = _paragraph_text(child)
            if text:
                out.append(text)
        else:
            _collect(child, out)


def read_text(path):
    with zipfile.ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    body = root.find(W + "body")
    paras = []
    if body is not None:
        _collect(body, paras)
    return "\n\n".join(paras)


def _para(text, bold=False):
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    clean = XML_INVALID.sub("", text)
    return ('<w:p><w:r>%s<w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % (rpr, escape(clean)))


def write_text(path, text, title=None):
    paras = [p.strip().replace("\n", " ") for p in text.split("\n\n") if p.strip()]
    body = "".join(([_para(title, bold=True)] if title else []) + [_para(p) for p in paras])
    document = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="%s"><w:body>%s'
                '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr>'
                '</w:body></w:document>' % (W_NS, body))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES)
        zf.writestr("_rels/.rels", ROOT_RELS)
        zf.writestr("word/document.xml", document)
