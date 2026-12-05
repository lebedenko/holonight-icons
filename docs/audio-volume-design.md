# Audio volume Status icons

Both HoloNight variants ship `audio-volume-low`, `audio-volume-medium`,
`audio-volume-high` and `audio-volume-muted`. Each name has a matching
`-symbolic` alias. The speaker outline is aligned across all four states.
Low, medium and high add one, two and three nested waves. Muted uses a
separate ×. Closed fills preserve the waves and × during GTK symbolic conversion.

The first-party GPL-3.0-or-later artwork uses a 24-unit canvas, a 2-unit safe
area, rounded 1.7-unit outlines and at least 1.5 units between marks. All paint
uses `ColorScheme-Text`. Consumers supply foreground, selected and disabled
treatments.

Both variants advertise the same master through the scalable 16–32 px Status
entry at 1× and 2×. Larger requests scale the nearest local master. The Shell
audio popup can resolve these icons through theme lookup. The top bar, tooltip
and OSD draw their volume icons in QML.

The Status checks compare direct and inherited Qt lookups from 16 through 512 px
at both scales and verify local GTK 3/4 recoloring of each symbolic alias.
The Qt outline sheets in `build/previews` cover 16, 20, 22, 24 and 32 px on light
and dark surfaces at both scales.
