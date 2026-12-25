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
GTK recoloring. The four chevrons use closed fills that preserve the original rounded
strokes. This keeps GTK 3 from filling the open angle during symbolic conversion.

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

## Everyday actions

The full inventory has 73 designs and 98 aliases at each master size. Each ordinary
name below also has a `-symbolic` alias pointing to the same SVG in the same
directory at both master sizes.

| Group | Ordinary names |
| --- | --- |
| Clipboard and history | `edit-copy`, `edit-cut`, `edit-paste`, `edit-undo`, `edit-redo` |
| Editing and search | `edit-delete`, `edit-clear`, `edit-select-all`, `edit-find`, `edit-find-replace` |
| Documents | `document-new`, `document-save`, `document-save-as`, `document-print`, `document-close` |
| Navigation and controls | `go-home`, `view-refresh`, `view-fullscreen`, `application-menu`, `configure` |
| Document toolbar | `document-open`, `zoom-in`, `zoom-out` |

These 23 designs use filled Text outlines to preserve rounded strokes and
open counters during GTK symbolic conversion. Undo and Redo mirror the same
curve. Both search icons share the zoom lens geometry. New and Close
share a folded page, with a plus or cross below the fold.

## Document navigation and viewer actions

The following 20 masters have matching `-symbolic` aliases. All use closed
Text outlines. The endpoint stops distinguish First, Last, Top and Bottom
from ordinary navigation. Continuous shows part of the next page, while
split views divide one frame.

| Group | Masters |
| --- | --- |
| Navigation | `go-first`, `go-last`, `go-top`, `go-bottom`, `go-jump` |
| Zoom and fitting | `zoom-original`, `zoom-fit-page`, `zoom-fit-width`, `zoom-fit-height`, `zoom-select` |
| Pages and split views | `view-pages-single`, `view-pages-continuous`, `view-pages-overview`, `view-split-left-right`, `view-split-top-bottom` |
| Document management | `document-open-recent`, `document-print-preview`, `document-revert`, `document-properties`, `document-page-setup` |

Each lookup below and its `-symbolic` counterpart link directly to the
listed master in the same directory at 24 and 32 px.

| Lookup names | Master |
| --- | --- |
| `go-first-view-page` | `go-first` |
| `go-last-view-page` | `go-last` |
| `go-previous-view-page`, `arrow-left` | `chevron-left` |
| `go-next-view-page`, `arrow-right` | `chevron-right` |
| `go-up-search`, `arrow-up` | `chevron-up` |
| `go-down-search`, `arrow-down` | `chevron-down` |
| `zoom` | `edit-find` |

## File management and Dolphin

Each master below has a direct `-symbolic` alias at both sizes. Closed Text
outlines preserve the rounded strokes during GTK symbolic rendering. The
broken eye distinguishes hidden files from password visibility. Group uses
two stacked rows with dividers. The pane controls reuse the split viewport.

| Group | Masters |
| --- | --- |
| Directory views | `view-list-icons`, `view-list-details`, `view-list-tree`, `view-preview`, `view-hidden` |
| Filtering and selection | `view-filter`, `view-sort`, `view-group`, `edit-select-none`, `edit-select-invert` |
| File operations | `folder-new`, `edit-rename`, `edit-duplicate`, `trash-empty`, `bookmark-new` |
| Tabs and panes | `tab-new`, `tab-close`, `window-new`, `view-left-close`, `view-right-close` |

Two local Dolphin runs used the generated dark theme, a private D-Bus
session, Xvfb and disposable files. Filesystem traces showed the following
exact matches before and after adding these actions.

| Dolphin operation | Icon | Before | After |
| --- | --- | --- | --- |
| Startup in Icons view | `view-list-icons` | Papirus-Dark | HoloNight-Dark |
| Compact view (Ctrl+2) | `view-list-details` | Papirus-Dark | HoloNight-Dark |
| Details view (Ctrl+3) | `view-list-tree` | Papirus-Dark | HoloNight-Dark |
| Split view (F3) | `view-right-close` | Papirus-Dark | HoloNight-Dark |

Navigation, filtering, revealing hidden files and creating a tab produced
no additional exact matches from this group. Cached lookups may leave no
filesystem trace. The local KDE standard action inventory now resolves
45 of 59 names directly, up from 41.

## Document toolbar

Both variants supply these six toolbar designs. The 24 px masters use rounded
1.7-unit strokes. The 32 px masters scale the same geometry and stroke by 4/3.
The existing 16, 20 and 22 px links reuse the 24 px artwork. Facing pages,
text selection and highlighting use ordinary names only.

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
