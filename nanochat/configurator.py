"""
Poor Man's Configurator. Probably a terrible idea. Example usage:
$ python train.py config/override_file.py --batch_size=32
this will first run config/override_file.py, then override batch_size to 32

The code in this file will be run as follows from e.g. train.py:
>>> exec(open('configurator.py').read())

So it's not a Python module, it's just shuttling this code away from train.py
The code in this script then overrides the globals()

I know people are not going to love this, I just really dislike configuration
complexity and having to prepend config. to every single variable. If someone
comes up with a better simple Python solution I am all ears.

SECURITY NOTE: This script uses exec() to execute config files. Config files
can contain arbitrary Python code and will be executed with full privileges.
Only use config files from trusted sources. Do not load config files from
untrusted or user-provided sources.
"""

import os
import sys
from ast import literal_eval

def print0(s="",**kwargs):
    ddp_rank = int(os.environ.get('RANK', 0))
    if ddp_rank == 0:
        print(s, **kwargs, flush=True)  # flush=True ensures real-time output

# Get project directory (where this file is located)
_configurator_dir = os.path.dirname(os.path.abspath(__file__))
_project_dir = os.path.dirname(_configurator_dir)  # Parent of nanochat/ is project root

for arg in sys.argv[1:]:
    if '=' not in arg:
        # assume it's the name of a config file
        assert not arg.startswith('--')
        config_file = arg
        
        # Resolve to absolute path
        if not os.path.isabs(config_file):
            # Relative path - resolve from current working directory
            config_file = os.path.abspath(config_file)
        else:
            config_file = os.path.abspath(config_file)
        
        # Validate that config file is within project directory
        if not config_file.startswith(_project_dir):
            raise ValueError(
                f"Config file must be within project directory.\n"
                f"  Config file: {config_file}\n"
                f"  Project directory: {_project_dir}\n"
                f"  Security: Config files outside the project are not allowed."
            )
        
        print0(f"Overriding config with {config_file}:")
        with open(config_file) as f:
            print0(f.read())
        exec(open(config_file).read())
    else:
        # assume it's a --key=value argument
        assert arg.startswith('--')
        key, val = arg.split('=')
        key = key[2:]
        if key in globals():
            try:
                # Handle boolean strings first (literal_eval doesn't handle True/False)
                val_lower = val.lower().strip()
                if val_lower in ('true', 'false'):
                    attempt = val_lower == 'true'
                else:
                    # attempt to eval it (e.g. if number, list, dict, etc)
                    attempt = literal_eval(val)
            except (SyntaxError, ValueError):
                # if that goes wrong, just use the string
                attempt = val
            # ensure the types match ok
            if globals()[key] is not None:
                attempt_type = type(attempt)
                default_type = type(globals()[key])
                assert attempt_type == default_type, f"Type mismatch: {attempt_type} != {default_type}"
            # cross fingers
            print0(f"Overriding: {key} = {attempt}")
            globals()[key] = attempt
        else:
            raise ValueError(f"Unknown config key: {key}")
