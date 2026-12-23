'''
Config module allows to use Python's in-built configparser
for consuming standard configurations for projects. 

Configurations are defined in an .ini file based format.
'''

import configparser
import threading

from pali import constants as constants
from pali.utils.logger import getLogger
from pali.config import params


CFG_MGR = None
CFG_MGR_LOCK = threading.Lock()

log = getLogger(__name__)


class ConfigManager(configparser.ConfigParser):

    def __init__(self, config_file_path=None, param_vals=None, *, required=True):
        """Load a required or optional INI file, or start in memory.

        With no path, required mode uses the system default; optional mode
        does not open a file. Only a missing file is ignored in optional mode.
        """
        super(ConfigManager, self).__init__()

        if config_file_path is None and required:
            config_file_path = constants.CONFIG_FILE_PATH
        self.config_file_path = config_file_path

        self._section = constants.CONFIG_DEFAULT_SECTION

        self.params = {}
        if constants.CONFIG_USE_PARAMS:
            self.params = params.PARAMS if param_vals is None else param_vals

        setattr(self, "optionxform", str)   # Read in case sensitive manner

        if self.config_file_path is not None:
            try:
                config_file = open(self.config_file_path)
            except FileNotFoundError:
                if required:
                    raise
            else:
                with config_file:
                    self.read_file(config_file)

    def read(self, filenames=None, *, encoding=None, config_path=None):
        """Merge files and return the names successfully read.

        With no filenames, read the constructor path, or return [] for an
        in-memory manager. config_path is the legacy name for filenames.
        """
        if config_path is not None:
            if filenames is not None:
                raise TypeError("Specify either filenames or config_path, not both")
            filenames = config_path
        if filenames is None:
            filenames = self.config_file_path
        if filenames is None:
            return []
        return super().read(filenames, encoding=encoding)

    def set_section(self, section):
        """
        Changes the current section.
        """
        if section not in self:
            raise configparser.NoSectionError(section)
        self._section = section

    @property
    def section(self):
        """
        Returns current default section.
        """
        return self._section

    def get_type_mapping(self, val_type):
        if val_type == int:
            return 'getint'
        elif val_type == float:
            return 'getfloat'
        elif val_type == bool:
            return 'getboolean'
        elif val_type == str:
            return 'get'    # default is str

    def get_param(self, param, val=None, section=None):
        _section = section or self.section

        if param not in self.params:
            return self[_section].get(param, val)

        param_obj = self.params[param]
        config_section = self[_section]
        getter = getattr(config_section, self.get_type_mapping(param_obj.val_type))
        if param in config_section:
            return getter(param)
        return param_obj.get_val()

    def set_param(self, param, val, section=None):
        _section = section or self.section
        self[_section][param] = val


def get_config_manager(config_file_path=None):
    """
    Returns Singleton instance of Configuration Manager. 

    Ensures that there are no other instance of configurations
    in the system.
    """
    global CFG_MGR
    if CFG_MGR is None:
        with CFG_MGR_LOCK:
            CFG_MGR = CFG_MGR or ConfigManager(config_file_path)
    return CFG_MGR


def get_param(param , default_val=None, section=None):
    """
    Returns provided or stored value for the param or None if it is not
    set yet.
    """
    return get_config_manager().get_param(param, default_val, section)


def set_param(param, val=None, section=None):
    """
    Sets param and it's value for later use.
    """
    get_config_manager().set_param(param, val, section)
