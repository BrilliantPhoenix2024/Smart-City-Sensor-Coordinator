"""Synthetic privacy fixtures test infrastructure; no real user values or application claims."""

import importlib.util
import json
from pathlib import Path

MODULE = Path(__file__).resolve().parents[2] / "scripts/evidence_privacy.py"
spec = importlib.util.spec_from_file_location("privacy", MODULE)
privacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(privacy)


def test_nested_json_preserves_creation_relationship_and_outcomes(tmp_path):
    root = tmp_path / "repository"
    home = tmp_path / "example-user"
    bindings = privacy.path_bindings(root, home=home, temporary=home / "Temp")
    target = str(root / ".venv-unique-fixture")
    raw = json.dumps(
        {
            "absent": {"target": target, "exit_code": 0},
            "create": {"command": ["python", "-m", "venv", target], "exit_code": 0},
            "timestamp": "2000-01-01T00:00:00Z",
            "passed": 1,
            "embedded": json.dumps({"cwd": str(root)}),
        }
    )
    text, categories = privacy.sanitize(raw, bindings)
    result = json.loads(text)
    assert result["absent"]["target"] == result["create"]["command"][-1]
    assert result["absent"]["target"].startswith("<REPOSITORY_ROOT>")
    assert result["timestamp"] == "2000-01-01T00:00:00Z"
    assert result["passed"] == 1 and result["absent"]["exit_code"] == 0
    assert json.loads(result["embedded"])["cwd"] == "<REPOSITORY_ROOT>"
    assert categories == ["private_path_root"]


def test_screen_rejects_paths_and_credential_shapes():
    path = ("Z" + ":/" + "Users/" + "example/private").encode()
    token = ("gh" + "p_" + "A" * 36).encode()
    assert "absolute_private_path" in privacy.violations(path)
    assert "credential_shape" in privacy.violations(token)


def test_public_placeholders_and_reference_urls_are_not_private_paths():
    data = b"<REPOSITORY_ROOT>/src https://docs.python.org/3.13/ <PRIVATE_ARCHIVE>"
    assert privacy.violations(data) == []


def binary_review_fixture(monkeypatch, *, private_text=False):
    root = "experiments/results/synthetic-review"
    files = {
        root + "/source.zip": b"PK\x00\xffreviewed synthetic bytes",
        root + "/analysis/figure.png": b"\x89PNG\x00reviewed synthetic bytes",
        root + "/note.txt": ("Z" + ":/" + "Users/example/private").encode()
        if private_text
        else b"Public synthetic note\n",
    }
    manifest = {
        "raw_sha256": {
            "source.zip": privacy.sha256(files[root + "/source.zip"]),
            "note.txt": privacy.sha256(files[root + "/note.txt"]),
        },
        "output_sha256": {"figure.png": privacy.sha256(files[root + "/analysis/figure.png"])},
    }
    name = root + "/analysis/summary.json"
    files[name] = (json.dumps(manifest) + "\n").encode()
    monkeypatch.setattr(privacy, "REVIEWED_BINARY_MANIFESTS", {name: privacy.sha256(files[name])})
    return root, name, files


def test_reviewed_binary_receipt_accepts_only_reviewed_payloads(monkeypatch):
    _, _, files = binary_review_fixture(monkeypatch)
    assert privacy.screen(files) == []
    assert privacy.validate_formats(files) == []


def test_binary_payload_tampering_is_rejected(monkeypatch):
    root, _, files = binary_review_fixture(monkeypatch)
    files[root + "/analysis/figure.png"] += b"changed"
    assert [r["path"] for r in privacy.screen(files)] == [root + "/analysis/figure.png"]


def test_missing_index_manifest_cannot_use_working_manifest(monkeypatch):
    _, name, files = binary_review_fixture(monkeypatch)
    staged = {k: v for k, v in files.items() if k != name}
    assert len(privacy.screen(staged)) == 2


def test_rewritten_manifest_cannot_self_approve_new_binary(monkeypatch):
    root, name, files = binary_review_fixture(monkeypatch)
    files[root + "/source.zip"] += b"changed"
    manifest = json.loads(files[name])
    manifest["raw_sha256"]["source.zip"] = privacy.sha256(files[root + "/source.zip"])
    files[name] = (json.dumps(manifest) + "\n").encode()
    assert len(privacy.screen(files)) == 2


def test_receipt_does_not_exempt_text_or_unknown_binary(monkeypatch):
    root, _, files = binary_review_fixture(monkeypatch, private_text=True)
    files[root + "/unknown.bin"] = b"\xffunknown"
    findings = {r["path"]: r["categories"] for r in privacy.screen(files)}
    assert findings[root + "/note.txt"] == ["absolute_private_path"]
    assert findings[root + "/unknown.bin"] == ["binary_or_non_utf8_requires_explicit_review"]
