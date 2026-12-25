# HoloNight icons

For current build, test, container acceptance and provider workflows, see [DEVELOPMENT.md](DEVELOPMENT.md).

**Naming migration: `HoloNight` is now the light variant. Existing users wanting
the dark variant must select `HoloNight-Dark` in their desktop or shell settings.**

| Theme | Default appearance | Declared inheritance |
| --- | --- | --- |
| HoloNight | Light | `Papirus,breeze,hicolor` |
| HoloNight-Dark | Dark | `Papirus-Dark,Papirus,breeze-dark,hicolor` |

Both themes declare `FollowsColorScheme=true`. Semantic SVGs respond to palettes
in KDE-aware consumers and HoloNight's own Qt renderer. No KDE Frameworks library
is required. Desktop settings or external integration select the variant; this
repository has no automatic switcher. Explicit Places, Devices and navigation `-symbolic`
names recolor from the GTK foreground color in GTK 3 and GTK 4. The
[size-aware contract](docs/sdd/size-aware-icons/README.md) defines their lookup
and the separate ordinary-name artwork behavior. Cross-desktop automatic
switching is outside this repository's contract.

Install your distribution's Papirus, Breeze and hicolor icon theme packages to
supply inherited icons. Inheritance is recursive: the declared list is not a
globally flattened lookup order. `hicolor` stays last in each declaration.

```sh
task build          # build/HoloNight and build/HoloNight-Dark
task validate       # rebuild and validate source + both variants
task install:local  # install both, then select the desired variant
```

Build and installation use Python 3.10+ and its standard library. Task is a
convenience wrapper; `python3 scripts/build.py`, `python3 scripts/validate_icons.py`
and `sh scripts/install-local.sh` are equivalent entry points.

### System packaging

Package both variants and the immutable recoloring bundle into an unused staging root:

```sh
python3 scripts/stage.py --destdir /tmp/holonight-icons-package
```

This builds and validates the payload before staging `usr/share/icons/HoloNight`,
`usr/share/icons/HoloNight-Dark` and `usr/share/holonight-icons`. Existing payload
destinations and symlinked parent directories are rejected. Relative icon aliases
and licensing metadata are preserved. Packaging does not run cache tools, create
backups, change user settings or require privilege. The umbrella installer owns
deployment, dependency checks, icon caches, upgrade cleanup and uninstall.

The system bundle's `/usr/share/holonight-icons/scripts/recolor.py` command still
targets an existing user-local theme under XDG_DATA_HOME; it does not modify the
system themes. Install a user-local copy first if recoloring is desired.

### User-local installation

Installation stages and validates both variants under
`${XDG_DATA_HOME:-$HOME/.local/share}/icons` before replacement. Each previous pair
is retained in a unique `.holonight-backup-*` directory there; failed replacement
rolls back both themes. To recover, move the current theme aside and restore the
corresponding backup directory under its original theme name. Available GTK icon
cache and KDE service cache tools are refreshed without a distribution-specific
menu prefix. `--no-cache` is available for isolated installation tests.

Canonical artwork and aliases live in `icons/<context>/<native-size>/`.
Explicit `-symbolic.svg` names sit alongside unsuffixed names. Direct callers
of former `24/symbolic/` paths should open the files in `24/`.
Both generated themes use relative `@2x` directory aliases for their scaled entries.
Devices and Places also get `@3x` aliases at 16, 20, 22 and 24 logical pixels, so ordinary
names select monochrome artwork at those sizes on 1×, 2× and 3× displays. At 32 logical
pixels and above, ordinary names select colorful artwork. Explicit `-symbolic` names
remain monochrome at every size. HoloNight Qt also reads the scale from the original
`/.` metadata sections in older installed themes.
SVG size ranges describe scalability, not independently authored small-size designs. The migration inventory records every former master
and alias. Generated themes carry licensing and attribution alongside the icons.

```sh
task validate:icons
task test
task test:render
task test:gtk
task preview:icons
task check
```

Rendering and previews require CMake, a C++23 compiler, Qt 6 Core/Gui/Svg development
packages and a sibling `holonight-qt` checkout. Set `HOLONIGHT_QT_SOURCE` to use a
checkout elsewhere. Tests compile its actual `src/icons/iconrenderer.cpp`; they
add no dependency to the installed icon themes or Shell. CI pins a known renderer
revision. `task check` also requires REUSE (`reuse lint`).
The GTK check requires Python GObject introspection, GTK 3 and GTK 4
introspection typelibs, `gtk-update-icon-cache`, Xvfb and `xvfb-run`. On Ubuntu, install `python3-gi`,
`gir1.2-gtk-3.0`, `gir1.2-gtk-4.0`, `librsvg2-common`, `gtk-update-icon-cache` and `xvfb`.

Family contact sheets are generated under `build/previews/` on light and dark
backgrounds at 16, 22, 24 and 32 pixels, each at 1× and 2×. Read the
[design contract](docs/icon-design-rules.md) and [verification guide](docs/sdd/icon-theme-compliance/VERIFICATION.md)
for palette and visual-review limits.

Optional native KDE recoloring checks run with `task test:kde` (requires
KF6 IconThemes). See [the KDE test guide](docs/kde-native-recoloring.md) for
dependencies, prototype inputs, comparison images and known results.

All MIME-type icons, including executable, alias and explicit symbolic names,
come entirely from inherited themes: `Papirus,breeze,hicolor` for HoloNight and
`Papirus-Dark,Papirus,breeze-dark,hicolor` for HoloNight-Dark.

First-party material is GPL-3.0-or-later. Papirus-derived artwork remains
GPL-3.0-only; see [third-party notices](THIRD_PARTY_NOTICES.md), `REUSE.toml` and
`LICENSES/`.

[Places](docs/places-design.md) provides twenty types: Home, generic folder,
Downloads, Documents, Desktop, Pictures, Music, Videos, Projects, Templates,
Public, Build, Bookmark, Network, Recent, empty Trash, full Trash and open
folder, Archive and Remote. Two real SVG master directories hold
24 px monochrome semantic artwork for regular and explicit symbolic names, and
32 px detailed colorful artwork. Declared relative directory aliases reuse these masters.
Restored historical lookup names and deferred names are recorded explicitly in
`metadata/places.json`; the migration inventory keeps its historical names with updated flat 24 px paths.
Previews include both backgrounds, small sizes and enlarged gradient review.

[Devices](docs/devices-design.md) provides glyph-only families with 24 px
monochrome semantic regular and symbolic names, a 32 px colorful master, and declared size aliases.
`metadata/devices.json` records retained historical aliases and retired imported
names without changing the migration inventory.

Applications use ten 256 px HoloNight, Markdown Viewer and Strata masters, scalable
from 16–512 logical pixels at scales 1 and 2. Files and Viewer expose their
`org.holonight.*` names; `holonight-pkg-manager` aliases Store. Screenshot uses
`holonight-screenshot` for the application and `holonight-color-picker` for its
color picker. Additional native canvas sizes are supported without directory aliases. See the
[application import workflow](docs/icon-design-rules.md#application-imports).
`metadata/apps.json` records artwork, filename aliases, replacements and retirements.
Kiro and AWS VPN Client are retired pending verified redistribution rights;
the historical migration inventory remains unchanged.

### On-demand template recoloring

`HoloNight` ships holonight-light; `HoloNight-Dark` ships holonight-dark.
The colorful 32 px Devices types support on-demand token recoloring.
Places retains native KDE Accent/Text roles at 32 px; explicit token recoloring
leaves Places unchanged.
Presets are `holonight-light`, `holonight-dark`, `holonight-day` and `holonight-storm`.
Day/Storm remain explicit compatibility choices. The JSON contract still requires
all six tokens, even when an individual template uses fewer of them. Runtime monochrome
and status icons continue to follow consumer palettes independently.

After `task install:local`, run the installed command (Python standard library only):

```sh
python3 "${XDG_DATA_HOME:-$HOME/.local/share}/holonight-icons/scripts/recolor.py" HoloNight --preset holonight-light
python3 "${XDG_DATA_HOME:-$HOME/.local/share}/holonight-icons/scripts/recolor.py" HoloNight-Dark --palette /path/to/tokens.json
```

The JSON object must contain exactly `background`, `surface`, `textPrimary`,
`accentCyan`, `accentBlue`, and `accentViolet`, each an opaque `#RRGGBB` string.
For example, the Light input is:

```json
{"background":"#e7eef5","surface":"#f1f5fa","textPrimary":"#1b2533","accentCyan":"#00a8d8","accentBlue":"#3e7bdb","accentViolet":"#7566d4"}
```

A future Settings integration can pass this resolved token subset without adding
new presets here. Changing a palette never automatically rewrites icons.

The command regenerates from the immutable template bundle, stages and validates
all outputs, and replaces only manifest-listed artwork in the existing user-local
target theme. It preserves unrelated files and refreshes available GTK/KDE cache
tools. `--no-cache` is for isolated tests. Symlinked output paths are rejected.
A shared installation lock serializes installation and recoloring. Previous SVGs
and recovery.json remain in the printed `.holonight-recolor-backup-*` directory
under the user icon directory; the recorded output paths can be copied back to
the recorded theme to restore it. Replacement/cache failures restore prior SVGs.

Actions provide 73 designs and 98 aliases at 24 and 32 px. They cover
directory views, filtering, selection, file operations, tabs and panes,
page navigation, zoom and fitting, page layouts, document management,
clipboard, history, editing, search and application controls. GTK symbolic
names include `view-list-icons-symbolic`, `tab-new-symbolic` and `zoom-fit-page-symbolic`.
The highlight pencil uses Text with an Accent underline. For sizes and aliases,
see the [Actions artwork and lookup contract](docs/actions-design.md).
All 24 px families use an effective 1.7 px primary outline, preserving fine
lettering, filled edges and silhouettes.

Generic notification fallbacks include `dialog-information`, `dialog-error`,
`dialog-warning`, `dialog-question` and `dialog-positive`, each with a `-symbolic`
name. All remain monochrome
and accept consumer foreground/accent colors. See the
[notification artwork specification](docs/notification-design.md) for size behavior.

Both variants ship 35 [panel Status icons](docs/status-design.md) for volume,
Wi-Fi, Ethernet, Bluetooth, removable devices, battery and notifications. Regular names use semantic
state colors. Every name has a monochrome `-symbolic` counterpart.
