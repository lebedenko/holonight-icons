# Missing document toolbar actions in HoloNight Dark

Open · 2026-12-25 · Source reviewed at `3dcb91f`

## Impact

A toolbar can mix HoloNight navigation glyphs with inherited Papirus-Dark
actions, producing inconsistent stroke weight and shapes. The affected
names resolve successfully through inheritance. The gap is native action
artwork coverage. Preserve fallback for unrelated names.

## Evidence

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

## Expected behavior and verification

- Supply original action glyphs following the [Actions design](actions-design.md)
  and [icon design rules](icon-design-rules.md). Reuse an alias only when the
  existing glyph expresses the same action. Start with zoom and document open.
- Follow the [actions metadata](../metadata/actions.json) conventions for
  24 and 32 masters, smaller size links and semantic foreground coloring.
  Keep generated theme directories untouched during authoring.
- Verify native matches in both theme variants at 16, 20, 22, 24 and 32 pixels
  at scale 1 and 2. Keep `go-up` as a positive control and confirm unrelated
  inherited lookups still work.
- Review selected and disabled states on light and dark backgrounds. Check
  actual toolbar requests in a live session before attributing any remaining
  differences to these six actions. Run the repository's local icon checks.
