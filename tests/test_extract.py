import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract import EXPECTED_COLUMNS, check_structure, extract_data, sample_by_invoice  # noqa: E402


def _sample_df():
    return pd.DataFrame(
        [["489434", "85048", "ITEM", 12, "2009-12-01 07:45:00", 6.95, 13085.0, "United Kingdom"]],
        columns=EXPECTED_COLUMNS,
    )


def test_check_structure_ok():
    info = check_structure(_sample_df())
    assert info["rows"] == 1


def test_check_structure_missing_column():
    with pytest.raises(ValueError):
        check_structure(_sample_df().drop(columns=["Price"]))


def test_extract_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_data(path=tmp_path / "tidak_ada.csv", output_path=tmp_path / "out.pkl")


def test_extract_roundtrip(tmp_path):
    csv = tmp_path / "retail.csv"
    _sample_df().to_csv(csv, index=False)
    out = extract_data(path=csv, output_path=tmp_path / "out.pkl", sample_frac=1.0)
    assert len(pd.read_pickle(out)) == 1


def test_extract_empty_file(tmp_path):
    csv = tmp_path / "kosong.csv"
    csv.write_text("")
    with pytest.raises(ValueError, match="kosong"):
        extract_data(path=csv, output_path=tmp_path / "out.pkl")


def test_extract_wrong_columns(tmp_path):
    csv = tmp_path / "salah.csv"
    csv.write_text("a,b,c\n1,2,3\n")
    with pytest.raises(ValueError, match="Kolom hilang"):
        extract_data(path=csv, output_path=tmp_path / "out.pkl")


def test_extract_latin1_file(tmp_path):
    csv = tmp_path / "latin1.csv"
    df = _sample_df()
    df.loc[0, "Description"] = "CAF\xc9 MUG"
    df.to_csv(csv, index=False, encoding="latin1")
    out = extract_data(path=csv, output_path=tmp_path / "out.pkl", sample_frac=1.0)
    assert len(pd.read_pickle(out)) == 1


def _many_invoices(n=2000, lines=3):
    rows = []
    for i in range(n):
        for j in range(lines):
            rows.append([str(500000 + i), f"S{j}", "ITEM", 1, "2010-01-01 10:00:00", 1.0, 1.0, "United Kingdom"])
    return pd.DataFrame(rows, columns=EXPECTED_COLUMNS)


def test_sampling_keeps_invoices_whole():
    df = _many_invoices()
    s = sample_by_invoice(df, 0.1)
    assert (s.groupby("Invoice").size() == 3).all()


def test_sampling_is_deterministic():
    df = _many_invoices()
    a = sample_by_invoice(df, 0.1)
    b = sample_by_invoice(df, 0.1)
    assert a.equals(b)


def test_sampling_fraction_is_close_to_target():
    df = _many_invoices()
    s = sample_by_invoice(df, 0.1)
    assert 150 <= s["Invoice"].nunique() <= 250


def test_sampling_full_returns_all_rows():
    df = _many_invoices(50)
    assert len(sample_by_invoice(df, 1.0)) == len(df)


def test_sampling_invalid_fraction():
    with pytest.raises(ValueError):
        sample_by_invoice(_many_invoices(10), 0)
    with pytest.raises(ValueError):
        sample_by_invoice(_many_invoices(10), 1.5)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])