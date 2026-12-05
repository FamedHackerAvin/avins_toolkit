from avins_toolkit.storage import save_record
from bs4 import BeautifulSoup
import json
from pathlib import Path
from glob import glob


def html_cleaner(
    url,
    r,
    min_len,
    noise_tags=(
        "script",
        "noscript",
        "style",
        "svg",
        "canvas",
        "template",
        "iframe",
        "embed",
        "form",
        "button",
        "input",
        "select",
        "textarea",
        "label",
        "nav",
        "header",
        "footer",
        "aside",
    ),
):
    soup = BeautifulSoup(r, "html.parser")
    if soup.body is not None:
        for tags in noise_tags:
            for snippet in soup.body.find_all(tags):
                snippet.decompose()
    if soup.title is not None and soup.body is not None:
        d = {
            "url": url,
            "title": soup.title.get_text(strip=True, separator=" "),
            "text": soup.body.get_text(strip=True, separator="\n"),
        }
        " ".join(d["text"].split())
    elif soup.title is None and soup.body is not None:
        d = {"url": url, "title": "", "text": soup.body.get_text(strip=True, separator=" ")}
        " ".join(d["text"].split())
    else:
        d = {"url": url, "title": "", "text": ""}
    if len(d["text"]) <= min_len:
        d["text"] = ""
    return d


def boilerplate_remover(folder):
    p = Path(folder)
    record = {}
    files = sorted(glob("*.json", root_dir=p))
    for i in files:
        data = json.loads((p / i).read_text(encoding="utf-8"))["text"]
        page_lines = set()
        for line in data.splitlines():
            l = line.strip()
            if l == "" or l in page_lines:
                continue
            page_lines.add(l)
            record[l] = record.get(l, 0) + 1
    out_dir = Path("data/clean")
    out_dir.mkdir(parents=True, exist_ok=True)
    count = {}
    for i in files:
        lst = []
        rec = json.loads((p / i).read_text(encoding="utf-8"))
        for i in rec["text"].splitlines():
            txt = i.strip()
            if txt == "":
                continue
            if count.get(txt, 0) <= max(3, 0.05 * record[txt]):
                lst.append(txt)
                count[txt] = count.get(txt, 0) + 1
        new_text = "\n".join(lst)
        if len(new_text) < 100:
            continue
        rec["text"] = new_text
        save_record(rec, out_dir)
