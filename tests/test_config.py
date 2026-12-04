import hashlib

import pytest

from aqi.config import load_config


def test_load_config_preserves_provenance(tmp_path):
    path = tmp_path / "config.yaml"
    text = "name: example\n"
    path.write_text(text, encoding="utf-8")
    result = load_config(path)
    assert result["name"] == "example"
    assert result["_sha"] == hashlib.sha256(text.encode()).hexdigest()[:12]


@pytest.mark.parametrize("content", ["", "- first\n- second\n", "plain text\n"])
def test_rejects_non_mapping_config(tmp_path, content):
    path = tmp_path / "config.yaml"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="YAML mapping"):
        load_config(path)
