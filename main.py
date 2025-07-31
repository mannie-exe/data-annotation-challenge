#!/usr/bin/env python
# Requires:
#   - python>=3.13
#   - bs4>=0.0.2
#   - requests>=2.32.4

from sys import argv, exit

import logging
from logging import StreamHandler

import requests
from bs4 import BeautifulSoup, Tag

LOGGER = logging.getLogger(__name__)
LOGGER.addHandler(StreamHandler())


def fetch_url(url: str) -> str | None:
    try:
        r = requests.get(url)

        if r.status_code < 200 or r.status_code >= 300:
            LOGGER.error(
                f"Invalid response code during fetch: {r.status_code}, of URL {url}"
            )
            return None

        return r.text
    except Exception as e:
        LOGGER.error(f"Error fetching URL: {e}")


def extract_secret_message(
    html_tree: BeautifulSoup,
) -> dict[tuple[int, int], str] | None:
    try:
        table = html_tree.find("table")
        if table is None or not isinstance(table, Tag):
            LOGGER.error("Failed to find table in HTML tree")
            return None

        rows = table.find_all("tr")[1:]

        grid_dict = {}
        for row in rows:
            if not isinstance(row, Tag):
                continue

            cells = row.find_all("td")
            if len(cells) == 3:
                if (
                    not isinstance(cells[0], Tag)
                    or not isinstance(cells[1], Tag)
                    or not isinstance(cells[2], Tag)
                ):
                    return None

                x = int(cells[0].get_text(strip=True))
                char = cells[1].get_text(strip=True)
                y = int(cells[2].get_text(strip=True))

                grid_dict[(x, y)] = char

        return grid_dict
    except Exception as e:
        LOGGER.error(f"Error extracting data: {e}")
        return None


def decode_secret_message(secret_message: dict[tuple[int, int], str]) -> str | None:
    try:
        max_x = max(x for x, _ in secret_message.keys())
        max_y = max(y for _, y in secret_message.keys())

        # INFO: the message coordinate system is ordered from the BOTTOM-LEFT
        decoded_message: str = ""
        for y in range(max_y, -1, -1):
            for x in range(0, max_x + 1):
                char = secret_message.get((x, y), " ")
                decoded_message += char
            decoded_message += "\n"

        return decoded_message
    except Exception as e:
        LOGGER.error(f"Error decoding secret message: {e}")


def print_help() -> None:
    print("Usage: <python> main.py <Google Docs assignment URL>")


if __name__ == "__main__":
    if len(argv) < 2 or argv[1] is None:
        LOGGER.error("No URL provided")
        print_help()
        exit(1)

    if argv[1] == "-h" or argv[1] == "--help":
        print_help()
        exit(0)

    try:
        url_contents: str | None = fetch_url(argv[1])
        if url_contents is None:
            exit(1)

        html_tree: BeautifulSoup = BeautifulSoup(url_contents, "html.parser")

        secret_message: dict[tuple[int, int], str] | None = extract_secret_message(
            html_tree
        )
        if secret_message is None:
            exit(1)

        decoded_message: str | None = decode_secret_message(secret_message)
        if decoded_message is None:
            exit(1)

        print(decoded_message)
    except:
        LOGGER.error("")
        exit(1)
