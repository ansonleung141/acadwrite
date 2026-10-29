"""Docx transport contracts."""
import json
import os
import subprocess
import sys

from conftest import ROOT, read_sample
from acadwrite import docx as DX

CLI = [sys.executable, "-m", "acadwrite.cli"]


def test_roundtrip_keeps_every_paragraph(tmp_path):
    text = read_sample("test_converged")
    path = tmp_path / "rt.docx"
    DX.write_text(str(path), text)
    expected = [p.strip().replace("\n", " ") for p in text.split("\n\n") if p.strip()]
    assert DX.read_text(str(path)).split("\n\n") == expected


def test_title_is_the_first_paragraph(tmp_path):
    path = tmp_path / "t.docx"
    DX.write_text(str(path), "Body text.", title="My Title")
    assert DX.read_text(str(path)).split("\n\n") == ["My Title", "Body text."]


def test_special_characters_survive(tmp_path):
    path = tmp_path / "s.docx"
    DX.write_text(str(path), "A < B & C > D \u2014 \u201cquoted\u201d.")
    assert DX.read_text(str(path)) == "A < B & C > D \u2014 \u201cquoted\u201d."


def test_metrics_on_docx_equal_metrics_on_txt(tmp_path):
    path = tmp_path / "m.docx"
    DX.write_text(str(path), read_sample("test_converged"))
    a = json.loads(subprocess.run(CLI + ["metrics", str(path), "--json"], cwd=ROOT,
                                  capture_output=True, text=True).stdout)
    b = json.loads(subprocess.run(CLI + ["metrics", os.path.join(ROOT, "samples", "test_converged.txt"),
                                         "--json"], cwd=ROOT, capture_output=True, text=True).stdout)
    assert a["readability"] == b["readability"]


def test_qa_accepts_docx(tmp_path):
    path = tmp_path / "q.docx"
    DX.write_text(str(path), read_sample("test_converged"))
    out = subprocess.run(CLI + ["qa", str(path)], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0


def test_broken_docx_is_a_clean_error(tmp_path):
    path = tmp_path / "bad.docx"
    path.write_bytes(b"not a zip")
    out = subprocess.run(CLI + ["qa", str(path)], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 2 and "Traceback" not in out.stderr


def test_malformed_document_xml_is_a_clean_error(tmp_path):
    import zipfile
    path = tmp_path / "badxml.docx"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("word/document.xml", "<w:document")
    out = subprocess.run(CLI + ["qa", str(path)], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 2 and "Traceback" not in out.stderr
    assert "malformed" in out.stderr


def test_control_characters_are_dropped(tmp_path):
    path = tmp_path / "c.docx"
    DX.write_text(str(path), "A\x0bB")
    assert DX.read_text(str(path)) == "AB"


def test_paragraph_inside_content_control_is_read(tmp_path):
    import zipfile
    path = tmp_path / "sdt.docx"
    doc = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           '<w:body><w:sdt><w:sdtContent><w:p><w:r><w:t>Inside</w:t></w:r></w:p>'
           '</w:sdtContent></w:sdt></w:body></w:document>')
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("word/document.xml", doc)
    assert DX.read_text(str(path)) == "Inside"
