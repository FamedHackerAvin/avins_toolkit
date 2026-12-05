import logging

from avins_toolkit.configs import CrawlerConfig
from avins_toolkit.crawler import Crawler
from avins_toolkit.cleaner import boilerplate_remover


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    logging.getLogger("avins_toolkit").setLevel(logging.DEBUG)

    config = CrawlerConfig(
        seeds=["https://iist.ac.in/"],
        allowed_domains=["iist.ac.in"],
        max_pages=1000,
        max_depth=6,
        delay=1.0,
    )

    crawler = Crawler(config)
    crawler.bfs()

    print(f"visited: {len(crawler.visited)}")
    print(f"failures: {crawler.failures}")
    print(f"left in queue: {len(crawler.q)}")

    boilerplate_remover(config.output_directory)
    print("Cleaned records written to data/clean.")


if __name__ == "__main__":
    main()
