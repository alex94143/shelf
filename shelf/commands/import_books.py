"""shelf import FILE"""

from __future__ import annotations

import argparse
import csv

from shelf.store import ShelfError, Store

HEADER = ["title", "author"]


def register(subparsers) -> None:
    parser = subparsers.add_parser("import", help="add books from a CSV file")
    parser.add_argument("file", metavar="FILE", help="a CSV file with the header title,author")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    # Read the whole file first, so a bad row leaves the shelf unchanged.
    rows = read_books(args.file)
    shelved = {(book.title, book.author): book for book in reversed(store.load())}
    added = 0
    for row in rows:
        if row in shelved:
            print(f"Skipped {shelved[row]} (already on your shelf)")
            continue
        shelved[row] = store.add(*row)
        added += 1
        print(f"Added {shelved[row]}")
    noun = "book" if added == 1 else "books"
    print(f"Imported {added} {noun}, skipped {len(rows) - added}.")
    return 0


def read_books(path: str) -> list[tuple[str, str]]:
    """Return the (title, author) rows of a CSV file, or raise ShelfError."""
    books = []
    try:
        # utf-8-sig also accepts the byte order mark that Excel writes.
        with open(path, encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file, strict=True)
            if next(reader, None) != HEADER:
                raise ShelfError(f"{path}: the first line must be title,author")
            for row in reader:
                if not row:  # a blank line
                    continue
                if len(row) != len(HEADER) or not all(value.strip() for value in row):
                    raise ShelfError(
                        f"{path}: line {reader.line_num}: expected a title and an author"
                    )
                books.append((row[0], row[1]))
    except OSError as error:
        raise ShelfError(f"cannot read {path}: {error.strerror}") from error
    except (UnicodeDecodeError, csv.Error) as error:
        raise ShelfError(f"{path} is not a valid UTF-8 CSV file: {error}") from error
    return books
