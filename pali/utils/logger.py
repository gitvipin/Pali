"""Convenience configuration for standard Python loggers."""

import logging
import os
from contextlib import ExitStack
from logging.handlers import RotatingFileHandler
from threading import Lock
from typing import NamedTuple

import pali.constants as constants


class _Configuration(NamedTuple):
    handlers: list
    previous_level: int
    configured_level: int
    restore_propagation: bool


_configurations = {}
_configuration_lock = Lock()


def create_log_dir(log_dir):
    """Create a log directory and its parents if needed."""
    os.makedirs(log_dir, exist_ok=True)


def set_module_log_level(module_name, log_level):
    """Set a logger's level using Python's standard level validation."""
    with _configuration_lock:
        logging.getLogger(module_name).setLevel(log_level)


def setup_logging(log_dir=None, log_file=None, log_level=logging.INFO, *,
                  name=None, console=False, file=True, max_bytes=0,
                  backup_count=0, log_format=None, date_format=None):
    """Configure root or a named logger once, until explicitly cleaned up."""
    with _configuration_lock:
        logger = logging.getLogger(name)
        if logger in _configurations:
            return

        # Use the same validation as Logger.setLevel without changing a logger.
        level = logging._checkLevel(log_level)
        if not (console or file):
            raise ValueError("Enable console logging, file logging, or both")
        for argument, value in (("max_bytes", max_bytes),
                                ("backup_count", backup_count)):
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{argument} must be an integer")
            if value < 0:
                raise ValueError(f"{argument} must be nonnegative")
        if (max_bytes or backup_count) and not file:
            raise ValueError("Rotation requires file logging")
        if bool(max_bytes) != bool(backup_count):
            raise ValueError("Rotation requires positive max_bytes and backup_count")
        for argument, value in (("log_format", log_format),
                                ("date_format", date_format)):
            if value is not None and not isinstance(value, str):
                raise TypeError(f"{argument} must be a string or None")
        formatter = logging.Formatter(
            constants.LOG_FORMAT if log_format is None else log_format,
            datefmt=date_format,
        )

        handlers = []
        with ExitStack() as rollback:
            if console:
                handler = logging.StreamHandler()
                rollback.callback(handler.close)
                handlers.append(handler)
            if file:
                path = os.path.join(log_dir or constants.LOG_DIR,
                                    log_file or constants.LOG_FILE)
                create_log_dir(os.path.dirname(path) or os.curdir)
                if max_bytes:
                    handler = RotatingFileHandler(
                        path, mode="a", maxBytes=max_bytes, backupCount=backup_count,
                    )
                else:
                    handler = logging.FileHandler(path, mode="a")
                rollback.callback(handler.close)
                handlers.append(handler)
            for handler in handlers:
                handler.setFormatter(formatter)

            previous_level = logger.level
            previous_propagation = logger.propagate
            named = logger is not logging.getLogger()
            for handler in handlers:
                rollback.callback(logger.removeHandler, handler)
                logger.addHandler(handler)
            rollback.callback(setattr, logger, "propagate", previous_propagation)
            rollback.callback(logger.setLevel, previous_level)
            logger.setLevel(level)
            if named:
                logger.propagate = False
            _configurations[logger] = _Configuration(
                handlers, previous_level, level, named and previous_propagation,
            )
            rollback.pop_all()


def cleanup_logging(name=None):
    """Release only Pali's handlers and restore its unchanged settings."""
    with _configuration_lock:
        logger = logging.getLogger(name)
        configuration = _configurations.pop(logger, None)
        if configuration is None:
            return

        with ExitStack() as release:
            for handler in configuration.handlers:
                release.callback(handler.close)
                release.callback(handler.flush)
                logger.removeHandler(handler)
            if (logger.level == configuration.configured_level
                    and logger.level != configuration.previous_level):
                logger.setLevel(configuration.previous_level)
            if configuration.restore_propagation and not logger.propagate:
                logger.propagate = True


def getLogger(module_name):
    """Return the standard Python logger for the given name."""
    return logging.getLogger(module_name)
