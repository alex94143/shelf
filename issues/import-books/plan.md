# Plan: import books from a CSV file

Command: `python3 -m shelf import FILE`

**Status:** Tasks 1 and 2 are finished. Task 2 is the commit "Skip and report duplicates in shelf import".

**Decision on duplicates:** skip and report. When a row's exact title and author are already on the shelf, keep the existing book, print a line for the skipped row, and import the rest.

## Task 1: Read the CSV and import new books (finished)

Commit "Add shelf import command for CSV files" on the branch `import-books-from-csv`.

- [x] Add the command in `shelf/commands/import_books.py`. Commands are found automatically, so `cli.py` does not change.
- [x] Read the file with Python's `csv` module, so `"I, Robot"` stays one title. Require the header `title,author`.
- [x] Give each book the next ID and the status `to-read`, and print the same `Added ...` line as `add`.
- [x] Check the whole file before saving. A missing file, a wrong header, or a row without exactly one title and one author prints `shelf: error: ...`, exits with code 1, and adds nothing.
- [x] Add tests in `tests/test_import.py`: file order, a quoted comma, and each of those errors leaving the shelf unchanged.

With Task 1 alone, duplicate rows are added again. Importing `books.csv` into an empty shelf adds all 7 rows, although they are only 5 different books.

## Task 2: Skip and report duplicates (finished)

- [x] Before adding a row, compare its title and author with the books on the shelf, including those added earlier in the same import. The match is exact, so different capitalization or spacing counts as a different book.
- [x] For a match, leave the existing book as it is, including its status, and print a line such as `Skipped #4 [to-read] Piranesi by Susanna Clarke (already on your shelf)`.
- [x] End with a total, such as `Imported 5 books, skipped 2.` Skipped rows are not an error, so the exit code is 0.
- [x] Add tests: a book already on the shelf is skipped and keeps its status, a repeat within the file is skipped, and a second import of the same file adds nothing.

## Final check (after Task 2)

- [x] Run the full test suite with `python3 -m unittest`.
- [x] Import `books.csv` twice into a temporary shelf, using `SHELF_PATH`. The first run adds 5 and skips 2. The second adds 0 and skips 7.

## Not in this plan

`add` still allows duplicates.
