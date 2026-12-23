"""Regression tests for Pali's standard-logging configuration helpers."""

import io
import logging
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr
from logging.handlers import RotatingFileHandler
from pathlib import Path
from threading import Barrier, Event
from unittest.mock import patch
from uuid import uuid4

from pali import cleanup_logging, getLogger, set_module_log_level, setup_logging
from pali.utils.logger import create_log_dir


class TestLogging(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.path = self.directory / "application.log"
        self.name = "pali_logging_test_" + uuid4().hex
        self.logger = getLogger(self.name)
        self.logger.setLevel(logging.ERROR)
        self.addCleanup(cleanup_logging, self.name)
        self.stderr = io.StringIO()

    def console_setup(self, level=logging.INFO, **kwargs):
        with redirect_stderr(self.stderr):
            setup_logging(log_level=level, name=self.name, console=True,
                          file=False, **kwargs)

    def add_external_handler(self, logger, stream=None):
        handler = logging.StreamHandler(stream or io.StringIO())
        logger.addHandler(handler)
        self.addCleanup(handler.close)
        self.addCleanup(logger.removeHandler, handler)
        return handler

    def test_append_and_reinitialize_with_ordinary_and_rotating_handlers(self):
        for settings in ({}, {"max_bytes": 1000, "backup_count": 1}):
            with self.subTest(settings=settings):
                self.path.write_text("existing\n")
                for message in ("first", "second"):
                    setup_logging(self.directory, self.path.name, name=self.name,
                                  log_format="%(message)s", **settings)
                    self.logger.info(message)
                    cleanup_logging(self.name)
                self.assertEqual(self.path.read_text(), "existing\nfirst\nsecond\n")

    def test_default_destination_and_format(self):
        with patch("pali.constants.LOG_DIR", self.directory):
            setup_logging(name=self.name)
            self.logger.warning("default fields")
        contents = (self.directory / "pali.log").read_text()
        self.assertRegex(contents, r"::WARNING::MainThread::test_logging\[\s*\d+\]::default fields")

    def test_root_file_open_failure_preserves_configuration_and_can_retry(self):
        root = logging.getLogger()
        self.addCleanup(cleanup_logging)
        previous = (root.level, root.propagate, list(root.handlers))
        with patch("logging.FileHandler", side_effect=PermissionError("open denied")):
            with self.assertRaisesRegex(PermissionError, "open denied"):
                setup_logging(self.directory, self.path.name, logging.DEBUG)
        self.assertEqual((root.level, root.propagate, root.handlers), previous)
        setup_logging(self.directory, self.path.name, logging.DEBUG)
        self.assertEqual(root.level, logging.DEBUG)
        self.assertEqual(len(root.handlers), len(previous[2]) + 1)

    def test_failed_combined_setup_closes_prepared_console_and_preserves_named_state(self):
        external = self.add_external_handler(self.logger)
        console = logging.StreamHandler(self.stderr)
        self.addCleanup(console.close)
        with patch("logging.StreamHandler", return_value=console), \
                patch("logging.FileHandler", side_effect=PermissionError), \
                patch.object(console, "close", wraps=console.close) as close:
            with self.assertRaises(PermissionError):
                setup_logging(self.directory, self.path.name, name=self.name, console=True)
            close.assert_called_once_with()
        self.assertEqual(self.logger.handlers, [external])
        self.assertEqual(self.logger.level, logging.ERROR)
        self.assertTrue(self.logger.propagate)
        self.console_setup()
        self.assertEqual(len(self.logger.handlers), 2)

    def test_attachment_failure_rolls_back(self):
        external = self.add_external_handler(self.logger)
        add_handler = self.logger.addHandler

        def fail_after_attachment(handler):
            add_handler(handler)
            raise RuntimeError("attachment failed")

        with patch.object(self.logger, "addHandler", side_effect=fail_after_attachment):
            with self.assertRaisesRegex(RuntimeError, "attachment failed"):
                self.console_setup()
        self.assertEqual(self.logger.handlers, [external])
        self.assertEqual(self.logger.level, logging.ERROR)
        self.assertTrue(self.logger.propagate)

    def test_concurrent_setup_and_first_configuration_wins(self):
        barrier = Barrier(8)

        def configure():
            barrier.wait(timeout=10)
            setup_logging(self.directory, self.path.name, "INFO", name=self.name,
                          log_format="%(message)s")

        with ThreadPoolExecutor(max_workers=8) as pool:
            for result in [pool.submit(configure) for _ in range(8)]:
                result.result(timeout=10)
        handler, = self.logger.handlers
        stream = handler.stream
        setup_logging(self.directory, "ignored.log", "CRITICAL", name=self.name)
        self.assertEqual(self.logger.handlers, [handler])
        self.assertIs(handler.stream, stream)
        self.assertEqual(self.logger.level, logging.INFO)
        self.assertFalse((self.directory / "ignored.log").exists())
        self.logger.info("exactly once")
        self.assertEqual(self.path.read_text().splitlines(), ["exactly once"])

    def test_cleanup_waits_for_in_progress_setup(self):
        opening = Event()
        finish_opening = Event()
        cleaning = Event()
        file_handler = logging.FileHandler

        def slow_open(*args, **kwargs):
            opening.set()
            if not finish_opening.wait(timeout=10):
                raise TimeoutError("file open was not released")
            return file_handler(*args, **kwargs)

        def clean():
            cleaning.set()
            cleanup_logging(self.name)

        with patch("logging.FileHandler", side_effect=slow_open):
            with ThreadPoolExecutor(max_workers=2) as pool:
                setup = pool.submit(setup_logging, self.directory, self.path.name,
                                    name=self.name)
                try:
                    self.assertTrue(opening.wait(timeout=10))
                    cleanup = pool.submit(clean)
                    self.assertTrue(cleaning.wait(timeout=10))
                finally:
                    finish_opening.set()
                setup.result(timeout=10)
                cleanup.result(timeout=10)
        self.assertEqual(self.logger.handlers, [])
        self.assertEqual(self.logger.level, logging.ERROR)
        self.assertTrue(self.logger.propagate)
        self.console_setup()
        self.assertEqual(len(self.logger.handlers), 1)

    def test_standard_and_custom_levels(self):
        names = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "NOTSET", "WARN", "FATAL")
        pairs = [(name, getattr(logging, name)) for name in names]
        inputs = pairs + [(number, number) for _, number in pairs] + [(17, 17)]
        # Restore the registry exactly; registering a new name changes both maps.
        with patch.dict(logging._nameToLevel), patch.dict(logging._levelToName):
            logging.addLevelName(17, "PALI_TEST_DETAIL")
            for value, expected in inputs + [("PALI_TEST_DETAIL", 17)]:
                with self.subTest(level=value):
                    self.console_setup(value)
                    self.assertEqual(self.logger.level, expected)
                    set_module_log_level(self.name, "CRITICAL")
                    set_module_log_level(self.name, log_level=value)
                    self.assertEqual(self.logger.level, expected)
                    cleanup_logging(self.name)

    def test_invalid_levels_rejected_including_under_optimization(self):
        for value, error in (("debug", ValueError), (object(), TypeError), (None, TypeError)):
            with self.subTest(level=value):
                with self.assertRaises(error):
                    self.console_setup(value)
                with self.assertRaises(error):
                    set_module_log_level(self.name, value)
        self.assertEqual(self.logger.level, logging.ERROR)
        self.assertEqual(self.logger.handlers, [])
        script = """
from pali import set_module_log_level, setup_logging

for configure in (
    lambda: set_module_log_level("optimized", "not a level"),
    lambda: setup_logging(log_level="not a level", console=True, file=False),
):
    try:
        configure()
    except ValueError:
        continue
    raise SystemExit("invalid level was accepted")
"""
        subprocess.run([sys.executable, "-OB", "-c", script], check=True)

    def test_named_hierarchy_and_independent_cleanup(self):
        root = logging.getLogger()
        root_level, root_handlers = root.level, list(root.handlers)
        sibling_name = self.name + "_other"
        sibling = getLogger(sibling_name)
        self.addCleanup(cleanup_logging, sibling_name)
        self.addCleanup(cleanup_logging)
        child = getLogger(self.name + ".child")
        self.assertIs(child, logging.getLogger(child.name))
        external = self.add_external_handler(self.logger)
        self.console_setup("DEBUG", log_format="%(message)s")
        root_output = io.StringIO()
        with redirect_stderr(root_output):
            setup_logging(name=sibling_name, console=True, file=False)
            self.assertEqual((root.level, root.handlers), (root_level, root_handlers))
            setup_logging(log_level="INFO", console=True, file=False)
        self.assertEqual(sibling.level, logging.INFO)
        self.assertEqual(child.getEffectiveLevel(), logging.DEBUG)
        child.info("named only")
        self.assertEqual(self.stderr.getvalue(), "named only\n")
        self.assertEqual(external.stream.getvalue(), "named only\n")
        self.assertEqual(root_output.getvalue(), "")
        cleanup_logging()
        self.assertEqual((root.level, root.handlers), (root_level, root_handlers))
        self.assertEqual(len(sibling.handlers), 1)
        cleanup_logging(self.name)
        self.assertEqual(self.logger.handlers, [external])
        self.assertEqual(self.logger.level, logging.ERROR)
        self.assertTrue(self.logger.propagate)
        self.assertEqual(len(sibling.handlers), 1)

    def test_console_only_ignores_paths_and_combined_format_matches(self):
        unused = self.directory / "unused"
        with patch("pali.utils.logger.create_log_dir") as mkdir, \
                patch("logging.FileHandler") as file_handler:
            self.console_setup(log_dir=unused)
            self.logger.info("stderr only")
            mkdir.assert_not_called()
            file_handler.assert_not_called()
        self.assertFalse(unused.exists())
        self.assertIn("stderr only", self.stderr.getvalue())
        cleanup_logging(self.name)
        for rotation in ({}, {"max_bytes": 1000, "backup_count": 1}):
            with self.subTest(rotation=rotation), redirect_stderr(io.StringIO()) as output:
                self.path.write_text("")
                setup_logging(self.directory, self.path.name, name=self.name, console=True,
                              log_format="%(asctime)s %(name)s %(message)s",
                              date_format="%Y-%m-%d %H:%M:%S", **rotation)
                self.logger.info("matching")
                cleanup_logging(self.name)
                self.assertEqual(self.path.read_text(), output.getvalue())
                self.assertRegex(output.getvalue(), r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d .* matching\n$")

    def test_invalid_destination_rotation_and_format_do_not_change_state(self):
        configurations = [
            (ValueError, {"file": False}),
            (ValueError, {"max_bytes": -1}),
            (ValueError, {"backup_count": -1}),
            (ValueError, {"max_bytes": 1}),
            (ValueError, {"backup_count": 1}),
            (ValueError, {"max_bytes": 1, "backup_count": 1, "console": True, "file": False}),
            (TypeError, {"max_bytes": 0.5}),
            (TypeError, {"backup_count": True}),
            (ValueError, {"log_format": "{message}"}),
            (TypeError, {"date_format": 123}),
        ]
        external = self.add_external_handler(self.logger)
        for error, options in configurations:
            with self.subTest(options=options):
                with self.assertRaises(error):
                    setup_logging(self.directory, self.path.name, name=self.name, **options)
                self.assertEqual(self.logger.handlers, [external])
                self.assertEqual(self.logger.level, logging.ERROR)
                self.assertTrue(self.logger.propagate)
                self.assertFalse(self.path.exists())

    def test_rotation_retains_order_and_closes_file(self):
        setup_logging(self.directory, self.path.name, name=self.name, max_bytes=10,
                      backup_count=2, log_format="%(message)s")
        handler, = self.logger.handlers
        self.assertIsInstance(handler, RotatingFileHandler)
        stream = handler.stream
        for index in range(5):
            self.logger.info("line %d", index)
        cleanup_logging(self.name)
        self.assertTrue(stream.closed)
        self.assertEqual(self.logger.handlers, [])
        self.assertEqual(sorted(path.name for path in self.directory.iterdir()),
                         [self.path.name, self.path.name + ".1", self.path.name + ".2"])
        for suffix, record in (("", 4), (".1", 3), (".2", 2)):
            self.assertEqual(Path(str(self.path) + suffix).read_text(), f"line {record}\n")

    def test_cleanup_flushes_and_preserves_deliberate_external_edits(self):
        external = self.add_external_handler(self.logger)
        self.console_setup()
        _, console = self.logger.handlers
        cleanup_logging(self.name + "_unconfigured")
        self.logger.setLevel(logging.CRITICAL)
        self.logger.propagate = True
        with patch.object(console, "flush", wraps=console.flush) as flush, \
                patch.object(console, "close", wraps=console.close) as close, \
                patch.object(external, "close") as external_close:
            cleanup_logging(self.name)
            cleanup_logging(self.name)
            flush.assert_called_once_with()
            close.assert_called_once_with()
            external_close.assert_not_called()
        self.assertEqual(self.logger.level, logging.CRITICAL)
        self.assertTrue(self.logger.propagate)
        self.assertEqual(self.logger.handlers, [external])
        self.console_setup()
        self.assertEqual(len(self.logger.handlers), 2)

    def test_module_levels_follow_standard_propagation(self):
        root = logging.getLogger()
        self.addCleanup(root.setLevel, root.level)
        external = self.add_external_handler(root)
        external.setLevel(logging.WARNING)
        self.addCleanup(cleanup_logging)
        child = getLogger(self.name + ".third_party")
        sibling = getLogger(self.name + ".sibling")
        # Let the two children inherit from root unless explicitly overridden.
        self.logger.setLevel(logging.NOTSET)
        with redirect_stderr(self.stderr):
            setup_logging(console=True, file=False, log_format="%(message)s")
        set_module_log_level(child.name, "DEBUG")
        child.debug("admitted")
        sibling.debug("sibling hidden")
        set_module_log_level(child.name, logging.NOTSET)
        child.debug("inherited INFO")
        self.assertEqual(child.getEffectiveLevel(), logging.INFO)
        root.setLevel(logging.DEBUG)
        set_module_log_level(child.name, logging.WARNING)
        child.debug("child hidden")
        sibling.debug("sibling admitted")
        self.assertEqual(self.stderr.getvalue().splitlines(), ["admitted", "sibling admitted"])
        self.assertEqual(external.level, logging.WARNING)
        self.assertEqual(external.stream.getvalue(), "")

    def test_directory_creation_existing_nested_and_concurrent(self):
        directory = self.directory / "a" / "b"
        barrier = Barrier(4)

        def create():
            barrier.wait(timeout=10)
            create_log_dir(directory)

        with ThreadPoolExecutor(max_workers=4) as pool:
            for result in [pool.submit(create) for _ in range(4)]:
                result.result(timeout=10)
        self.assertTrue(directory.is_dir())
        setup_logging(self.directory, "a/b/c/output.log", name=self.name)
        self.assertTrue((directory / "c" / "output.log").is_file())

    def test_directory_failure_preserves_state_and_allows_retry(self):
        self.path.touch()
        with self.assertRaises(FileExistsError):
            setup_logging(self.path, "output.log", name=self.name)
        with patch("os.makedirs", side_effect=PermissionError("mkdir denied")) as mkdir:
            with self.assertRaisesRegex(PermissionError, "mkdir denied"):
                setup_logging(self.directory, "output.log", name=self.name)
            mkdir.assert_called_once_with(str(self.directory), exist_ok=True)
        self.assertEqual(self.logger.handlers, [])
        self.assertTrue(self.logger.propagate)
        self.assertEqual(self.logger.level, logging.ERROR)
        setup_logging(self.directory, "output.log", name=self.name)
        self.assertTrue((self.directory / "output.log").exists())
