# Panel Status artwork

Both themes expose the same regular names and monochrome counterparts.
Use the regular name for semantic color and append `-symbolic` for a single
consumer foreground. Each name is a filename stem under `icons/status/24/`.

| Family | Regular names | State and color |
| --- | --- | --- |
| [Audio](audio-volume-design.md) | `audio-volume-low`, `audio-volume-medium`, `audio-volume-high`, `audio-volume-muted` | One to three waves or a NegativeText cross |
| Wi-Fi | `network-wireless-excellent`, `network-wireless-good`, `network-wireless-weak`, `network-wireless-very-weak` | Three to zero active arcs above a dot |
| Wi-Fi unavailable | `network-wireless-disconnected`, `network-wireless-disabled` | Dim arcs above a NegativeText cross or a solid Text dash |
| Ethernet | `network-wired-connected`, `network-wired-connecting`, `network-wired-disconnected`, `network-wired-disabled` | Stepped RJ45 jack alone, Accent dots, NegativeText cross or Text dash |
| Ethernet issues | `network-wired-limited`, `network-wired-captive-portal`, `network-wired-error` | NeutralText exclamation or question mark, or NegativeText barred circle |
| Bluetooth | `bluetooth` and `bluetooth-symbolic` alias `bluetooth-enabled`, `bluetooth-connected`, `bluetooth-disabled` | Text glyph, Text glyph with paired dots or dim glyph with dash |
| Battery | `battery-0`, `battery-10`, `battery-20`, `battery-30`, `battery-40`, `battery-50`, `battery-60`, `battery-70`, `battery-80`, `battery-90`, `battery-100` | Vertical fill in ten percentage point steps. The whole battery uses NegativeText through 10%, NeutralText at 20–30% and Text above 30%. |
| Charging | `battery-charging` | PositiveText battery with bolt |
| Removable devices | `device-notifier-symbolic` (ordinary and both `removable-devices` names are direct aliases) | USB trident in Text for the panel. Use `drive-removable` for the physical flash drive. |
| Notifications | `notifications-normal`, `notifications-unread` | Bell alone or with Accent dot in a transparent gap |

Unmarked foregrounds use Text. Inactive segments retain 48% opacity.
The 24-unit masters use rounded outlines expanded to closed fills so GTK
symbolic rendering preserves holes, narrow strokes and detached indicators.
The scalable Status directory covers 16–32 px at both scales.

In `metadata/status.json`, `proof_names` lists real masters. The `roles` map
specifies the complete paint set for each exception to Text. Each exception
has a dedicated Text-only symbolic master with identical geometry and opacity.
The other 21 panel symbols are relative links to their regular siblings.
Existing dialog, power-profile, Blueman and third-party names remain separate.

Verify both variants through direct and inherited Qt lookup and GTK 3/4
symbolic rendering at both scales. Compare light and dark renders at 16, 20,
22, 24 and 32 px for clear gaps, visible indicators and matching silhouettes.
The first-party artwork uses the repository GPL-3.0-or-later annotation.
