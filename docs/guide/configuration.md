# Configuration Guide

Pali provides a configuration management system that reads configuration from `.ini` files and uses registered parameters as typed fallbacks.

## Overview

The configuration system uses Python's `configparser` to load configuration from `.ini` files. It supports:

- Multiple configuration sections
- Parameter value type checking
- Configuration overrides
- Default values

## Basic Setup

### Step 1: Create a Configuration File

Create a `.ini` file with your configuration. Example: `config/pali.cfg`

```ini
[DEFAULT]
log_level = INFO
max_threads = 4

[DATABASE]
host = localhost
port = 5432
database = myapp

[API]
timeout = 30
retries = 3
base_url = https://api.example.com
```

### Step 2: Load Configuration

```python
from pali import ConfigManager

# Load configuration
cfg = ConfigManager(config_file_path='config/pali.cfg')

# Get values from sections
db_host = cfg.get('DATABASE', 'host')
api_timeout = cfg.get('API', 'timeout')
```

## ConfigManager API

### Creating a ConfigManager

```python
from pali import ConfigManager, get_config_manager

cfg = ConfigManager('config/pali.cfg')  # Independent parser
shared_cfg = get_config_manager('config/pali.cfg')  # Process-wide convenience instance
```

Without a path, both use `/etc/pali/pali.cfg` by default. The first successful
`get_config_manager()` call fixes the singleton’s initial file; later calls
return the same object regardless of the path passed. The lock guards
initialization, not subsequent reads, writes, or section changes.

Direct instances accept a keyword-only `required` flag:

```python
required_cfg = ConfigManager()  # Requires /etc/pali/pali.cfg
optional_cfg = ConfigManager("config/pali.cfg", required=False)
memory_cfg = ConfigManager(required=False)  # No default file access
```

A missing required file raises `FileNotFoundError`; an optional path ignores
only a missing file. An unreadable file raises its I/O error (for example,
`PermissionError`), and malformed INI raises a `configparser.Error` subclass.
Initialization never creates or writes configuration files or directories.

### Reading Configuration

```python
from pali import ConfigManager

cfg = ConfigManager('config/pali.cfg')

# Get a value from a section
value = cfg.get('DATABASE', 'host')

# Get with type conversion
timeout = cfg.getint('API', 'timeout')

# List all options in a section
options = cfg.options('DATABASE')

# List all sections
sections = cfg.sections()

# Check if option exists
has_option = cfg.has_option('DATABASE', 'host')
```

### Working with Sections

```python
from pali import ConfigManager

cfg = ConfigManager('config/pali.cfg')
cfg.set_section('DATABASE')
host = cfg.get_param('host')  # Uses the active section
timeout = cfg.get_param('timeout', section='API')
log_level = cfg.get('DEFAULT', 'log_level')
```

`get(section, option)` always takes an explicit section. The active section
starts at `DEFAULT` and only affects `get_param()` and `set_param()`.
Call `set_section("DEFAULT")` to switch back. Invalid section names raise
`configparser.NoSectionError` without changing the active section. Explicit
section lookups do not change the active section. Option and section names
are case-sensitive. `[DEFAULT]` supplies inherited values unless a section
overrides them; `[COMMON]` is an ordinary section. As in ConfigParser,
`"DEFAULT" in cfg` is true even though `sections()` omits it.

`set_param()` changes the in-memory parser and expects a string value.

## Loading defaults, overrides, and serialized configuration

Load application defaults first with `read_dict()`, then merge user settings.
Later values override matching keys; untouched defaults remain available.

```python
from io import StringIO
from pali import ConfigManager

cfg = ConfigManager(required=False, param_vals={})
cfg.read_dict({
    "preferences": {"confirm_discard": True},
    "logging": {"verbose": False},
})
cfg.read_string("[preferences]\nconfirm_discard = false\n")
cfg.read_file(StringIO("[logging]\nverbose = true\n"))
assert cfg.getboolean("preferences", "confirm_discard") is False
assert cfg.getboolean("logging", "verbose") is True

output = StringIO()
cfg.write(output)
restored = ConfigManager(required=False, param_vals={})
restored.read_string(output.getvalue())
assert restored.getboolean("preferences", "confirm_discard") is False
```

`read(filenames, encoding="utf-8")` accepts a filename, a path-like object, or
an iterable of filenames. It returns the names successfully read and skips
files it cannot open, including missing files, as ConfigParser does.
`read()` without filenames uses the constructor path if set, or returns `[]`
for an in-memory manager. Repeated reads merge; deleting a key from a file
does not remove it from an existing parser. Use a fresh manager when you
need replacement rather than a merge.

Malformed INI raises a parsing exception; invalid typed values raise
`ValueError` when converted. `write()` serializes values and sections, not
original comments or formatting. Applications own secure file I/O, atomic
persistence, permissions, locking, validation beyond parsing and type
conversion, and recovery decisions.

## Configuration File Format

Configuration files use the standard `.ini` format:

```ini
# Comments start with #

[SECTION_NAME]
key1 = value1
key2 = value2

[ANOTHER_SECTION]
key3 = value3
```

### Common Sections

**[DEFAULT]** - Default values available to all sections

```ini
[DEFAULT]
debug = false
timeout = 30
```

**[DATABASE]** - Database configuration

```ini
[DATABASE]
host = localhost
port = 5432
name = myapp
user = admin
```

**[LOGGING]** - Application-defined settings (not loaded by Pali’s logging helper)

```ini
[LOGGING]
level = INFO
file = logs/app.log
format = %%(asctime)s - %%(name)s - %%(levelname)s - %%(message)s
```

**[API]** - API configuration

```ini
[API]
base_url = https://api.example.com
timeout = 30
retries = 3
```

## Type Conversion

Configuration values are stored as strings. Use type conversion methods.
This example assumes the supplied file defines the referenced sections and options.
Literal percent signs in INI values must be doubled for ConfigParser interpolation,
as in the logging format above:

```python
from pali import ConfigManager

cfg = ConfigManager('config/pali.cfg')

# String (default)
name = cfg.get('SERVICE', 'name')

# Integer
port = cfg.getint('SERVICE', 'port')

# Float
precision = cfg.getfloat('CALCULATION', 'precision')

# Boolean
enabled = cfg.getboolean('FEATURE', 'enabled')
```

### Boolean Values

For `getboolean()`, these values are considered True:
- '1', 'yes', 'true', 'on' (case-insensitive)

These values are considered False:
- '0', 'no', 'false', 'off' (case-insensitive)

## Configuration with Parameters

`get_param()` looks for an option in the requested section, then in
`DEFAULT`. If neither supplies a value, it uses the registered
`Parameter` fallback; for an unregistered option it uses the call’s
fallback (or `None`). Registered `str`, `int`, `float`, and `bool`
parameters also choose the getter for converting an INI value. An
invalid typed INI value raises rather than using the fallback.

```python
from pali import ConfigManager, Parameter

cfg = ConfigManager(
    'config/pali.cfg',
    param_vals={'port': Parameter('port', 3306, int)}
)
assert cfg.get_param('port', section='DATABASE') == 5432  # INI wins
assert cfg.get_param('port', section='API') == 3306  # Registered fallback
```

With parameter support enabled (the default), omitting `param_vals` or
passing `None` uses the live global registry populated by `params.add_param()`.
A supplied dictionary, including an empty one, is used by reference and is
not merged with the global registry. Its entries must be `Parameter` objects,
not raw values. Use separate dictionaries to isolate managers, or pass the
same dictionary to share registrations intentionally. Register parameters
at startup, before concurrent access.

Only a missing effective value evaluates the registered fallback. An INI
value (including zero, false, or an empty string) does not consume a variant.
If a fallback is necessary, enabled variants still cycle in registration
order; an empty enabled variant list still raises `StopIteration`.

## Example: Complete Configuration

**File: `config/app.cfg`**

```ini
[DEFAULT]
debug = true
log_level = INFO

[DATABASE]
host = localhost
port = 5432
name = myapp_db
username = admin
pool_size = 10

[CACHE]
enabled = true
ttl = 3600
max_entries = 1000

[API]
base_url = https://api.example.com
timeout = 30
retries = 3
max_connections = 100

[LOGGING]
file = logs/app.log
format = %%(asctime)s - %%(name)s - %%(levelname)s - %%(message)s
```

**Code to use it:**

```python
from pali import ConfigManager

class AppConfig:
    def __init__(self, config_path='config/app.cfg'):
        self.cfg = ConfigManager(config_path)
    
    def get_db_config(self):
        return {
            'host': self.cfg.get('DATABASE', 'host'),
            'port': self.cfg.getint('DATABASE', 'port'),
            'name': self.cfg.get('DATABASE', 'name'),
            'user': self.cfg.get('DATABASE', 'username'),
            'pool_size': self.cfg.getint('DATABASE', 'pool_size'),
        }
    
    def get_api_config(self):
        return {
            'base_url': self.cfg.get('API', 'base_url'),
            'timeout': self.cfg.getint('API', 'timeout'),
            'retries': self.cfg.getint('API', 'retries'),
        }
    
    def is_debug(self):
        return self.cfg.getboolean('DEFAULT', 'debug')

# Usage
app_cfg = AppConfig()
print(app_cfg.get_db_config())
print(app_cfg.get_api_config())
print(f"Debug mode: {app_cfg.is_debug()}")
```

## Common Patterns

### Environment-Specific Configuration

Use different config files for different environments:

```python
import os
from pali import ConfigManager

env = os.getenv('APP_ENV', 'development')
config_file = f'config/{env}.cfg'

cfg = ConfigManager(config_file)
```

### Configuration with Defaults

```python
from pali import ConfigManager

cfg = ConfigManager('config/pali.cfg')

# Use get() with a default value fallback
timeout = cfg.get('API', 'timeout', fallback='30')
```

### Reading Custom Sections

```python
from pali import ConfigManager

cfg = ConfigManager('config/pali.cfg')

# Dynamically read sections for multiple instances
for section in cfg.sections():
    if section.startswith('SERVER_'):
        server_config = dict(cfg.items(section))
        print(f"Server: {server_config}")
```

## Best Practices

### 1. Use Section Names Consistently

```ini
# Good - clear, organized
[DATABASE]
[CACHE]
[API]

# Avoid - inconsistent naming
[database]
[CACHE]
[apis]
```

### 2. Use Descriptive Keys

```ini
# Good
[API]
connection_timeout = 30
max_retries = 3

# Avoid
[API]
timeout = 30
retries = 3
```

### 3. Use [DEFAULT] for Shared Values

```ini
[DEFAULT]
timeout = 30
log_level = INFO

[API]
# Inherits timeout = 30

[DATABASE]
# Inherits log_level = INFO
```

### 4. Store Sensitive Data Carefully

```python
# Good - use environment variables
import os
db_password = os.getenv('DB_PASSWORD')

# Avoid - storing secrets in config files
# [DATABASE]
# ```

### 5. Validate Configuration at Startup

```python
from pali import ConfigManager

def validate_config(config_path):
    cfg = ConfigManager(config_path)
    
    required_sections = ['DATABASE', 'API']
    for section in required_sections:
        if not cfg.has_section(section):
            raise ValueError(f"Missing required section: {section}")
    
    required_keys = {
        'DATABASE': ['host', 'port'],
        'API': ['base_url', 'timeout'],
    }
    
    for section, keys in required_keys.items():
        for key in keys:
            if not cfg.has_option(section, key):
                raise ValueError(f"Missing required key {key} in {section}")
    
    return cfg

cfg = validate_config('config/pali.cfg')
```

## Next Steps

- [Logging Guide](logging.md) - Learn how to set up logging
- [A/B Testing Guide](ab-testing.md) - Configure A/B testing with parameters
- [Thread Pool Guide](thread-pool.md) - Use configuration with thread pools
