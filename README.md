 # Avin's Toolkit

A collection of reusable tools and utilities for everyday development tasks.

## Getting started

Browse the project files to find the tool you need. Check each tool's source and documentation for its inputs, requirements, and usage before using it.

## Usage

Usage depends on the individual tool. Refer to that tool's documentation or examples where available; no single command or installation method is assumed for the whole toolkit.

## Contributing

When adding a tool:

- Include a short description of its purpose.
- Document its requirements and configuration options.
- Provide runnable examples and expected output.
- Explain relevant limitations or safety considerations.

# Crawler

The crawler collects web pages and PDFs from a set of seed websites and stores extracted text as JSON.

## Requirements

Python 3.10 or newer. From the project root:

```bash
pip install -e .
```

This installs the package and its dependencies (`httpx`, `beautifulsoup4`, `pymupdf`), which are listed in `pyproject.toml`. `urllib.robotparser` is part of the standard library.

Check for optional dependencies if required.

## Running the crawler

```bash
python run_crawler.py
```
## Running the crawler

Run the crawler directly with:

```bash
python run_crawler.py
```

Or install all dependencies directly listed in pyproject.toml:

```bash
pip install -e .
```

Select which optional dependencies to work with.

The entry-point script coordinates `configs.py`, `crawler.py`, `pdf.py`, and `storage.py`. Change the crawl settings in `run_crawler.py` or the relevant module before starting a crawl.

## Configuration

Review `configs.py` before starting a crawl. Key settings include:

| Option | Description |
| --- | --- |
| `seeds` | Starting URLs (https) for the breadth-first crawl |
| `allowed_domains` | Plain hostnames the crawler may visit, without `https://`, for example `www.iist.ac.in` (subdomains of an entry are allowed too) |
| `delay` | Seconds to wait between requests (default 1) |
| `max_depth` | Maximum link depth from a seed URL |
| `max_pages` | Maximum number of records to collect |
| `min_text_chars` | Minimum extracted text required before saving a record |
| `max_pdf_size` | Maximum PDF file size in MB |
| `output_directory` | Where JSON records are saved (PDFs go in a `pdfs` subfolder) |

The cleaner caps boilerplate lines based on corpus-wide occurrence: lines are retained for 5% of collected files, subject occurrences over 3 times.

## Politeness and scope

The crawler checks the target domain's `robots.txt` file and follows the applicable crawling rules. It uses a fixed time delay (configurable in `crawler.py`) rather than the crawl delay declared in `robots.txt`.

Do not crawl a website unless you have permission. Respect robots exclusions, terms of service, rate limits, and applicable data-protection requirements.

## Approach

The crawler uses breadth-first search (BFS), starting from the configured seed URLs and following links found in each visited page.

1. Fetch a page with `httpx`.
2. Check whether crawling the URL is permitted.
3. Parse HTML with Beautiful Soup and remove selected boilerplate tags.
4. Extract PDF text with PyMuPDF.
5. Apply file-size and character-count limits.
6. Save usable results as JSON.
7. Add discovered URLs to the crawl queue.

HTML cleaning is performed by decomposing selected tags in the `html_cleaner` function in `cleaner.py`. Adjust that function if different tags or content elements should be removed.

BFS was chosen instead of PageRank because the crawler was designed for a small, constrained search area.

## Output format

Each collected item is written as JSON with three fields:

| Field | Description |
| --- | --- |
| `url` | Source URL |
| `title` | Extracted page or document title |
| `text` | Cleaned extracted text |

Example:

```json
{
  "url": "https://example.com/page",
  "title": "Example page",
  "text": "Extracted page text"
}
```

## Logging and Exception handling

### Logging

- Each module has it's own logger and `run_crawler.py` sets it up at INFO level.
- At INFO httpx request lines for each website will also be shown. Other messages are: warnings and errors (4xx, 5xx, robot problems, authorization requiring files) and debug lines (skipped non-HTML/pdf/less text).
- Debug messages are hidden, enable them using 
```python
    logging.getLogger("avins_toolkit").setLevel(logging.DEBUG)
```  
- To save logs from console run
```bash
    python run_crawler.py 2>&1 | tee crawl.log
```

### Exception Handling 

- Network errors and non 2xx responses are caught per URL, logged and recorded in `crawler.failures`. A failed request never stops the crawl.
- A 404 exception in fetching `robots.txt` assumes allow all and any other 4xx or 5xx error is assumed to be a deny all. Failed fetches due to network errors on robots.txt show up in failures too and other errors just denies all subdomains and shows up as a warning. 
- PDFs: over the size cap means skipped with a warning. Corrupt, encrypted, or scanned PDFs are logged and skipped, and PDFs with too little text are dropped.
- Config raises ValueErrors for values that will break the crawler.

## Project files

| File | Responsibility |
| --- | --- |
| `run_crawler.py` | Entry point for starting a crawl |
| `configs.py` | Crawl settings and configurable limits |
| `crawler.py` | URL queue, BFS traversal, HTTP fetching, and politeness handling |
| `pdf.py` | PDF discovery and text extraction |
| `storage.py` | Output paths and data storage |
| `cleaner.py` | HTML and corpus-wide boilerplate cleaning |

Run the scripts from the project directory or ensure it is available on your Python path.

## Tests and results

The crawler was tested against the IIST official website (`iist.ac.in`) with a maximum of 1000 pages and depth 6. It collected 1000 pages that met the data thresholds and extracted more than 120 PDFs. More than 2500 URLs remained in the queue when the crawl ended.

The initial JSON output was approximately 6.8 MB. Boilerplate and unnecessary-data removal reduced it to approximately 5.9 MB (a file size reduction of 13%), a character reduction from 4,189,294 to 3,274,394 (about 22% reduction). Cleanup reduced the collected page count from 1000 to 938. PDF and JSON files together reached about 107 MBs including PDFs.

Logger output recorded visited URLs and crawl failures.

## Limitations and scope of improvement

- Does not use the wait time declared in robots.txt; a fixed delay is used instead.
- Boilerplate removal is a simple repeated-line filter, tuned to the extracted data, so it only thins repeats approximately.
- The 1000 collected pages are a breadth-first sample, not the whole site.
- Pages whose content is rendered by JavaScript come out nearly empty and are dropped.
- Tables and images are not extracted, and scanned PDFs give no text. OCR (for example Tesseract through PyMuPDF) could be added.
- With the whole domain allowed, the crawler wandered into other subdomains (webmail, a calendar trap); pinning `allowed_domains` to `www.iist.ac.in` avoids this.
- No retries or resume, and PDFs are fully downloaded before the size check.