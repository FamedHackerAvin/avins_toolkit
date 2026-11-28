from dataclasses import dataclass, field
import logging
import httpx
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class CrawlerConfig:
    seeds: list[str]
    allowed_domains: list[str]
    max_pages: int = 200
    max_depth: int = 5
    delay: float = 1.0
    timeout: float = 10.0
    retries: int = 2  # Will be used later
    output_directory: str = str("data/raw")
    max_pdf_size: int = 10  # in mbs if max pages is 100 then 1000mb only
    min_text_chars: int = 100
    header: dict[str, str] = field(
        default_factory=lambda: {
            "user-agent": "AvinsCrawler/1.0 (https://github.com/FamedHackerAvin)"
        }
    )

    def __post_init__(self):
        if self.max_pages < 1:
            raise ValueError("Max pages cannot be less than zero.")
        if self.max_depth < 1:
            raise ValueError("Max depth cannot be less than zero.")
        if self.delay < 0:
            raise ValueError("Delay cannot be negative")
        if self.seeds == []:
            raise ValueError("Seeds list cannot be empty")
        for i in self.seeds:
            if httpx.URL(i).scheme == "https" or httpx.URL(i).scheme == "http":
                pass
            else:
                raise httpx.InvalidURL("URL is not valid")
        if self.allowed_domains == []:
            raise ValueError("Allowed domains cannot be empty")
        if self.timeout <= 0:
            raise ValueError("Timeout has to be positive")
        if self.retries < 0:
            raise ValueError("Retries cannot be negative")
        if self.max_pdf_size <= 0:
            raise ValueError("Max_pdf_size shld be positive")
        if self.min_text_chars <= 0:
            raise ValueError("Minimum text characters should be greater than 0")
        for i in range(len(self.allowed_domains)):
            self.allowed_domains[i] = self.allowed_domains[i].lower().strip()
        self.output_directory = Path(self.output_directory)
