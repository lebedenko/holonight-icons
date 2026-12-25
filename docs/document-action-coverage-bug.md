# Document toolbar action coverage

Resolved in the icon theme · 2026-12-25

## Current coverage

Both HoloNight variants provide the six ordinary names below as native
[Actions masters](actions-design.md#document-toolbar). Direct Qt lookup and
lookup through a child theme select the expected artwork at 16, 20, 22, 24
and 32 logical pixels at 1× and 2×. The platform theme trace confirmed exact
matches for all six names and `go-up` in each variant. `document-print`
continued to resolve through Papirus or Papirus-Dark.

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
             "edit-select-text", "draw-highlight", "go-up"):
    print(name, QIcon.fromTheme(name).pixmap(22).isNull())
PY
cat "$trace_dir/actions.jsonl"
```

Inspect the requested name, matched name, outcome and theme for width 22.
A non-null pixmap alone cannot distinguish native coverage from inheritance.
