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
