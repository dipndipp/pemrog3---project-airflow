"""Atomic file writes and isolated run paths. Only read trusted internal pickle files."""
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from .contracts import ROOT


def sha256_file(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def run_key(run_id):
    return hashlib.sha256(str(run_id).encode()).hexdigest()[:24]


def run_paths(key):
    if not re.fullmatch(r'[0-9a-f]{24}', key):
        raise ValueError('Invalid run key')
    return {
        'raw': ROOT / 'data/interim' / key / 'retail_raw.pkl',
        'clean': ROOT / 'data/interim' / key / 'retail_clean.pkl',
        'csv': ROOT / 'data/processed' / key / 'retail_clean.csv',
        'audit': ROOT / 'data/reports' / key / 'quality_audit.json',
        'verification': ROOT / 'data/reports' / key / 'verification.json',
        'summary': ROOT / 'data/reports' / key / 'processing_summary.json',
        'events': ROOT / 'data/reports' / key / 'events',
    }


def atomic_write(path, writer):
    """Write beside destination then replace. On failure, old file is unchanged."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f'.{path.name}.', suffix='.tmp', dir=path.parent)
    os.close(fd)
    temp = Path(tmp)
    try:
        writer(temp)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    return path


def write_json(path, value):
    return atomic_write(path, lambda p: p.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8'))


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))
