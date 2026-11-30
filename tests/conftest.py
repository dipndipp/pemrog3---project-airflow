from pathlib import Path
import pytest
from src.extract import read_csv
from src.validate_transform import validate_and_transform

FIXTURE = Path(__file__).parent/'fixtures/demo_retail.csv'

@pytest.fixture
def raw():
    return read_csv(FIXTURE)

@pytest.fixture
def clean(raw):
    return validate_and_transform(raw)

@pytest.fixture
def isolated(tmp_path, monkeypatch):
    import src.io_utils as io
    import src.pipeline as pipeline
    from shutil import copyfile
    demo = tmp_path/'demo.csv'; copyfile(FIXTURE,demo)
    monkeypatch.setattr(io,'ROOT',tmp_path)
    monkeypatch.setattr(pipeline,'DEMO_PATH',demo)
    monkeypatch.setattr(pipeline,'SAMPLE_PATH',demo)
    return tmp_path
