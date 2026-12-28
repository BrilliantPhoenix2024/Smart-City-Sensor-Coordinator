"""Synthetic format/round-trip regressions; no private paths or real archive fixtures."""

import importlib.util
import json
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

import pytest

MODULE = Path(__file__).resolve().parents[2] / "scripts/evidence_privacy.py"
spec = importlib.util.spec_from_file_location("format_privacy", MODULE)
privacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(privacy)


def test_xml_values_namespaces_order_special_characters_and_idempotence(tmp_path):
    root = tmp_path / "synthetic-repository"
    bindings = privacy.path_bindings(root)
    value = str(root / "item") + " & <angle> \"double\" 'single'"
    source = (
        '<?xml version="1.0"?><r:results xmlns:r="urn:synthetic" tests="1" failures="1">'
        "<?check safe?><r:error path="
        + quoteattr(value)
        + ">"
        + escape(value + "  \n\tindented  \n")
        + '</r:error><!--retained--><r:next code="2"></r:next></r:results>'
    ).encode()
    original_digest = privacy.sha256(source)
    result, _ = privacy.sanitize_xml(source, bindings)
    doc = privacy.parse_xml(result)
    error = doc.getElementsByTagNameNS("urn:synthetic", "error")[0]
    assert error.getAttribute("path") == value.replace(str(root), "<REPOSITORY_ROOT>")
    assert error.firstChild.data == (value + "  \n\tindented  \n").replace(
        str(root), "<REPOSITORY_ROOT>"
    )
    assert doc.documentElement.tagName == "r:results"
    assert doc.documentElement.getAttribute("failures") == "1"
    assert [a.name for a in error.attributes.values()] == ["path"]
    assert b"<!--retained-->" in result and b"<?check safe?>" in result
    assert b"&#32;" in result
    assert privacy.sanitize_xml(result, bindings)[0] == result
    assert privacy.sha256(source) == original_digest
    assert str(root).encode() not in result
    assert privacy.violations(result) == []


def test_xml_literal_entities_cdata_and_attribute_character_references():
    source = (
        b'<r value="&quot; &amp; &lt; &#13;&#10; &#9;">&amp;lt;<![CDATA[<raw>&  ]]>\n&#13;&#10;</r>'
    )
    original = privacy.xml_signature(privacy.parse_xml(source))
    result, _ = privacy.sanitize_xml(source, [])
    assert privacy.xml_signature(privacy.parse_xml(result)) == original
    assert privacy.sanitize_xml(result, [])[0] == result


def test_xml_rejects_doctype_and_external_entity_declarations():
    source = b'<!DOCTYPE r [<!ENTITY x SYSTEM "file:' + b'///synthetic-not-read">]><r>&x;</r>'
    with pytest.raises(ValueError, match="declarations"):
        privacy.sanitize_xml(source, [])


def test_markdown_and_diagnostic_whitespace_carrier_is_lossless():
    logical = 'Heading  \nnext\n```python\n    value = "x  "\n```\ntrace:  \n\t\n\n'
    result = privacy.text_carrier(logical)
    assert json.loads(result)["content"] == logical
    assert result == privacy.text_carrier(logical)
    assert not any(line.endswith((b" ", b"\t")) for line in result.splitlines())
    assert privacy.validate_formats({"snapshot.md.txt": result}) == []


def test_format_validator_rejects_malformed_xml_and_unclassified_text():
    findings = privacy.validate_formats(
        {"broken.xml": b'<r attr="<PLACEHOLDER>"></r>', "old.md.txt": b"unclassified"}
    )
    assert len(findings) == 2


def test_carrier_refuses_private_content_instead_of_hiding_it():
    private = "Z" + ":/" + "Users/" + "synthetic/value"
    with pytest.raises(ValueError, match="sanitized"):
        privacy.text_carrier(private)


def test_json_newline_escape_is_not_a_drive_path_but_real_scalar_path_is_detected():
    carrier = privacy.text_carrier("Appendix B" + ":\n\ncontent")
    assert privacy.screen({"snapshot.md.txt": carrier}) == []
    private = "Z" + ":/" + "Users/" + "synthetic/value"
    assert privacy.json_violations(json.dumps({"nested": [{"value": private}]}).encode())
