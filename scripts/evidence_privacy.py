"""Standard-library publication controls; successful screening is bounded, not a secrecy proof."""

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from uuid import uuid4
from xml.dom import Node, minidom
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "evidence/public"
EXCLUSIONS = {"evidence/public/candidate_manifest.json"}
# Phase 09 publication approval: pin the existing, contextually reviewed dataset
# summary. Only its exact PNG/ZIP bytes qualify; edits require renewed review.
REVIEWED_BINARY_MANIFESTS = {
    "experiments/results/phase09_v1/analysis/summary.json": (
        "4ffcdb1b60e71b2582c36a621ec224477ca1e491fe123c2b46e05a5e6083b276"
    ),
}
SECRET = re.compile(
    r"\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b|"
    r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
)
PRIVATE_PATH = re.compile(r"(?i)\b[A-Z]:[\\/]+|/(?:home|Users)/[\w.-]+|/ro" r"ot/")
HOST = re.compile(r"\bDESKTOP-[A-Z0-9]+\b|\bS-1-5-21-(?:\d+-){2,}\d+\b")
MACHINE = re.compile(r"Intel64 Family \d+ Model \d+ Stepping \d+, [A-Za-z]+")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def path_bindings(root=ROOT, home=None, temporary=None, extra=()):
    values = [
        (str(root), "<REPOSITORY_ROOT>"),
        (str(root.parent), "<WORKSPACE_ROOT>"),
        (str(home or Path.home()), "<USER_HOME>"),
        (str(temporary or tempfile.gettempdir()), "<TEMP_ROOT>"),
        (str(Path(sys.base_prefix)), "<PYTHON_BASE>"),
    ]
    values.extend(extra)
    forms = {}
    for value, label in values:
        for variant in {value, value.replace("\\", "/")}:
            for _ in range(6):
                forms[variant] = label
                variant = json.dumps(variant, ensure_ascii=False)[1:-1]
    return sorted(forms.items(), key=lambda item: len(item[0]), reverse=True)


def sanitize(text, bindings=None, *, normalize_lines=True):
    categories = set()
    if normalize_lines and "\r\n" in text:
        text = text.replace("\r\n", "\n")
        categories.add("public_lf_normalization")
    for value, placeholder in bindings if bindings is not None else path_bindings():
        if value and value in text:
            text = text.replace(value, placeholder)
            categories.add("private_path_root")
    text, count = re.subn(r"pytest-of-[\w.-]+", "pytest-of-<USER>", text)
    if count:
        categories.add("temporary_user_identifier")
    text, count = MACHINE.subn("<MACHINE_DETAIL>", text)
    if count:
        categories.add("unnecessary_machine_detail")
    text, count = HOST.subn("<HOST_IDENTIFIER>", text)
    if count:
        categories.add("host_identifier")
    return text, sorted(categories)


def parse_xml(data):
    """Parse bounded, UTF-8 evidence only; reject declarations before parser/entity handling."""
    text = data.decode("utf-8") if isinstance(data, bytes) else data
    if len(text) > 8_000_000 or re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", text, re.I):
        raise ValueError("XML declarations/entities or oversized input require explicit review")
    return minidom.parseString(text)


def xml_signature(node):
    """Logical XML signature including namespace/prefix, ordered attributes and character data."""
    if node.nodeType in (Node.TEXT_NODE, Node.CDATA_SECTION_NODE):
        return ("text", node.data)
    if node.nodeType == Node.COMMENT_NODE:
        return ("comment", node.data)
    if node.nodeType == Node.PROCESSING_INSTRUCTION_NODE:
        return ("pi", node.target, node.data)
    children = []
    for child in node.childNodes:
        value = xml_signature(child)
        if children and value[0] == "text" and children[-1][0] == "text":
            children[-1] = ("text", children[-1][1] + value[1])
        else:
            children.append(value)
    if node.nodeType == Node.DOCUMENT_NODE:
        return ("document", tuple(children))
    if node.nodeType != Node.ELEMENT_NODE:
        raise ValueError("Unsupported XML node; content must not be discarded")
    attrs = tuple((attr.namespaceURI, attr.name, attr.value) for attr in node.attributes.values())
    return ("element", node.namespaceURI, node.tagName, attrs, tuple(children))


def sanitize_xml(data, bindings=None):
    """Transform parsed values, then serialize with lossless line-end whitespace references."""
    document = parse_xml(data)
    categories = set()

    def transform(node, depth=0):
        if depth > 128:
            raise ValueError("XML depth requires explicit review")
        if node.nodeType == Node.ELEMENT_NODE:
            for attr in node.attributes.values():
                value, found = sanitize(attr.value, bindings, normalize_lines=False)
                if attr.name == "xmlns" or attr.prefix == "xmlns":
                    if value != attr.value:
                        raise ValueError("Private namespace URI requires explicit review")
                else:
                    attr.value = value
                categories.update(found)
        if node.nodeType in (
            Node.TEXT_NODE,
            Node.CDATA_SECTION_NODE,
            Node.COMMENT_NODE,
            Node.PROCESSING_INSTRUCTION_NODE,
        ):
            node.data, found = sanitize(node.data, bindings, normalize_lines=False)
            categories.update(found)
        for child in node.childNodes:
            transform(child, depth + 1)

    def render(node):
        if node.nodeType == Node.DOCUMENT_NODE:
            standalone = (
                ""
                if node.standalone is None
                else (' standalone="yes"' if node.standalone else ' standalone="no"')
            )
            return (
                f'<?xml version="{node.version or "1.0"}" encoding="utf-8"{standalone}?>'
                + "".join(render(child) for child in node.childNodes)
            )
        if node.nodeType == Node.ELEMENT_NODE:
            attrs = "".join(
                f" {attr.name}={quoteattr(attr.value)}" for attr in node.attributes.values()
            )
            return (
                f"<{node.tagName}{attrs}>"
                + "".join(render(c) for c in node.childNodes)
                + f"</{node.tagName}>"
            )
        if node.nodeType in (Node.TEXT_NODE, Node.CDATA_SECTION_NODE):
            text = escape(node.data).replace("\r", "&#13;")
            return re.sub(
                r"[ \t]+(?=\n|$)",
                lambda m: "".join("&#32;" if c == " " else "&#9;" for c in m[0]),
                text,
            )
        if node.nodeType in (Node.COMMENT_NODE, Node.PROCESSING_INSTRUCTION_NODE):
            if re.search(r"[ \t]+(?=\n|$)", node.data):
                raise ValueError("Meaningful comment/PI whitespace requires an explicit carrier")
            return node.toxml()
        raise ValueError("Unsupported XML node; refusing content loss")

    transform(document)
    expected = xml_signature(document)
    published = (render(document) + "\n").encode("utf-8")
    if xml_signature(parse_xml(published)) != expected:
        raise ValueError("XML semantic round-trip mismatch")
    categories.update(["xml_value_aware_sanitization", "lossless_xml_whitespace_references"])
    return published, sorted(categories)


def text_carrier(text):
    """Reversible representation of sanitized logical text; never encode private raw values."""
    if violations(text.encode("utf-8")):
        raise ValueError("Text carrier requires already sanitized, privacy-screened content")
    data = (
        json.dumps(
            {"_representation": "lossless_sanitized_text_v1", "content": text},
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    ).encode("utf-8")
    if json.loads(data)["content"] != text:
        raise ValueError("Text carrier round-trip mismatch")
    return data


def validate_formats(files):
    findings = []
    for name, data in files.items():
        try:
            if name.endswith(".xml"):
                parse_xml(data)
            elif name.endswith(".json"):
                json.loads(data)
            elif name.endswith(".md.txt"):
                carrier = json.loads(data)
                if carrier.get("_representation") != "lossless_sanitized_text_v1":
                    raise ValueError("Unclassified text carrier")
                if violations(carrier["content"].encode("utf-8")):
                    raise ValueError("Private values in decoded carrier")
        except Exception as error:
            findings.append(
                {
                    "path": name,
                    "categories": ["invalid_structured_evidence"],
                    "error_type": type(error).__name__,
                }
            )
    return findings


def violations(data):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return ["binary_or_non_utf8_requires_explicit_review"]
    result = []
    if PRIVATE_PATH.search(text):
        result.append("absolute_private_path")
    if SECRET.search(text):
        result.append("credential_shape")
    if HOST.search(text) or MACHINE.search(text):
        result.append("unnecessary_host_identifier")
    if re.search(r"private-evidence-[0-9a-f]{16,}", text):
        result.append("private_archive_locator")
    return result


def json_violations(data):
    """Inspect decoded scalars; JSON newline escapes must not masquerade as drive paths."""
    try:
        value = json.loads(data)
    except (ValueError, UnicodeError):
        return violations(data)
    result = set()

    def visit(item):
        if isinstance(item, str):
            result.update(violations(item.encode("utf-8")))
        elif isinstance(item, dict):
            for key, child in item.items():
                visit(key)
                visit(child)
        elif isinstance(item, list):
            for child in item:
                visit(child)

    visit(value)
    return sorted(result)


def git(*args, binary=False):
    result = subprocess.run(
        [
            "git",
            "-c",
            "core.fsmonitor=false",
            "--git-dir=.git",
            "--work-tree=.",
            "--no-optional-locks",
            *args,
        ],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    return result.stdout if binary else result.stdout.decode("utf-8")


def candidate(staged=False):
    args = ["ls-files", "-z"] if staged else ["ls-files", "-co", "--exclude-standard", "-z"]
    names = sorted({v.decode("utf-8") for v in git(*args, binary=True).split(b"\0") if v})
    return {
        name: git("show", f":{name}", binary=True) if staged else (ROOT / name).read_bytes()
        for name in names
    }


def reviewed_binaries(files):
    """Use only supplied working/index bytes, never an unstaged on-disk receipt."""
    approved = set()
    for name, digest in REVIEWED_BINARY_MANIFESTS.items():
        data = files.get(name)
        if data is None or sha256(data) != digest:
            continue
        manifest = json.loads(data)
        root = Path(name).parent.parent
        for section, prefix in (("raw_sha256", root), ("output_sha256", root / "analysis")):
            for relative, expected in manifest[section].items():
                path = (prefix / relative).as_posix()
                if path.endswith((".png", ".zip")) and path in files:
                    if sha256(files[path]) == expected:
                        approved.add(path)
    return approved


def screen(files):
    findings = []
    approved = reviewed_binaries(files)
    for name, data in files.items():
        issues = (
            []
            if name in approved
            else json_violations(data)
            if name.endswith((".json", ".md.txt"))
            else violations(data)
        )
        if any(
            part.startswith(".venv") or part in {".cache", "__pycache__", "build", "dist"}
            for part in Path(name).parts
        ):
            issues.append("excluded_runtime_artifact")
        if issues:
            findings.append({"path": name, "categories": issues})
    return findings


def public_record(payload, destination):
    """Preserve a private original before writing a separately classified public derivative."""
    raw = (json.dumps(payload, indent=2) + "\n").encode("utf-8")
    configured = os.environ.get("SMART_CITY_PRIVATE_EVIDENCE_ROOT")
    archive = (
        Path(configured) if configured else Path(tempfile.mkdtemp(prefix="smartcity-private-"))
    )
    if archive.resolve().is_relative_to(ROOT):
        raise ValueError("private original storage must be outside the public repository")
    archive.mkdir(mode=0o700, parents=True, exist_ok=True)
    generated = archive / "generated"
    generated.mkdir(mode=0o700, exist_ok=True)
    identifier = uuid4().hex
    original = generated / f"{identifier}.json"
    with original.open("xb") as stream:
        stream.write(raw)
    assert sha256(original.read_bytes()) == sha256(raw)
    text, categories = sanitize(
        raw.decode("utf-8"), path_bindings(extra=[(str(archive), "<PRIVATE_ARCHIVE>")])
    )
    derivative = json.loads(text)
    derivative["_publication"] = {
        "classification": "sanitized_public_derivative",
        "original_id": f"generated/{identifier}",
        "original_sha256": sha256(raw),
        "redaction_categories": categories,
        "outcomes": "Actual outcomes preserved; roots are symbolic, not executable bindings",
    }
    data = (json.dumps(derivative, indent=2) + "\n").encode("utf-8")
    if json_violations(data):
        raise ValueError("public record failed privacy screen; private original retained")
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    return derivative


def public_text(data, destination):
    """Retain an original text artifact privately; publish only a labeled derivative."""
    destination = Path(destination)
    archive_value = os.environ.get("SMART_CITY_PRIVATE_EVIDENCE_ROOT")
    archive = (
        Path(archive_value)
        if archive_value
        else Path(tempfile.mkdtemp(prefix="smartcity-private-"))
    )
    if archive.resolve().is_relative_to(ROOT):
        raise ValueError("private original storage must be outside the repository")
    generated = archive / "generated"
    generated.mkdir(mode=0o700, parents=True, exist_ok=True)
    identifier = uuid4().hex
    original = generated / f"{identifier}.txt"
    with original.open("xb") as stream:
        stream.write(data)
    assert sha256(original.read_bytes()) == sha256(data)
    bindings = path_bindings(extra=[(str(archive), "<PRIVATE_ARCHIVE>")])
    if destination.suffix == ".xml":
        published, categories = sanitize_xml(data, bindings)
    else:
        text, categories = sanitize(data.decode("utf-8"), bindings)
        published = text_carrier(text)
    findings = violations(published) if destination.suffix == ".xml" else json_violations(published)
    if findings:
        raise ValueError("text privacy gate failed; original retained privately")
    destination = Path(destination)
    destination.write_bytes(published)
    public_record(
        {
            "classification": "sanitized_public_text_derivative",
            "original_id": f"generated/{identifier}",
            "original_sha256": sha256(data),
            "public_sha256": sha256(published),
            "categories": categories,
        },
        destination.with_suffix(destination.suffix + ".publication.json"),
    )


def verify(files):
    findings = screen(files) + validate_formats(files)
    manifest = json.loads(files["evidence/public/candidate_manifest.json"])
    indexed = {row["path"]: row for row in manifest["files"]}
    expected = set(files) - EXCLUSIONS
    if set(indexed) != expected:
        findings.append({"path": "candidate_manifest", "categories": ["incomplete_inventory"]})
    for name in expected & set(indexed):
        if sha256(files[name]) != indexed[name]["sha256"]:
            findings.append({"path": name, "categories": ["candidate_hash_mismatch"]})
    redactions = json.loads(files["evidence/public/redaction_manifest.json"])
    for row in redactions["derivatives"]:
        if row["public_id"] not in files or sha256(files[row["public_id"]]) != row["public_sha256"]:
            findings.append({"path": row["public_id"], "categories": ["derivative_hash_mismatch"]})
    return findings


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--verify-manifests", action="store_true")
    parser.add_argument(
        "--validate-formats",
        action="store_true",
        help="screen privacy and validate structured evidence",
    )
    args = parser.parse_args()
    files = candidate(args.staged)
    if args.verify_manifests:
        findings = verify(files)
    else:
        findings = screen(files)
        if args.validate_formats:
            findings += validate_formats(files)
    print(
        json.dumps(
            {
                "scope": "staged index bytes" if args.staged else "working candidate bytes",
                "files": len(files),
                "findings": findings,
                "limitation": "Bounded automated screen; contextual review remains required",
            },
            indent=2,
        )
    )
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
