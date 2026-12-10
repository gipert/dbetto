from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from dbetto import AttrsDict
from dbetto.catalog import Props
from dbetto.utils import load_attrs_dict, load_dict


def test_catalog_write(tmpdir):
    # test write_to with float
    test_dict = {
        "a": 5.1e-6,  # test standard float
        "b": 5e-6,  # test float without decimal point
        "c": float("nan"),  # test nan
        "d": float("inf"),  # test inf
        "e": float("-inf"),  # test -inf
    }
    Props.write_to(Path(tmpdir) / "test.yaml", test_dict)
    test_dict = Props.read_from(Path(tmpdir) / "test.yaml")
    assert isinstance(test_dict["a"], float)
    assert isinstance(test_dict["b"], float)
    assert isinstance(test_dict["c"], float)
    assert isinstance(test_dict["d"], float)
    assert isinstance(test_dict["e"], float)


def test_load_attrs_dict():
    testdb = Path(__file__).parent / "testdb"
    for fname in (testdb / "file1.json", testdb / "file2.yaml"):
        result = load_attrs_dict(fname)
        assert isinstance(result, AttrsDict)
        plain = load_dict(fname)
        assert result == plain


def test_load_dict_rejects_python_tags(tmp_path):
    fname = tmp_path / "evil.yaml"
    fname.write_text("a: !!python/object/apply:os.getcwd []\n", encoding="utf-8")
    with pytest.raises(yaml.constructor.ConstructorError):
        load_dict(fname)


def test_write_attrs_dict_yaml(tmp_path):
    merged = Props.add_to({"pz": {"tau": 1.5}, "a": 1}, {"pz": {"tau2": 2.5}})
    assert isinstance(merged, AttrsDict)
    assert isinstance(merged.pz, AttrsDict)

    fname = tmp_path / "pars.yaml"
    Props.write_to(fname, merged)
    assert "!!python" not in fname.read_text(encoding="utf-8")
    assert load_dict(fname) == {"pz": {"tau": 1.5, "tau2": 2.5}, "a": 1}
