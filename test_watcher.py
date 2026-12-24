import unittest
import tempfile
import shutil
from pathlib import Path

import watcher


class TestWatcher(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.inbox = self.tmp / "Входящие"
        self.inbox.mkdir()

        self.orig_base = watcher.BASE_DIR
        self.orig_report = watcher.REPORT_PATH
        self.orig_state = watcher.STATE_PATH

        watcher.BASE_DIR = self.tmp
        watcher.REPORT_PATH = self.tmp / "Отчёт.txt"
        watcher.STATE_PATH = self.tmp / "state.json"

    def tearDown(self):
        watcher.BASE_DIR = self.orig_base
        watcher.REPORT_PATH = self.orig_report
        watcher.STATE_PATH = self.orig_state
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_first_run(self):
        (self.inbox / "a.txt").write_text("x", encoding="utf-8")
        code = watcher.main("Входящие")
        self.assertEqual(code, 0)
        report = watcher.REPORT_PATH.read_text(encoding="utf-8")
        self.assertIn("Первая проверка. Файлов в папке: 1.", report)

    def test_new_and_removed(self):
        (self.inbox / "old.txt").write_text("x", encoding="utf-8")
        watcher.main("Входящие")
        (self.inbox / "old.txt").unlink()
        (self.inbox / "new.txt").write_text("y", encoding="utf-8")
        watcher.main("Входящие")
        report = watcher.REPORT_PATH.read_text(encoding="utf-8")
        self.assertIn("Появились: new.txt", report)
        self.assertIn("Исчезли: old.txt", report)

    def test_missing_folder(self):
        code = watcher.main("Нет такой папки")
        self.assertEqual(code, 3)
        report = watcher.REPORT_PATH.read_text(encoding="utf-8")
        self.assertIn("Папка не найдена", report)

    def test_hidden_ignored(self):
        (self.inbox / ".hidden").write_text("x", encoding="utf-8")
        (self.inbox / "visible.txt").write_text("x", encoding="utf-8")
        watcher.main("Входящие")
        report = watcher.REPORT_PATH.read_text(encoding="utf-8")
        self.assertIn("Файлов в папке: 1.", report)

    def test_no_changes(self):
        (self.inbox / "a.txt").write_text("x", encoding="utf-8")
        watcher.main("Входящие")
        watcher.main("Входящие")
        report = watcher.REPORT_PATH.read_text(encoding="utf-8")
        self.assertIn("Ничего не изменилось.", report)


if __name__ == "__main__":
    unittest.main()