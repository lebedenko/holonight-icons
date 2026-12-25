# Actions

The supplied drafts in `drafts/actions/` remain reference artwork. The 24 px
masters preserve their geometry and rounded caps/joins with a 1.7-unit stroke
and the complete semantic stylesheet. The 32-unit canvases scale the geometry
and stroke by 4/3 (effective stroke 2.266667 px). Both use only
ColorScheme-Text/currentColor.

`metadata/actions.json` declares real 24/32 masters and only the relative size
links 16 → 24, 20 → 24 and 22 → 24. Both generated themes advertise those five
exact sizes, including scale 2. Requests through 24 px select the 24 master;
32 px and larger select the 32 master with nearest-size scaling as needed.

At both master sizes, go-up → chevron-up, go-down → chevron-down,
go-next → chevron-right and go-previous → chevron-left are same-directory SVG
symlinks. The four go-*-symbolic aliases target the same monochrome artwork for
GTK recoloring. Original migrated navigation paths remain available. Endpoint
navigation aliases are deferred until they have distinct artwork.

Run `task verify` to check master canvases, semantic paints, aliases, exact
metadata, Qt lookup in both variants and through inheritance, larger fallback,
GTK 3/4 foreground recoloring and REUSE attribution. Inspect
`build/previews/outline-*-states.png` for light/dark backgrounds, selected and
disabled treatments at 16/20/22/24/32 px and 2×.

window-close preserves Viewer’s diagonals from (6,6) to (18,18) and (18,6) to (6,18) on the 24-unit canvas, with the family 1.7-unit stroke. The 32 master scales both geometry and stroke by 4/3. window-close-symbolic aliases the semantic master at both sizes.

The close diagonals outline the rounded 1.7-unit strokes as filled capsules. GTK 3
symbolic conversion otherwise drops straight open paths with no fill area; this
representation preserves the same geometry and optical weight in Qt and GTK.

## Password visibility

The Show password and Hide password masters adapt both eye paths embedded in the
installed HoloNight polkit dialog’s `AuthenticationIcon.qml` resource. The paths
retain the quadratic eye curves and centered pupil, with a diagonal across the
Hide password eye. The 24-unit artwork fits a 2-unit safe area and uses 1.7-unit
rounded outlines. The diagonal is a filled capsule so GTK 3 retains it during
symbolic rendering. The 32-unit masters scale the geometry and weight by 4/3.

| Action | KDE master | KDE symbolic alias | GTK symbolic alias |
| --- | --- | --- | --- |
| Show password | `password-show-on` | `password-show-on-symbolic` | `view-reveal-symbolic` |
| Hide password | `password-show-off` | `password-show-off-symbolic` | `view-conceal-symbolic` |

All four symbolic names are relative same-directory aliases at both master sizes.
They use the same size lookup and semantic foreground as other Actions icons in
HoloNight and HoloNight-Dark. [KDE password field](https://github.com/KDE/kirigami/blob/master/src/controls/PasswordField.qml), [GTK password entry](https://github.com/GNOME/gtk/blob/main/gtk/gtkpasswordentry.c).

## Document toolbar

Both variants supply six ordinary action names. The 24 px masters use rounded
1.7-unit strokes. The 32 px masters scale the same geometry and stroke by 4/3.
The existing 16, 20 and 22 px links reuse the 24 px artwork. These actions add
no symbolic aliases.

| Name | Artwork | Semantic roles |
| --- | --- | --- |
| `zoom-in` | Magnifier with a plus | Text |
| `zoom-out` | Magnifier with a minus | Text |
| `document-open` | Open folder with a raised flap | Text |
| `view-pages-facing` | Two pages separated by a gutter | Text |
| `edit-select-text` | I-beam cursor | Text |
| `draw-highlight` | Pencil above an underline | Text for the pencil, Accent for the line |

The pencil adapts the edit-location glyph from HoloNight Files’ installed
`HnBreadcrumbBar` resource `assets/edit.svg`. Its geometry is scaled to 90%
and offset by (1.2, 0.35) on the 24-unit canvas to leave space for the line.
The underline follows the independent Accent role. Selection and disabled
treatments belong to the consumer.

See the [document toolbar coverage report](document-action-coverage-bug.md)
for the difference between theme lookup and observed Okular requests.
