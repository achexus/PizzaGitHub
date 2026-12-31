"""Load and validate public settings before building the restaurant."""
import os
from pathlib import Path
import re
import subprocess
import yaml


def owner_name(value):
    if value == 'auto':
        value = os.getenv('GITHUB_REPOSITORY_OWNER')
        if not value:
            remote = subprocess.run(['git', 'remote', 'get-url', 'origin'],
                                    capture_output=True, text=True).stdout.strip()
            match = re.search(r'github\.com[:/]([^/]+)/', remote)
            value = match[1] if match else None
    if not isinstance(value, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9-]{0,38}', value):
        raise ValueError('Set owner in config.yml to a GitHub username or organization.')
    return value.lower()


def settings():
    cfg = yaml.safe_load(Path('config.yml').read_text('utf8'))
    cfg['owner'] = owner_name(cfg['owner'])
    for section, field, options in [
        ('restaurant', 'theme', ('classic', 'ocean')),
        ('cat', 'color', ('orange', 'gray', 'cream'))]:
        if cfg[section][field] not in options:
            raise ValueError(f'{section}.{field} must be one of {options}')
    for section, limit in [('restaurant', 48), ('cat', 18)]:
        name = cfg[section]['name']
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= limit or not name.isprintable():
            raise ValueError(f'{section}.name must be 1 to {limit} printable characters.')
    for section, keys in [('cat', ['enabled']), ('pizza', ['dynamic_size','framework_toppings','golden_plate'])]:
        for key in keys:
            if type(cfg[section][key]) is not bool:
                raise ValueError(f'{section}.{key} must be true or false')
    return cfg
