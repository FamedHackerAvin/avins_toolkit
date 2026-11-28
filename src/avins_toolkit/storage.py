import hashlib
import json
from pathlib import Path


def _short_hash(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()[:12]


def save_record(record: dict, output_dir: Path) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{_short_hash(record['url'])}.json"
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def save_pdf(content: bytes, url: str, pdf_dir: Path) -> Path:
    pdf_dir = Path(pdf_dir)
    pdf_dir.mkdir(parents=True, exist_ok=True)
    path = pdf_dir / f"{_short_hash(url)}.pdf"
    path.write_bytes(content)
    return path
