#!/usr/bin/env python3
"""Exercise GTK artwork selection and symbolic foreground recoloring."""

import argparse
from functools import lru_cache
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SIZES = (16, 20, 22, 24, 32, 48, 64, 96, 128, 256, 512)
COLORS = ('#e61933', '#19bfe6')
ROLE_COLORS = ('#20d030', '#e5c020', '#f02020')


def require_dependencies():
    missing = []
    if importlib.util.find_spec('gi') is None:
        missing.append('Python GObject introspection (python3-gi)')
    else:
        for version in ('3.0', '4.0'):
            probe = subprocess.run(
                [sys.executable, '-c',
                 f'import gi; gi.require_version("Gtk", "{version}"); from gi.repository import Gtk'],
                capture_output=True)
            if probe.returncode:
                missing.append(f'GTK {version} introspection (gir1.2-gtk-{version})')
    if shutil.which('xvfb-run') is None:
        missing.append('Xvfb (xvfb and xvfb-run)')
    if shutil.which('gtk-update-icon-cache') is None:
        missing.append('gtk-update-icon-cache')
    if missing:
        raise RuntimeError('GTK symbolic check needs: ' + ', '.join(missing) +
                           '. Install these packages and rerun task verify.')


def cases():
    names = []
    aliases = []
    for context in ('places', 'devices', 'actions'):
        spec = json.loads((ROOT / 'metadata' / f'{context}.json').read_text())
        names += [name for name in spec['proof_names'] if name.endswith('-symbolic')]
        if context == 'devices':
            names += [name + '-symbolic' for name in spec['proof_names']]
        aliases += [Path(path).stem for path in spec['lookup_aliases']
                    if path.startswith(f'{context}/24/') and path.endswith('-symbolic.svg')]
    assert len(names) == 29 and len(set(names)) == 29
    result = {(name, size, 1) for name in set(names + aliases) for size in (24, 32)}
    for name in ('folder-home-symbolic', 'drive-harddisk-symbolic'):
        result.update((name, size, scale) for size in SIZES for scale in (1, 2))
    actions = json.loads((ROOT / 'metadata/actions.json').read_text())
    navigation = {Path(path).stem for path in actions['lookup_aliases'] if path.endswith('-symbolic.svg')}
    result.update((name, size, scale) for name in navigation
                  for size in (16, 20, 22, 24, 32, 48, 64) for scale in (1, 2))
    status = json.loads((ROOT / 'metadata/status.json').read_text())
    names = {Path(path).stem for path in status['lookup_aliases'] if path.endswith('-symbolic.svg')}
    names.update(name for name in status['proof_names'] if name.endswith('-symbolic'))
    names.update(name + '-symbolic' for name in status['power_profiles'])
    result.update((name, size, scale) for name in names for size in SIZES for scale in (1, 2))
    return sorted(result)


def pixels(pixbuf, minimum_alpha):
    raw = pixbuf.get_pixels()
    channels = pixbuf.get_n_channels()
    stride = pixbuf.get_rowstride()
    # Bound the sample grid for large scale-2 renders.
    step = max(1, min(pixbuf.get_width(), pixbuf.get_height()) // 128)
    for y in range(0, pixbuf.get_height(), step):
        for x in range(0, pixbuf.get_width(), step):
            i = y * stride + x * channels
            alpha = raw[i + 3] if channels == 4 else 255
            if alpha >= minimum_alpha:
                yield tuple(raw[i:i + 3])


def check_color(first, second, label):
    # At 16 px a short indicator can straddle two rows of antialiased pixels.
    dim = ('network-wired-disabled', 'network-wireless-disabled', 'bluetooth-disabled')
    minimum_alpha = 96 if any(name + '-symbolic' in label for name in dim) else 224
    a, b = list(pixels(first, minimum_alpha)), list(pixels(second, minimum_alpha))
    if not a or not b:
        raise AssertionError(f'{label}: no visible pixels')
    mean = lambda samples: [sum(p[c] for p in samples) / len(samples) for c in range(3)]
    red, cyan = mean(a), mean(b)
    # GTK may darken scaled strokes; retain a visible channel shift without
    # requiring the rendered foreground to match the requested RGB exactly.
    if not (red[0] > red[1] + 40 and red[0] > red[2] + 40 and
            cyan[1] > cyan[0] + 40 and cyan[2] > cyan[0] + 40 and
            red[0] > cyan[0] + 40 and cyan[2] > red[2] + 40):
        raise AssertionError(f'{label}: foreground recoloring failed: {red} → {cyan}')


@lru_cache(maxsize=None)
def check_semantic_source(path):
    from validate_icons import validate_svg
    errors = validate_svg(path)
    if errors:
        raise AssertionError(f'{path}: fixed or invalid symbolic paint: {errors}')


def check_size_roles(lookup, theme_root, label):
    for context, name in (('devices', 'input-keyboard'), ('devices', 'audio-headset'),
                          ('places', 'folder-home')):
        for size in (16, 20, 22, 24, 32):
            for scale in (1, 2, 3):
                for symbolic in (False, True):
                    icon = name + '-symbolic' if symbolic else name
                    master_size = 24 if symbolic or size < 32 else 32
                    expected = (theme_root / context / str(master_size) / f'{icon}.svg').resolve(strict=True)
                    path, is_symbolic = lookup(icon, size, scale)
                    if path != expected or is_symbolic != symbolic:
                        raise AssertionError(f'{label} {icon} {size}px @{scale}x: '
                                             f'expected {expected}, got {path} (symbolic={is_symbolic})')


def gtk3(theme, test_cases, root, check_roles):
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('Gdk', '3.0')
    from gi.repository import Gtk, Gdk
    icon_theme = Gtk.IconTheme.new()
    icon_theme.set_search_path([str(root)])
    icon_theme.set_custom_theme(theme)

    def lookup(name, size, scale):
        info = icon_theme.lookup_icon_for_scale(name, size, scale, Gtk.IconLookupFlags.FORCE_SIZE)
        if info is None or not info.get_filename():
            return None, False
        return Path(info.get_filename()).resolve(), info.is_symbolic()

    if check_roles:
        check_size_roles(lookup, root / theme, f'GTK 3 {theme}')
    colors = [Gdk.RGBA() for _ in COLORS]
    for color, value in zip(colors, COLORS):
        color.parse(value)
    roles = [Gdk.RGBA() for _ in ROLE_COLORS]
    for color, value in zip(roles, ROLE_COLORS):
        color.parse(value)
    for name, size, scale in test_cases:
        label = f'GTK 3 {theme} {name} {size}px @{scale}x'
        info = icon_theme.lookup_icon_for_scale(name, size, scale, Gtk.IconLookupFlags.FORCE_SIZE)
        if info is None or not info.is_symbolic():
            raise AssertionError(f'{label}: missing or not recognized as symbolic')
        path = Path(info.get_filename()).resolve()
        if not path.is_relative_to((root / theme).resolve()):
            raise AssertionError(f'{label}: lookup escaped generated theme: {path}')
        check_semantic_source(path)
        try:
            rendered = [info.load_symbolic(color, *roles) for color in colors]
        except Exception as exc:
            raise RuntimeError(f'{label}: GTK could not render SVG ({exc}); '
                               'install the SVG pixbuf loader (Ubuntu: librsvg2-common)') from exc
        if not all(was_symbolic for _, was_symbolic in rendered):
            raise AssertionError(f'{label}: GTK did not render symbolically')
        check_color(rendered[0][0], rendered[1][0], label)


def gtk4(theme, test_cases, root, check_roles):
    import gi
    gi.require_version('Gtk', '4.0')
    gi.require_version('Gdk', '4.0')
    from gi.repository import Gtk, Gdk, GdkPixbuf, Gsk
    icon_theme = Gtk.IconTheme.new()
    icon_theme.set_search_path([str(root)])
    icon_theme.set_theme_name(theme)

    def lookup(name, size, scale):
        paintable = icon_theme.lookup_icon(name, None, size, scale, Gtk.TextDirection.NONE, 0)
        file = paintable.get_file() if paintable else None
        if file is None or not file.get_path():
            return None, False
        return Path(file.get_path()).resolve(), paintable.is_symbolic()

    if check_roles:
        check_size_roles(lookup, root / theme, f'GTK 4 {theme}')
    window = Gtk.Window()
    window.realize()
    renderer = Gsk.Renderer.new_for_surface(window.get_surface())
    if renderer is None:
        raise RuntimeError('GTK 4 could not create a renderer; check the Xvfb display')
    colors = [Gdk.RGBA() for _ in COLORS]
    for color, value in zip(colors, COLORS):
        color.parse(value)
    roles = [Gdk.RGBA() for _ in ROLE_COLORS]
    for color, value in zip(roles, ROLE_COLORS):
        color.parse(value)
    for name, size, scale in test_cases:
        label = f'GTK 4 {theme} {name} {size}px @{scale}x'
        paintable = icon_theme.lookup_icon(name, None, size, scale,
                                          Gtk.TextDirection.NONE, 0)
        if paintable is None or not paintable.is_symbolic():
            raise AssertionError(f'{label}: missing or not recognized as symbolic')
        file = paintable.get_file()
        path = Path(file.get_path()).resolve() if file else None
        if path is None or not path.is_relative_to((root / theme).resolve()):
            raise AssertionError(f'{label}: lookup escaped generated theme: {path}')
        check_semantic_source(path)
        rendered = []
        for color in colors:
            snapshot = Gtk.Snapshot.new()
            paintable.snapshot_symbolic(snapshot, size * scale, size * scale,
                                        [color, *roles])
            node = snapshot.to_node()
            if node is None:
                raise AssertionError(f'{label}: empty GTK 4 snapshot')
            png = renderer.render_texture(node).save_to_png_bytes()
            loader = GdkPixbuf.PixbufLoader.new_with_type('png')
            loader.write(png.get_data())
            loader.close()
            rendered.append(loader.get_pixbuf())
        check_color(*rendered, label)
    renderer.unrealize()
    window.destroy()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--gtk', choices=('3', '4'))
    parser.add_argument('--theme')
    parser.add_argument('--search-path', type=Path)
    parser.add_argument('--themes-dir', type=Path, default=ROOT / 'build')
    parser.add_argument('--only-name', help='limit cases for debugging a symbolic icon')
    args = parser.parse_args()
    test_cases = cases()
    if args.only_name:
        test_cases = [case for case in test_cases if case[0] == args.only_name]
        if not test_cases:
            parser.error(f'unknown symbolic name: {args.only_name}')
    if args.gtk:
        if not args.theme or not args.search_path:
            parser.error('--gtk requires --theme and --search-path')
        (gtk3 if args.gtk == '3' else gtk4)(args.theme, test_cases, args.search_path, not args.only_name)
        print(f'GTK {args.gtk} {args.theme}: {len(test_cases)} symbolic lookups and two-color renders passed')
        return
    require_dependencies()
    for theme in ('HoloNight', 'HoloNight-Dark'):
        if not (args.themes_dir / theme / 'index.theme').is_file():
            raise RuntimeError(f'Missing generated {theme}; run task build first')
    with tempfile.TemporaryDirectory(prefix='holonight-gtk-') as temp:
        icon_root = Path(temp) / 'icons'
        icon_root.mkdir()
        for theme in ('HoloNight', 'HoloNight-Dark'):
            shutil.copytree(args.themes_dir / theme, icon_root / theme, symlinks=True,
                            ignore=shutil.ignore_patterns('icon-theme.cache'))
        env = os.environ.copy()
        env['XDG_DATA_HOME'] = temp
        # Each fresh GTK process must resolve the same expected artwork in both states.
        for cached in (False, True):
            if cached:
                for theme in ('HoloNight', 'HoloNight-Dark'):
                    path = icon_root / theme
                    subprocess.run(['gtk-update-icon-cache', '-q', '-t', '-f', str(path)], check=True)
                    size = (path / 'icon-theme.cache').stat().st_size
                    print(f'{theme} staged GTK cache: {size:,} bytes', flush=True)
            for gtk in ('3', '4'):
                for theme in ('HoloNight', 'HoloNight-Dark'):
                    command = ['xvfb-run', '-a', sys.executable, __file__, '--gtk', gtk,
                               '--theme', theme, '--search-path', str(icon_root)]
                    if args.only_name:
                        command += ['--only-name', args.only_name]
                    subprocess.run(command, check=True, env=env)


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, RuntimeError) as error:
        sys.exit(str(error))
