# Document toolbar action coverage

Resolved in the icon theme · 2026-12-25

## Current coverage

Both variants supply the six original toolbar names and `document-print`
as native [Actions masters](actions-design.md#document-toolbar). Open,
Print, Zoom In and Zoom Out also have `-symbolic` aliases. The Actions
rendering test checks direct and inherited Qt lookup at 16, 20, 22, 24
and 32 logical pixels and larger fallback sizes at 1× and 2×.

Both generated themes provide 41 of the 59 distinct KDE standard action
names in the saved audit, up from 26 before the
[viewer actions](actions-design.md#document-navigation-and-viewer-actions)
were added. This measures name coverage across applications.

### Observed Okular requests

A fresh offscreen Okular process opened the same two-page PDF using the
generated HoloNight-Dark theme, a private D-Bus session and isolated KDE
configuration and caches. The file trace showed five successful opens
under `HoloNight-Dark/actions/22/`.

| Files | Earlier source | Current source |
| --- | --- | --- |
| `zoom-in.svg`, `zoom-out.svg` | HoloNight-Dark | HoloNight-Dark |
| `view-split-left-right.svg`, `arrow-up.svg`, `arrow-down.svg` | Papirus-Dark | HoloNight-Dark |

Only these five native Actions files appeared during this startup and
document-open trace. Other commands may request icons when invoked.

## Earlier platform and Okular observations

Before the everyday actions were added, the platform theme trace confirmed
exact matches for all six original names and `go-up` in each variant.
At that time `document-print` resolved through Papirus or Papirus-Dark.

An offscreen Okular session opened a two-page PDF with the generated
HoloNight-Dark theme selected in an isolated KDE configuration. The file
trace showed native `actions/22/zoom-in.svg` and `actions/22/zoom-out.svg`.
It also showed inherited `view-split-left-right`, `arrow-up` and `arrow-down`.
The other four new files did not appear in that session. Their theme lookup
is verified, but their use by Okular remains unconfirmed.

## Original report at `3dcb91f`

A Qt 6.12.1 lookup probe requested 22 logical pixels at scale 1 with
HoloNight-Dark active. The six names below resolved through Papirus-Dark
and were absent from the inspected checkout. A control lookup for `go-up`
returned an exact HoloNight-Dark match.

| Action name | Intended use | Observed outcome |
| --- | --- | --- |
| `zoom-in` | Increase magnification | Inherited |
| `zoom-out` | Decrease magnification | Inherited |
| `document-open` | Open a document | Inherited |
| `view-pages-facing` | Facing pages | Inherited |
| `edit-select-text` | Text selection | Inherited |
| `draw-highlight` | Highlight text | Inherited |

These are individual theme lookups prompted by the Okular toolbar. The
probe does not establish which names a particular Okular version requests
or whether it draws an annotation preview itself.

## Reproduction

Use the installed HoloNight Qt platform theme with icon tracing enabled.
Run in a fresh process to avoid reusing cached lookups.

```sh
trace_dir=$(mktemp -d)
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME=holonight \
  HOLONIGHT_ICON_TRACE="$trace_dir/actions.jsonl" python - <<'PY'
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

app = QApplication([])
print(QIcon.themeName(), QIcon.fallbackThemeName())
for name in ("zoom-in", "zoom-out", "document-open", "view-pages-facing",
             "edit-select-text", "draw-highlight", "document-print", "go-up",
             "view-split-left-right", "arrow-up", "arrow-down"):
    print(name, QIcon.fromTheme(name).pixmap(22).isNull())
PY
cat "$trace_dir/actions.jsonl"
```

Inspect the requested name, matched name, outcome and theme for width 22.
A non-null pixmap alone cannot distinguish native coverage from inheritance.
