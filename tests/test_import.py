from tests.support import ShelfTestCase


class ImportCommandTest(ShelfTestCase):
    def import_csv(self, content: str):
        (self.home / "new.csv").write_text(content, encoding="utf-8")
        return self.shelf("import", "new.csv")

    def assert_rejected(self, result, message: str) -> None:
        """The import failed cleanly and the shelf still holds only Dune."""
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, f"shelf: error: {message}\n")
        self.assertEqual(self.shelf("list").stdout, "#1 [to-read] Dune by Frank Herbert\n")

    def test_import_adds_new_books_in_file_order(self):
        self.shelf("add", "Dune", "Frank Herbert")

        result = self.import_csv(
            "title,author\nPiranesi,Susanna Clarke\nKindred,Octavia E. Butler\n"
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Added #2 [to-read] Piranesi by Susanna Clarke",
            "Added #3 [to-read] Kindred by Octavia E. Butler",
            "Imported 2 books, skipped 0.",
        ])
        self.assertEqual(self.shelf("list").stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [to-read] Piranesi by Susanna Clarke",
            "#3 [to-read] Kindred by Octavia E. Butler",
        ])

    def test_a_quoted_comma_stays_in_the_title(self):
        result = self.import_csv('title,author\n"I, Robot",Isaac Asimov\n')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Added #1 [to-read] I, Robot by Isaac Asimov",
            "Imported 1 book, skipped 0.",
        ])

    def test_a_missing_file_is_an_error(self):
        self.shelf("add", "Dune", "Frank Herbert")

        result = self.shelf("import", "missing.csv")

        self.assert_rejected(result, "cannot read missing.csv: No such file or directory")

    def test_a_wrong_header_is_an_error(self):
        self.shelf("add", "Dune", "Frank Herbert")

        for content in ("", "author,title\nSusanna Clarke,Piranesi\n"):
            with self.subTest(content=content):
                result = self.import_csv(content)
                self.assert_rejected(result, "new.csv: the first line must be title,author")

    def test_a_bad_row_adds_nothing_even_after_good_rows(self):
        self.shelf("add", "Dune", "Frank Herbert")

        for row in ("Kindred", "Kindred,", ",Octavia E. Butler", "I, Robot,Isaac Asimov"):
            with self.subTest(row=row):
                result = self.import_csv(f"title,author\nPiranesi,Susanna Clarke\n{row}\n")
                self.assert_rejected(result, "new.csv: line 3: expected a title and an author")

    def test_a_book_already_on_the_shelf_is_skipped_and_keeps_its_status(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "reading")
        before = self.shelf_path.read_text(encoding="utf-8")

        result = self.import_csv("title,author\nDune,Frank Herbert\n")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Skipped #1 [reading] Dune by Frank Herbert (already on your shelf)",
            "Imported 0 books, skipped 1.",
        ])
        self.assertEqual(self.shelf_path.read_text(encoding="utf-8"), before)

    def test_a_repeat_within_the_file_is_skipped(self):
        result = self.import_csv(
            "title,author\nPiranesi,Susanna Clarke\nPiranesi,Susanna Clarke\n"
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Added #1 [to-read] Piranesi by Susanna Clarke",
            "Skipped #1 [to-read] Piranesi by Susanna Clarke (already on your shelf)",
            "Imported 1 book, skipped 1.",
        ])

    def test_only_an_exact_title_and_author_match_is_skipped(self):
        self.shelf("add", "Dune", "Frank Herbert")

        result = self.import_csv("title,author\nDUNE,Frank Herbert\nDune,Another Author\n")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Added #2 [to-read] DUNE by Frank Herbert",
            "Added #3 [to-read] Dune by Another Author",
            "Imported 2 books, skipped 0.",
        ])

    def test_a_second_import_of_the_same_file_adds_nothing(self):
        content = "title,author\nPiranesi,Susanna Clarke\nKindred,Octavia E. Butler\n"
        self.import_csv(content)
        before = self.shelf_path.read_text(encoding="utf-8")

        result = self.import_csv(content)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], "Imported 0 books, skipped 2.")
        self.assertEqual(self.shelf_path.read_text(encoding="utf-8"), before)
