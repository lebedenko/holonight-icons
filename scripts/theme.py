"""Shared, offline theme metadata and semantic stylesheet generation."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'icons'
BUILD = ROOT / 'build'
VARIANTS = {'HoloNight': ('light', 'Papirus,breeze,hicolor'),
            'HoloNight-Dark': ('dark', 'Papirus-Dark,Papirus,breeze-dark,hicolor')}
CONTEXTS = {'actions':'Actions', 'apps':'Applications', 'categories':'Categories',
            'devices':'Devices', 'places':'Places', 'status':'Status'}
PALETTES = json.loads((ROOT / 'metadata/palettes.json').read_text())
ROLES = set(PALETTES['light'])
PLACES = json.loads((ROOT / 'metadata/places.json').read_text())
DEVICES = json.loads((ROOT / 'metadata/devices.json').read_text())
ACTIONS = json.loads((ROOT / 'metadata/actions.json').read_text())
APPS = json.loads((ROOT / 'metadata/apps.json').read_text())
STATUS = json.loads((ROOT / 'metadata/status.json').read_text())
SCALED_CONTEXTS = {'apps', 'places', 'devices', 'actions', 'status'}
SCALED_SMALL_CONTEXTS = {'places', 'devices'}
SMALL_SIZES = {'16', '20', '22', '24'}
MASTER_CONTEXTS = {'places': PLACES, 'devices': DEVICES, 'actions': ACTIONS}
STYLE = re.compile(r'''(<style\b[^>]*\bid\s*=\s*["']current-color-scheme["'][^>]*>)(.*?)(</style>)''', re.S)


def stylesheet(variant):
    return '\n' + '\n'.join(f' .ColorScheme-{role} {{ color:{color}; }}'
                            for role, color in PALETTES[variant].items()) + '\n'


def recolor(text, variant):
    """Only replace the semantic stylesheet body; artwork stays byte-identical."""
    return STYLE.sub(lambda m: m[1] + stylesheet(variant) + m[3], text)


def directories(source=SOURCE):
    dirs = {str(p.parent.relative_to(source)) for p in source.rglob('*.svg')}
    for context, spec in MASTER_CONTEXTS.items():
        for alias in [*map(str, spec['authored_sizes']), *spec['directory_aliases']]:
            if (source / context / alias).is_dir():
                dirs.add(context + '/' + alias)
    return sorted(dirs)


def scaled_aliases(dirs):
    aliases = {}
    for directory in dirs:
        context, size = directory.split('/')
        if context in SCALED_CONTEXTS:
            target = MASTER_CONTEXTS.get(context, {}).get('directory_aliases', {}).get(size, size)
            aliases[f'{directory}@2x'] = target
            if context in SCALED_SMALL_CONTEXTS and size in SMALL_SIZES:
                aliases[f'{directory}@3x'] = target
    return aliases


def directory_metadata(directory):
    base, _, scale = directory.partition('@')
    context, native = base.split('/')
    size = int(native)
    if size < 16 or size > 512 or native != str(size):
        raise ValueError('invalid native size directory')
    maximum = max(size, 32 if context in ('actions','status') else 512)
    result = {'Context':CONTEXTS[context], 'Size':str(size), 'Type':'Scalable',
            'MinSize':str(size) if context in MASTER_CONTEXTS else '16',
            'MaxSize':str(size) if context in MASTER_CONTEXTS else str(maximum)}
    if scale:
        result['Scale'] = {'2x': '2', '3x': '3'}[scale]
    return result


def index_text(name, source=SOURCE):
    dirs = directories(source)
    result = f'[Icon Theme]\nName={name}\nComment=HoloNight {VARIANTS[name][0]} icon theme\nInherits={VARIANTS[name][1]}\nFollowsColorScheme=true\nDirectories={",".join(dirs)}\n'
    scaled = list(scaled_aliases(dirs))
    result += 'ScaledDirectories=' + ','.join(scaled) + '\n'
    for directory in dirs + scaled:
        result += f'\n[{directory}]\n' + ''.join(f'{k}={v}\n' for k,v in directory_metadata(directory).items())
    return result
