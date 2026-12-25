"""Regression fixtures for effective SVG paints, theme metadata and installation."""
import os
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build import build
from install import install
from theme import BUILD, SOURCE, VARIANTS, APPS, PLACES, DEVICES, ACTIONS, STATUS, PALETTES, STYLE, directories, recolor, scaled_aliases
from validate_icons import alias_errors, validate_source, validate_svg, validate_theme, validate_actions, validate_apps, validate_status, validate_power_profiles


class SvgTests(unittest.TestCase):
    def fixture(self, name, exemption=None):
        return validate_svg(ROOT / 'tests/fixtures' / name, exemption, 24)

    def test_monochrome_status_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'icons'
            shutil.copytree(SOURCE, tree, symlinks=True)
            self.assertEqual(validate_status(tree), [])
            for name, other in (('dialog-information', 'dialog-error'),
                                ('audio-volume-low', 'audio-volume-medium'),
                                ('bluetooth-connected', 'bluetooth-enabled'),
                                ('device-notifier-symbolic', 'notifications-normal')):
                with self.subTest(name=name):
                    master = tree / 'status/24' / f'{name}.svg'
                    original = master.read_text()
                    master.unlink()
                    self.assertIn(f'{master}: missing real Status master', validate_status(tree))
                    master.write_text(original.replace('currentColor', '#112233'))
                    self.assertTrue(any(error.startswith(f'{master}: unclassified effective ')
                                        for error in validate_status(tree)))
                    master.write_text(original.replace('ColorScheme-Text"', 'ColorScheme-Accent"'))
                    self.assertIn(f'{master}: Status artwork must be monochrome Text', validate_status(tree))
                    master.write_text(original)
                    alias = next(tree / path for path, target in STATUS['lookup_aliases'].items() if target == master.name)
                    for target in ('missing.svg', f'{other}.svg'):
                        alias.unlink()
                        alias.symlink_to(target)
                        self.assertIn(f'{alias}: missing or changed Status alias', validate_status(tree))
                    alias.unlink()
                    alias.symlink_to(master.name)
                    self.assertEqual(validate_status(tree), [])

    def test_status_symbolic_pairs(self):
        for name in ("bluetooth", "bluetooth-symbolic"):
            path = f"status/24/{name}.svg"
            self.assertEqual(STATUS["lookup_aliases"][path], "bluetooth-enabled.svg")
            self.assertEqual((SOURCE / path).readlink(), Path("bluetooth-enabled.svg"))
        masters = set(STATUS['proof_names'])
        for alias in ('device-notifier', 'removable-devices', 'removable-devices-symbolic'):
            self.assertEqual(STATUS['lookup_aliases'][f'status/24/{alias}.svg'], 'device-notifier-symbolic.svg')
        self.assertEqual({name + '-symbolic' for name in STATUS['roles']},
                         {name for name in masters if name.endswith('-symbolic') and name.removesuffix('-symbolic') in masters})
        for name in masters:
            if not name.endswith('-symbolic') and name not in STATUS['roles']:
                self.assertEqual(STATUS['lookup_aliases'][f'status/24/{name}-symbolic.svg'], f'{name}.svg')

    def test_status_badge_and_symbolic_geometry(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            folder = tree / 'status/24'
            shutil.copytree(SOURCE / 'status/24', folder, symlinks=True)
            master = folder / 'network-wireless-disconnected.svg'
            original = master.read_text()
            for role in ('Accent', 'Text'):
                master.write_text(original.replace('NegativeText"', role + '"'))
                self.assertTrue(any('expected roles' in error for error in validate_status(tree)))
            master.write_text(original.replace('</defs>', '<linearGradient id="paint"/></defs>'))
            self.assertIn(f'{master}: Status gradients are forbidden', validate_status(tree))
            master.write_text(original)
            symbolic = folder / 'network-wireless-disconnected-symbolic.svg'
            symbolic.write_text(symbolic.read_text().replace('opacity="0.48"', 'opacity="1"'))
            self.assertIn(f'{symbolic}: divergent symbolic artwork', validate_status(tree))
            symbolic.unlink()
            self.assertIn(f'{symbolic}: missing real Status master', validate_status(tree))
            symbolic.symlink_to(master.name)
            self.assertIn(f'{symbolic}: missing real Status master', validate_status(tree))

    def test_accent_fill_and_stroke_contract(self):
        original = (ROOT / 'tests/fixtures/accent.svg').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'icon.svg'
            path.write_text(original)
            self.assertEqual(validate_svg(path, native=24), [])
            for mutation in (
                original.replace(' .ColorScheme-Accent { color:#3daee9; }', ''),
                original.replace('class="ColorScheme-Accent"', 'class="ColorScheme-Unknown"'),
                original.replace('currentColor', '#112233'),
            ):
                path.write_text(mutation)
                self.assertTrue(validate_svg(path, native=24))

    def test_inherited_group(self):
        self.assertEqual(self.fixture('inherited.svg'), [])

    def test_missing_id(self):
        self.assertTrue(self.fixture('missing-id.svg'))

    def test_hardcoded_semantic(self):
        self.assertTrue(self.fixture('hardcoded.svg'))

    def test_implicit_paint(self):
        self.assertTrue(self.fixture('implicit.svg'))

    def test_inline_override(self):
        self.assertTrue(self.fixture('inline-override.svg'))

    def test_missing_role(self):
        self.assertTrue(self.fixture('missing-role.svg'))

    def test_no_class(self):
        self.assertTrue(self.fixture('no-class.svg'))

    def test_fixed_art(self):
        self.assertFalse(self.fixture('fixed.svg', {'scope':'asset','rationale':'Brand mark'}))
        self.assertTrue(self.fixture('fixed.svg'))

    def test_stale_exemption(self):
        self.assertTrue(self.fixture('inherited.svg', {'scope':'asset'}))
        self.assertTrue(self.fixture('inherited.svg', {'scope':'elements','ids':['removed']}))

    def test_mixed_exemption(self):
        self.assertFalse(self.fixture('mixed.svg', {'scope':'elements','ids':['shadow']}))
        self.assertTrue(self.fixture('mixed.svg'))

    def test_stale_mixed_paint_and_fixed_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'fixture.svg'
            text = (ROOT / 'tests/fixtures/mixed.svg').read_text()
            path.write_text(text.replace('fill="#112233"', 'fill="none"'))
            self.assertIn('stale element exemption', validate_svg(path, {'scope':'elements','ids':['shadow']}))
            text = (ROOT / 'tests/fixtures/fixed.svg').read_text()
            path.write_text(text.replace('current-color-scheme', 'unrecognized-style'))
            self.assertTrue(validate_svg(path, {'scope':'asset'}))

    def test_single_quoted_stylesheet_generation(self):
        text = (ROOT / 'tests/fixtures/inherited.svg').read_text().replace('"', "'")
        self.assertIn('color:'+PALETTES['dark']['Text'], recolor(text,'dark'))


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()

    def test_inventory_and_variants(self):
        self.assertEqual(validate_source(), [])
        for name in VARIANTS:
            self.assertEqual(validate_theme(BUILD / name,name), [])

    def test_no_local_mime_artwork(self):
        for tree in [SOURCE, *(BUILD / name for name in VARIANTS)]:
            self.assertFalse((tree / 'mimetypes').exists())
            self.assertFalse(any(d.startswith('mimetypes/') for d in directories(tree)))
            if tree != SOURCE:
                self.assertNotIn('mimetypes', (tree / 'index.theme').read_text().lower())

    def test_flat_symbolic_layout(self):
        for tree in [SOURCE, *(BUILD / name for name in VARIANTS)]:
            with self.subTest(tree=tree):
                self.assertFalse(list(tree.rglob('symbolic')))
                if tree != SOURCE:
                    self.assertNotIn('/symbolic', (tree / 'index.theme').read_text())
                for name in STATUS['power_profiles']:
                    path = tree / 'status/24' / f'{name}.svg'
                    self.assertEqual(path.readlink(), Path(f'{name}-symbolic.svg'))
                    self.assertEqual(path.resolve(strict=True), path.parent / f'{name}-symbolic.svg')

    def test_nested_svg_alias_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'icons'
            shutil.copytree(SOURCE, tree, symlinks=True)
            nested = tree / 'status/24/symbolic'
            nested.mkdir()
            (nested / 'dialog-information-symbolic.svg').symlink_to('../dialog-information.svg')
            self.assertIn('status/24/symbolic/dialog-information-symbolic.svg: invalid context/size directory',
                          validate_source(tree))

    def test_power_profile_alias_must_point_to_its_local_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'icons'
            shutil.copytree(SOURCE, tree, symlinks=True)
            name, other, *_ = STATUS['power_profiles']
            path = tree / 'status/24' / f'{name}.svg'
            path.unlink()
            path.symlink_to(f'{other}-symbolic.svg')
            self.assertIn(f'{path}: missing or changed power-profile alias', validate_power_profiles(tree))

    def test_application_imports_and_aliases(self):
        import hashlib
        self.assertFalse((SOURCE / "apps/170").exists())
        self.assertEqual(len(APPS["artwork"]), 10)
        for rel, entry in APPS['artwork'].items():
            text = (SOURCE / rel).read_text()
            imported = STYLE.sub('', text)
            # Remove the guard's extra newline to recover the exact supplied SVG.
            imported = imported.replace('>\n\n<title>', '>\n<title>', 1)
            self.assertEqual(hashlib.sha256(imported.encode()).hexdigest(), entry['source_sha256'])
        for rel, target in APPS['lookup_aliases'].items():
            self.assertEqual((SOURCE / rel).readlink(), Path(target))
        for name in VARIANTS:
            import configparser
            config = configparser.ConfigParser()
            config.read(BUILD / name / 'index.theme')
            for section in ('apps/256', 'apps/256@2x'):
                self.assertEqual(config[section]['MinSize'], '16')
                self.assertEqual(config[section]['MaxSize'], '512')
            self.assertEqual(config['apps/256@2x']['Scale'], '2')

    def test_application_mixed_native_sizes(self):
        from theme import index_text
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'icons'
            shutil.copytree(SOURCE, tree, symlinks=True)
            directory = tree / 'apps/128'
            directory.mkdir()
            shutil.copy2(ROOT / 'tests/fixtures/fixed.svg', directory / 'future.svg')
            self.assertEqual(validate_apps(tree), [])
            text = index_text('HoloNight', tree)
            self.assertIn('[apps/128@2x]', text)
            self.assertIn('[apps/256@2x]', text)

    def test_application_replacement_and_retirement_mutations(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'icons'
            shutil.copytree(SOURCE, tree, symlinks=True)
            alias = tree / 'apps/256/holonight-pkg-manager.svg'
            alias.unlink()
            alias.symlink_to('holonight-ai.svg')
            self.assertTrue(any('replacement target' in e for e in validate_apps(tree)))
            shutil.copy2(ROOT / 'tests/fixtures/fixed.svg', tree / 'apps/256/acvc-64.svg')
            self.assertTrue(any('retired name unexpectedly present' in e for e in validate_apps(tree)))

    def test_retired_kiro_logo_is_absent(self):
        retired = 'apps/100/kiro.svg'
        self.assertFalse((SOURCE / retired).exists())
        for name in VARIANTS:
            self.assertFalse((BUILD / name / retired).exists())
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'icons'
            shutil.copytree(SOURCE, tree, symlinks=True)
            (tree / retired).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / 'tests/fixtures/inherited.svg', tree / retired)
            self.assertTrue(any('retired name unexpectedly present' in error
                                for error in validate_source(tree)))

    def test_devices_masters_aliases_and_retirement(self):
        tree = SOURCE / 'devices'
        self.assertEqual({p.name for p in tree.iterdir()},
                         {'24', '32', *DEVICES['directory_aliases']})
        for alias, target in DEVICES['directory_aliases'].items():
            self.assertEqual(str((tree/alias).readlink()), target)
        self.assertEqual(set(DEVICES['proof_names']), {p.stem for p in (tree/'32').glob('*.svg') if not p.is_symlink()})
        for name in DEVICES['proof_names']:
            for size in (24,32):
                self.assertTrue((tree/str(size)/f'{name}.svg').is_file())
            self.assertEqual((tree/'24'/f'{name}-symbolic.svg').readlink(), Path(f'{name}.svg'))
        for name in ('input-keyboard', 'audio-headphones', 'audio-headset'):
            for suffix in ('', '-symbolic'):
                item = DEVICES['migration_dispositions'][f'symbolic/devices/{name}{suffix}.svg']
                self.assertEqual(item['status'], 'replacement')
                self.assertEqual(item['path'], f'devices/24/{name}{suffix}.svg')
                self.assertEqual(item['target'], f'devices/24/{name}-symbolic.svg')
                self.assertEqual((SOURCE/item['path']).resolve(),
                                 (tree/f'24/{name}.svg').resolve())
        for suffix in ('', '-symbolic'):
            item = DEVICES['migration_dispositions'][f'symbolic/devices/input-keyboard-virtual{suffix}.svg']
            self.assertEqual(item['status'], 'retired')
            self.assertFalse((SOURCE/item['path']).exists())
        for rel, target in DEVICES['lookup_aliases'].items():
            self.assertEqual(str((SOURCE/rel).readlink()), target)
        for item in DEVICES['migration_dispositions'].values():
            if item['status'] == 'retired':
                self.assertFalse((SOURCE/item['path']).exists())

    def test_alias_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree=Path(tmp)
            (tree/'broken.svg').symlink_to('missing.svg')
            (tree/'a.svg').symlink_to('b.svg')
            (tree/'b.svg').symlink_to('a.svg')
            (tree/'escape.svg').symlink_to(SOURCE/'actions/24/go-down.svg')
            self.assertEqual(len(alias_errors(tree)),4)

    def test_metadata_and_precedence(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree=Path(tmp)/'HoloNight'
            shutil.copytree(BUILD/'HoloNight',tree,symlinks=True)
            original=(tree/'index.theme').read_text()
            for old,new in [('MinSize=16','MinSize=48'),('FollowsColorScheme=true','FollowsColorScheme=false'),
                            ('Papirus,breeze,hicolor','hicolor,Papirus,breeze'),('Size=24','Size=22')]:
                (tree/'index.theme').write_text(original.replace(old,new))
                self.assertTrue(validate_theme(tree,'HoloNight'))
            import configparser
            config=configparser.ConfigParser()
            config.read_string(original)
            dirs=config['Icon Theme']['Directories']
            (tree/'index.theme').write_text(original.replace(dirs,','.join(reversed(dirs.split(',')))))
            self.assertTrue(validate_theme(tree,'HoloNight'))

    def test_generation_deterministic_and_preserves_artwork(self):
        before={str(p.relative_to(BUILD)):p.read_bytes() for name in VARIANTS for p in (BUILD/name).rglob('*') if p.is_file()}
        build()
        for rel,data in before.items():
            self.assertEqual((BUILD/rel).read_bytes(),data)
        for path in SOURCE.rglob('*.svg'):
            if path.is_symlink(): continue
            text=path.read_text()
            self.assertEqual(STYLE.sub('', recolor(recolor(text,'dark'),'light')), STYLE.sub('', text))

    def test_install_repeat_and_invalid_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            env={**os.environ,'XDG_DATA_HOME':tmp}
            command=[sys.executable,str(ROOT/'scripts/install.py'),'--no-cache']
            subprocess.run(command,env=env,check=True,stdout=subprocess.DEVNULL)
            base=Path(tmp)/'icons'
            (base/'HoloNight'/'old-marker').write_text('recover me')
            for name in VARIANTS:
                stale = base / name / 'mimetypes/24'
                stale.mkdir(parents=True)
                (stale / 'application-x-executable.svg').write_text('stale artwork')
            subprocess.run(command,env=env,check=True,stdout=subprocess.DEVNULL)
            self.assertFalse((base/'HoloNight'/'old-marker').exists())
            backups=list(base.glob('.holonight-backup-*'))
            self.assertEqual(len(backups),1)
            self.assertEqual((backups[0]/'HoloNight'/'old-marker').read_text(),'recover me')
            for name in VARIANTS:
                self.assertEqual(validate_theme(base/name,name),[])
                self.assertFalse((base/name/'mimetypes').exists())
            with patch('install.validate_theme',return_value=['invalid stage']):
                with self.assertRaises(ValueError): install(base,refresh=False)
            self.assertEqual(validate_theme(base/'HoloNight','HoloNight'),[])

    def test_install_rejects_incomplete_or_symlinked_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'icons'
            install(base, refresh=False)
            marker = base / 'HoloNight' / 'marker'
            marker.write_text('preserve existing installation')
            staged_build = Path(tmp) / 'build'
            shutil.copytree(BUILD / 'holonight-icons', staged_build / 'holonight-icons')
            for name in VARIANTS:
                shutil.copytree(BUILD / name, staged_build / name, symlinks=True)
            script = staged_build / 'holonight-icons/scripts/recolor.py'
            script.unlink()
            with patch('install.BUILD', staged_build):
                with self.assertRaisesRegex(ValueError, 'inventory'):
                    install(base, refresh=False)
                script.symlink_to(ROOT / 'scripts/recolor.py')
                with self.assertRaisesRegex(ValueError, 'symlinks'):
                    install(base, refresh=False)
            self.assertEqual(marker.read_text(), 'preserve existing installation')
            self.assertFalse(list(base.glob('.holonight-backup-*')))
            self.assertTrue((base.parent / 'holonight-icons/scripts/recolor.py').is_file())

    def test_install_rolls_back_both_variants(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)/'icons'
            install(base,refresh=False)
            for name in VARIANTS: (base/name/'marker').write_text(name)
            original=Path.rename
            def fail_second(path,target):
                if '.holonight-stage-' in str(path) and path.name=='HoloNight-Dark':
                    raise OSError('simulated failure')
                return original(path,target)
            with patch.object(Path,'rename',fail_second):
                with self.assertRaises(OSError): install(base,refresh=False)
            for name in VARIANTS:
                self.assertEqual((base/name/'marker').read_text(),name)

class PlacesTests(unittest.TestCase):
    def test_declared_directory_links_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            (tree/'places/24').mkdir(parents=True)
            link = tree/'places/20'
            link.symlink_to('24')
            self.assertEqual(alias_errors(tree), [])
            for target in ('../places/24', '/tmp', '20', 'missing'):
                link.unlink()
                link.symlink_to(target)
                self.assertTrue(alias_errors(tree), target)
            link.unlink()
            (tree/'places/30').symlink_to('24')
            self.assertTrue(alias_errors(tree))

    def test_home_structure_and_generated_metadata(self):
        expected = {*map(str, PLACES['authored_sizes']), *PLACES['directory_aliases']}
        for tree in [SOURCE, *(BUILD/name for name in VARIANTS)]:
            aliases = {Path(alias).name for alias in scaled_aliases(directories())
                       if alias.startswith('places/')} if tree != SOURCE else set()
            self.assertEqual({p.name for p in (tree/'places').iterdir()}, expected | aliases)
            self.assertEqual({str(p.relative_to(tree/'places')) for p in (tree/'places').rglob('*.svg')},
                             {f'{size}/{name}.svg' for name in PLACES['proof_names']
                              if not name.endswith('-symbolic') for size in (24,32)} |
                             {f'24/{name}.svg' for name in PLACES['proof_names']
                              if name.endswith('-symbolic')} |
                             {p.removeprefix('places/') for p in PLACES['lookup_aliases']})
            self.assertEqual({d for d in directories(tree) if d.startswith('places/')},
                             {'places/'+s for s in expected})
            for size in (24,32):
                self.assertFalse((tree/f'places/{size}').is_symlink())
                self.assertTrue((tree/f'places/{size}/.gitkeep').is_file())
            for alias, target in PLACES['directory_aliases'].items():
                self.assertEqual(str((tree/'places'/alias).readlink()),target)

    def test_small_places_are_semantic_and_symbolic_aliases(self):
        names = [name for name in PLACES['proof_names'] if not name.endswith('-symbolic')]
        self.assertFalse((SOURCE/'places/24/symbolic').exists())
        for tree in [SOURCE, *(BUILD/name for name in VARIANTS)]:
            regular_names = {p.stem for p in (tree/'places/24').glob('*.svg')
                             if not p.stem.endswith('-symbolic')}
            symbolic_names = {p.stem.removesuffix('-symbolic') for p in
                              (tree/'places/24').glob('*-symbolic.svg')}
            self.assertEqual(regular_names, symbolic_names)
            self.assertTrue(all((tree/f'places/24/{name}-symbolic.svg').is_symlink()
                                for name in regular_names))
            for name in names:
                regular = tree/f'places/24/{name}.svg'
                symbolic = tree/f'places/24/{name}-symbolic.svg'
                self.assertTrue(regular.is_file() and not regular.is_symlink())
                self.assertEqual(validate_svg(regular), [])
                self.assertTrue(symbolic.is_symlink())
                self.assertEqual(symbolic.readlink(), Path(f'{name}.svg'))
                self.assertEqual(symbolic.read_bytes(), regular.read_bytes())

    def test_large_folder_family_keeps_shared_body(self):
        from xml.etree import ElementTree as ET
        from templates import manifest
        entries = {e['source'] for e in manifest(ROOT)}
        exemptions = json.loads((ROOT/'metadata/fixed-artwork.json').read_text())
        names = [name for name in PLACES['proof_names'] if not name.endswith('-symbolic')]
        self.assertEqual(len(names), 20)
        body = ET.parse(SOURCE/'places/32/folder.svg').getroot()
        for name in names:
            rel = f'places/32/{name}.svg'
            self.assertNotIn('icons/'+rel, entries)
            self.assertEqual(validate_svg(SOURCE/rel, exemptions[rel]), [])
            art = ET.parse(SOURCE/rel).getroot()
            self.assertEqual(art.find('{*}path').attrib, body.find('{*}path').attrib)
            shades = [e for e in art.iter() if 'shading' in e.get('id', '')]
            self.assertEqual(len(shades), 1)
            shade = shades[0]
            self.assertEqual(shade.get('id'), 'back-shading')
            self.assertEqual(shade.tag, '{http://www.w3.org/2000/svg}path')
            self.assertEqual(shade.get('d'), art.find('{*}path').get('d'))
            self.assertEqual(list(art).index(shade), list(art).index(art.find('{*}path')) + 1)
            fronts = [e for e in art if e.get('class') == 'ColorScheme-Accent'][1:]
            self.assertEqual(len(fronts), 1)
            self.assertLess(list(art).index(shade), list(art).index(fronts[0]))
            for element in art:
                if element.get('class') == 'ColorScheme-Text':
                    self.assertLess(list(art).index(shade), list(art).index(element))
            self.assertEqual(shade.get('fill'), '#000000')
            self.assertEqual(shade.get('fill-opacity'), '.35')
            self.assertEqual(exemptions[rel]['ids'], ['back-shading'])
            # Exempt only the shade: a literal paint on the folder must still fail.
            with tempfile.TemporaryDirectory() as tmp:
                art.find('{*}path').set('fill', '#123456')
                path = Path(tmp)/'bad.svg'
                path.write_text(ET.tostring(art, encoding='unicode'))
                self.assertTrue(validate_svg(path, exemptions[rel]))
        self.assertNotEqual((SOURCE/'places/24/folder-trash.svg').read_bytes(),
                            (SOURCE/'places/24/folder-trash-full.svg').read_bytes())
        for alias, target in PLACES['lookup_aliases'].items():
            self.assertTrue((SOURCE/alias).is_symlink())
            self.assertEqual(str((SOURCE/alias).readlink()), target)

    def test_missing_master_alias_and_migration(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)/'icons'
            shutil.copytree(SOURCE, tree, symlinks=True)
            for size in (24,32):
                p = tree/f'places/{size}'
                shutil.rmtree(p)
                self.assertTrue(validate_source(tree))
                p.symlink_to('32' if size==24 else '24')
                self.assertTrue(validate_source(tree))
                p.unlink(); p.mkdir(); (p/'.gitkeep').touch()
            p = tree/'places/20'
            p.unlink(); p.mkdir()
            self.assertTrue(validate_source(tree))
            p.rmdir(); p.symlink_to('32')
            self.assertTrue(validate_source(tree))
            p.unlink(); p.symlink_to('24')
            p = tree/'places/30'
            p.mkdir()
            self.assertTrue(validate_source(tree))
            p.rmdir()
            for size in (24,32):
                shutil.copytree(SOURCE/f'places/{size}', tree/f'places/{size}', symlinks=True, dirs_exist_ok=True)
            self.assertEqual(validate_source(tree), [])
            p = tree/'places/24/user-home.svg'
            p.unlink()
            shutil.copy2(ROOT/'tests/fixtures/inherited.svg',p)
            self.assertTrue(validate_source(tree))
            p.unlink()
            (tree/'actions/24/go-down.svg').unlink()
            self.assertTrue(validate_source(tree))


class ActionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()

    def test_masters_navigation_and_exact_metadata(self):
        import configparser
        for tree in [SOURCE, *(BUILD/name for name in VARIANTS)]:
            aliases = scaled_aliases(directories()) if tree != SOURCE else {}
            self.assertEqual(validate_actions(tree, aliases), [])
            self.assertEqual({p.name for p in (tree/'actions').iterdir()},
                             {'16','20','22','24','32'} |
                             {Path(alias).name for alias in aliases if alias.startswith('actions/')})
            for rel, target in ACTIONS['lookup_aliases'].items():
                self.assertEqual(str((tree/rel).readlink()), target)
                self.assertEqual((tree/rel).resolve(), (tree/Path(rel).parent/target).resolve())
        for name in VARIANTS:
            config = configparser.ConfigParser()
            config.read(BUILD/name/'index.theme')
            for size in (16,20,22,24,32):
                for suffix in ('', '@2x'):
                    section = config[f'actions/{size}{suffix}']
                    self.assertEqual(section['Size'], str(size))
                    self.assertEqual(section['MinSize'], str(size))
                    self.assertEqual(section['MaxSize'], str(size))
                    self.assertEqual(section.get('Scale', '1'), '2' if suffix else '1')
            self.assertEqual({d for d in config['Icon Theme']['Directories'].split(',') if d.startswith('actions/')},
                             {f'actions/{s}' for s in (16,20,22,24,32)})

    def test_invalid_directory_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            (tree/'actions/24').mkdir(parents=True)
            (tree/'actions/32').mkdir()
            path = tree/'actions/20'
            path.symlink_to('24')
            self.assertEqual(alias_errors(tree), [])
            for target in ('32', '../actions/24', '/tmp', '20', 'missing'):
                path.unlink(); path.symlink_to(target)
                self.assertTrue(alias_errors(tree), target)
            path.unlink()
            (tree/'actions/48').symlink_to('32')
            self.assertTrue(alias_errors(tree))

    def test_everyday_action_masters_and_symbolic_aliases(self):
        symbolic = {
            'edit-copy', 'edit-cut', 'edit-paste', 'edit-undo', 'edit-redo',
            'edit-delete', 'edit-clear', 'edit-select-all', 'edit-find', 'edit-find-replace',
            'document-new', 'document-save', 'document-save-as', 'document-print', 'document-close',
            'go-home', 'view-refresh', 'view-fullscreen', 'application-menu', 'configure',
            'zoom-in', 'zoom-out', 'document-open',
        }
        required = symbolic | {'view-pages-facing', 'edit-select-text', 'draw-highlight'}
        self.assertLessEqual(required, set(ACTIONS['proof_names']))
        for size in (24, 32):
            for tree in (SOURCE, *(BUILD/name for name in VARIANTS)):
                directory = tree/'actions'/str(size)
                for name in required:
                    master = directory/f'{name}.svg'
                    self.assertTrue(master.is_file() and not master.is_symlink(), master)
                for name in symbolic:
                    alias = directory/f'{name}-symbolic.svg'
                    self.assertEqual(alias.readlink(), Path(f'{name}.svg'))
                    self.assertEqual(ACTIONS['lookup_aliases'][str(alias.relative_to(tree))], f'{name}.svg')

    def test_viewer_action_outlines_and_direct_aliases(self):
        masters = {
            'go-first', 'go-last', 'go-top', 'go-bottom', 'go-jump',
            'zoom-original', 'zoom-fit-page', 'zoom-fit-width', 'zoom-fit-height', 'zoom-select',
            'view-pages-single', 'view-pages-continuous', 'view-pages-overview',
            'view-split-left-right', 'view-split-top-bottom',
            'document-open-recent', 'document-print-preview', 'document-revert',
            'document-properties', 'document-page-setup',
        }
        aliases = {
            'go-first-view-page': 'go-first', 'go-last-view-page': 'go-last',
            'go-previous-view-page': 'chevron-left', 'go-next-view-page': 'chevron-right',
            'go-up-search': 'chevron-up', 'go-down-search': 'chevron-down',
            'arrow-left': 'chevron-left', 'arrow-right': 'chevron-right',
            'arrow-up': 'chevron-up', 'arrow-down': 'chevron-down', 'zoom': 'edit-find',
        }
        self.check_action_outlines_and_aliases(masters, aliases)

    def test_file_manager_action_outlines_and_direct_aliases(self):
        masters = {
            'view-list-icons', 'view-list-details', 'view-list-tree', 'view-preview', 'view-hidden',
            'view-filter', 'view-sort', 'view-group', 'edit-select-none', 'edit-select-invert',
            'folder-new', 'edit-rename', 'edit-duplicate', 'trash-empty', 'bookmark-new',
            'tab-new', 'tab-close', 'window-new', 'view-left-close', 'view-right-close',
        }
        self.check_action_outlines_and_aliases(masters, {})

    def check_action_outlines_and_aliases(self, masters, aliases):
        targets = {name: name for name in masters} | aliases
        links = aliases | {f'{name}-symbolic': target for name, target in targets.items()}
        self.assertLessEqual(set(targets.values()), set(ACTIONS['proof_names']))
        for size in (24, 32):
            for name, target in links.items():
                self.assertEqual(ACTIONS['lookup_aliases'][f'actions/{size}/{name}.svg'], f'{target}.svg')
            for tree in (SOURCE, *(BUILD/name for name in VARIANTS)):
                directory = tree/'actions'/str(size)
                for name in set(targets.values()):
                    master = directory/f'{name}.svg'
                    self.assertFalse(master.is_symlink(), master)
                    # GTK 3 fills open paths during symbolic conversion.
                    artwork = ET.parse(master)
                    paths = artwork.findall('.//{*}path')
                    self.assertTrue(paths, master)
                    for path in paths:
                        self.assertTrue(path.attrib['d'].rstrip().lower().endswith('z'), master)
                for name, target in links.items():
                    self.assertEqual((directory/f'{name}.svg').readlink(), Path(f'{target}.svg'))

    def test_highlight_requires_both_roles(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            shutil.copytree(SOURCE/'actions', tree/'actions', symlinks=True)
            path = tree/'actions/24/draw-highlight.svg'
            original = path.read_text()
            for old, new in [('Accent', 'Text'), ('Text', 'Accent'), ('Accent', 'Highlight')]:
                path.write_text(original.replace(f'class="ColorScheme-{old}"', f'class="ColorScheme-{new}"'))
                self.assertTrue(validate_actions(tree), old)

    def test_invalid_navigation_master_and_semantics(self):
        for mutation in ('target','canvas','rectangle','origin','large-canvas','paint','role','stylesheet','master','directory'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                tree = Path(tmp)/'icons'
                shutil.copytree(SOURCE/'actions', tree/'actions', symlinks=True)
                path = tree/'actions/24/chevron-up.svg'
                if mutation == 'large-canvas':
                    path = tree/'actions/32/chevron-up.svg'
                text = path.read_text()
                if mutation == 'target':
                    alias=tree/'actions/24/go-up.svg'
                    alias.unlink(); alias.symlink_to('chevron-down.svg')
                elif mutation == 'master':
                    path.unlink(); path.symlink_to('chevron-down.svg')
                elif mutation == 'directory':
                    shutil.rmtree(tree/'actions/32'); (tree/'actions/32').symlink_to('24')
                else:
                    replacements = {'canvas':('viewBox="0 0 24 24"','viewBox="0 0 32 32"'),
                                    'rectangle':('viewBox="0 0 24 24"','viewBox="0 0 20 24"'),
                                    'origin':('viewBox="0 0 24 24"','viewBox="1 0 24 24"'),
                                    'large-canvas':('viewBox="0 0 32 32"','viewBox="0 0 24 24"'),
                                    'paint':('fill="currentColor"','fill="#abcdef"'),
                                    'role':('class="ColorScheme-Text"','class="ColorScheme-Highlight"'),
                                    'stylesheet':('current-color-scheme','missing-style')}
                    path.write_text(text.replace(*replacements[mutation]))
                self.assertTrue(validate_actions(tree))


if __name__ == '__main__':
    unittest.main()
