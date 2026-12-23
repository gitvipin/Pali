"""Regression and acceptance tests for ConfigManager's public behavior."""

import configparser
import subprocess
import sys
import tempfile
import unittest
from importlib import import_module
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from pali import ConfigManager, Parameter, constants, params

config = import_module("pali.config.config")


class RequiredFileRegressionTests(unittest.TestCase):
    def test_legacy_constructor_observes_corrected_behavior(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "app.ini"
            path.write_text("[production]\nsize = 7\n[fallback]\n", encoding="ascii")
            registry = {"size": Parameter("size", 0, int, [11, 22], True)}
            cfg = ConfigManager(path, registry)
            with self.subTest(defect="eager fallback"):
                self.assertEqual(cfg.get_param("size", section="production"), 7)
                self.assertEqual(cfg.get_param("size", section="fallback"), 11)
            with self.subTest(defect="DEFAULT switching"):
                cfg.set_section("production")
                cfg.set_section("DEFAULT")
                self.assertEqual(cfg.section, "DEFAULT")
            with self.subTest(defect="empty registry"):
                with patch.object(params, "PARAMS", registry):
                    independent = ConfigManager(path, {})
                    self.assertIsNone(independent.get_param("size", section="fallback"))
            with self.subTest(defect="read return"):
                self.assertEqual(cfg.read(), [str(path)])


class ParameterLookupTests(unittest.TestCase):
    def test_configured_values_do_not_consume_variants(self):
        parameter = Parameter("size", 0, int, [11, 22, 33], True)
        cfg = ConfigManager(required=False, param_vals={"size": parameter})
        cfg.read_string("[DEFAULT]\nsize = 7\n[inherits]\n[override]\nsize = 8")
        self.assertEqual(cfg.get_param("size"), 7)
        self.assertEqual(cfg.get_param("size", section="inherits"), 7)
        self.assertEqual(cfg.get_param("size", section="override"), 8)

        del cfg["DEFAULT"]["size"]
        for expected in (11, 22, 33, 11):
            self.assertEqual(cfg.get_param("size", 999, section="inherits"), expected)
            self.assertEqual(cfg.get_param("size", section="override"), 8)

    def test_static_fallback_and_empty_variants(self):
        cfg = ConfigManager(required=False, param_vals={
            "static": Parameter("static", "registered", str, ["unused"], False),
            "empty": Parameter("empty", "registered", str, [], True),
        })
        cfg.read_dict({"DEFAULT": {"empty": "configured"}})
        self.assertEqual(cfg.get_param("static"), "registered")
        self.assertEqual(cfg.get_param("empty"), "configured")
        del cfg["DEFAULT"]["empty"]
        with self.assertRaises(StopIteration):
            cfg.get_param("empty")

    def test_typed_and_falsey_values(self):
        for kind, fallback, raw, expected in (
            (int, 1, "0", 0),
            (float, 1.0, "2.5", 2.5),
            (bool, True, "false", False),
            (str, "fallback", "", ""),
        ):
            with self.subTest(kind=kind):
                cfg = ConfigManager(required=False, param_vals={
                    "value": Parameter("value", fallback, kind, [], True),
                })
                cfg.read_dict({"DEFAULT": {"value": raw}})
                actual = cfg.get_param("value")
                self.assertIs(type(actual), kind)
                self.assertEqual(actual, expected)

    def test_invalid_configured_types_raise_without_using_fallback(self):
        for kind, fallback, getter in (
            (int, 1, "getint"), (float, 1.0, "getfloat"), (bool, True, "getboolean"),
        ):
            with self.subTest(kind=kind):
                cfg = ConfigManager(required=False, param_vals={
                    "value": Parameter("value", fallback, kind, [], True),
                })
                cfg.read_dict({"DEFAULT": {"value": "invalid"}})
                with self.assertRaises(ValueError):
                    cfg.get_param("value")
                with self.assertRaises(ValueError):
                    getattr(cfg, getter)("DEFAULT", "value")

    def test_unregistered_options_keep_standard_lookup_and_call_fallback(self):
        cfg = ConfigManager(required=False, param_vals={})
        cfg.read_string("[DEFAULT]\nvalue = 42\n[production]\n")
        self.assertEqual(cfg.get_param("value", 0, "production"), "42")
        self.assertEqual(cfg.get_param("absent", 0, "production"), 0)
        self.assertIsNone(cfg.get_param("absent"))
        with self.assertRaises(KeyError):
            cfg.get_param("value", section="missing")


class SectionTests(unittest.TestCase):
    def test_switching_and_inheritance(self):
        cfg = ConfigManager(required=False, param_vals={})
        self.assertEqual(cfg.section, "DEFAULT")
        self.assertIn("DEFAULT", cfg)
        self.assertNotIn("DEFAULT", cfg.sections())
        cfg.add_section("production")
        cfg.set_section("production")
        cfg.set_section("DEFAULT")  # No defaults have been declared.
        cfg.read_dict({
            "DEFAULT": {"shared": "default", "mode": "baseline"},
            "production": {"mode": "live"},
            "staging": {"mode": "test"},
        })
        for section, mode in (
            ("production", "live"), ("staging", "test"), ("staging", "test"),
            ("DEFAULT", "baseline"), ("production", "live"),
        ):
            with self.subTest(section=section):
                cfg.set_section(section)
                self.assertEqual(cfg.get_param("mode"), mode)
                self.assertEqual(cfg.get_param("shared"), "default")
                self.assertEqual(cfg.get_param("mode", section="staging"), "test")
                self.assertEqual(cfg.section, section)
        with self.assertRaises(configparser.NoSectionError):
            cfg.set_section("missing")
        self.assertEqual(cfg.section, "production")


class RegistryTests(unittest.TestCase):
    def test_global_and_independent_registries(self):
        with patch.object(params, "PARAMS", {}), patch.object(config, "CFG_MGR", None):
            default = ConfigManager(required=False)
            explicit_none = ConfigManager(required=False, param_vals=None)
            first_registry, second_registry = {}, {}
            first = ConfigManager(required=False, param_vals=first_registry)
            second = ConfigManager(required=False, param_vals=second_registry)

            params.add_param("count", 5, int)
            self.assertEqual(default.get_param("count"), 5)
            self.assertEqual(explicit_none.get_param("count"), 5)
            self.assertIsNone(first.get_param("count"))
            self.assertIsNone(second.get_param("count"))

            first_registry["count"] = Parameter("count", 9, int)
            shared = ConfigManager(required=False, param_vals=first_registry)
            self.assertEqual(first.get_param("count"), 9)
            self.assertEqual(shared.get_param("count"), 9)
            self.assertIsNone(second.get_param("count"))
            first_registry["count"] = Parameter("count", 10, int)
            self.assertEqual(shared.get_param("count"), 10)
            self.assertEqual(default.get_param("count"), 5)

            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "app.ini"
                path.write_text("[DEFAULT]\n", encoding="ascii")
                singleton = config.get_config_manager(path)
                self.assertEqual(config.get_param("count"), 5)
                config.set_param("count", "12")
                self.assertEqual(config.get_param("count"), 12)
                self.assertEqual(params.get_param("count"), 5)
                self.assertIs(config.get_config_manager("ignored.ini"), singleton)

    def test_disabled_registry_support_ignores_global_and_supplied_values(self):
        registry = {"count": Parameter("count", 1, int)}
        with patch.object(constants, "CONFIG_USE_PARAMS", False), patch.object(
            params, "PARAMS", registry
        ):
            for supplied in (None, registry):
                with self.subTest(supplied=supplied):
                    cfg = ConfigManager(required=False, param_vals=supplied)
                    self.assertEqual(cfg.get_param("count", "fallback"), "fallback")
                    cfg.read_dict({"DEFAULT": {"count": 8}})
                    self.assertEqual(cfg.get_param("count"), "8")


class InitializationTests(unittest.TestCase):
    def test_default_required_optional_and_positional_registry(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "app.ini"
            original = b"[DEFAULT]\ncount = 6\n"
            path.write_bytes(original)
            with patch.object(constants, "CONFIG_FILE_PATH", path):
                self.assertEqual(ConfigManager().getint("DEFAULT", "count"), 6)
                self.assertEqual(ConfigManager(None).getint("DEFAULT", "count"), 6)
            registry = {"count": Parameter("count", 1, int)}
            self.assertEqual(ConfigManager(path, registry).get_param("count"), 6)
            self.assertEqual(ConfigManager(path, required=False).getint("DEFAULT", "count"), 6)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_missing_required_and_optional_files_do_not_create_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory) / "missing"
            path = parent / "app.ini"
            with self.assertRaises(FileNotFoundError):
                ConfigManager(path)
            with patch.object(constants, "CONFIG_FILE_PATH", path):
                with self.assertRaises(FileNotFoundError):
                    ConfigManager()
                self.assertEqual(ConfigManager(required=False).sections(), [])
            cfg = ConfigManager(path, required=False)
            self.assertEqual(cfg.sections(), [])
            self.assertEqual(cfg.read(), [])
            self.assertFalse(parent.exists())
            path = Path(directory) / "missing.ini"
            ConfigManager(path, required=False)
            self.assertFalse(path.exists())

    def test_open_failures_and_parse_errors_are_distinct(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "app.ini"
            path.write_text("option = no section\n", encoding="ascii")
            for required in (True, False):
                with self.subTest(required=required):
                    with self.assertRaises(configparser.MissingSectionHeaderError):
                        ConfigManager(path, required=required)
                    with patch("builtins.open", side_effect=PermissionError("denied")):
                        with self.assertRaises(PermissionError):
                            ConfigManager(path, required=required)
            cfg = ConfigManager(required=False)
            with self.assertRaises(configparser.MissingSectionHeaderError):
                cfg.read(path)
            with patch("builtins.open", side_effect=PermissionError("denied")):
                self.assertEqual(cfg.read(path), [])

    def test_validation_under_optimized_python(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, "-B", "-O", "-c", """
from configparser import NoSectionError
import sys
from pali import ConfigManager

try:
    ConfigManager(sys.argv[1])
except FileNotFoundError:
    pass
else:
    raise RuntimeError("required missing file accepted")

cfg = ConfigManager(required=False)
cfg.add_section("production")
cfg.set_section("production")
try:
    cfg.set_section("missing")
except NoSectionError:
    if cfg.section != "production":
        raise RuntimeError("active section changed on failure")
else:
    raise RuntimeError("invalid section accepted")
""", str(Path(directory) / "missing.ini")],
                cwd=Path(__file__).resolve().parents[2],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class LoadingAndSerializationTests(unittest.TestCase):
    def test_read_matches_configparser_and_preserves_constructor_path(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            first, second = directory / "first.ini", directory / "second.ini"
            missing = directory / "missing.ini"
            first.write_text("[app]\nlabel = initial\nretained = yes\n", encoding="ascii")
            second.write_text("[app]\nlabel = café\n", encoding="utf-8")
            cfg = ConfigManager(first)
            standard = configparser.ConfigParser()
            filenames = [first, missing, second]
            self.assertEqual(
                cfg.read(filenames=filenames, encoding="utf-8"),
                standard.read(filenames, encoding="utf-8"),
            )
            self.assertEqual(dict(cfg["app"]), dict(standard["app"]))
            self.assertEqual(cfg.get("app", "label"), "café")
            self.assertEqual(cfg.read([]), [])
            self.assertEqual(cfg.read(config_path=second, encoding="utf-8"), [str(second)])
            with self.assertRaises(TypeError):
                cfg.read(first, config_path=second)

            first.write_text("[app]\nlabel = updated\n", encoding="ascii")
            self.assertEqual(cfg.read(), standard.read(first))
            self.assertEqual(dict(cfg["app"]), dict(standard["app"]))
            self.assertTrue(cfg.getboolean("app", "retained"))

    def test_application_workflow_without_filesystem_access(self):
        with patch("builtins.open", side_effect=AssertionError("unexpected file access")):
            cfg = ConfigManager(required=False, param_vals={})
            self.assertEqual(cfg.read(), [])
            cfg.read_dict({
                "DEFAULT": {"attempts": 2},
                "preferences": {"confirm_discard": True, "autosave": True},
                "logging": {"verbose": False},
            })
            self.assertTrue(cfg.getboolean("preferences", "confirm_discard"))
            self.assertFalse(cfg.getboolean("logging", "verbose"))
            cfg.read_string("[preferences]\nconfirm_discard = false\n")
            cfg.read_file(StringIO("[logging]\nverbose = true\n"))
            self.assertFalse(cfg.getboolean("preferences", "confirm_discard"))
            self.assertTrue(cfg.getboolean("preferences", "autosave"))
            self.assertTrue(cfg.getboolean("logging", "verbose"))
            self.assertEqual(cfg.getint("preferences", "attempts"), 2)

            output = StringIO()
            cfg.write(output)
            restored = ConfigManager(None, {}, required=False)
            self.assertEqual(restored.sections(), [])
            restored.read_string(output.getvalue())
            self.assertEqual(restored.defaults(), cfg.defaults())
            self.assertEqual(restored.sections(), cfg.sections())
            for section in cfg.sections():
                self.assertEqual(dict(restored[section]), dict(cfg[section]))
            self.assertFalse(restored.getboolean("preferences", "confirm_discard"))
            self.assertTrue(restored.getboolean("logging", "verbose"))
            self.assertEqual(restored.getint("logging", "attempts"), 2)
            restored.read_dict({"logging": {"verbose": False}})
            self.assertTrue(cfg.getboolean("logging", "verbose"))
