# Smooth Grid Scroll

A [calibre](https://calibre-ebook.com/) user plugin that gives the library
**cover grid view** Firefox-like smooth mouse-wheel and trackpad scrolling on
Linux.

- **Platforms:** Linux
- **Minimum calibre:** 5.0
- **License:** GPLv3
- **Author:** CR0CKER

## Why

Calibre's cover grid (library → Alternate views → Cover grid) uses a custom
wheel handler on Linux that ignores high-resolution `pixelDelta` events and
quantizes every wheel tick to roughly half a cover row. The result feels
choppy and jumpy compared to scrolling the same page-sized content in Firefox
or any modern GTK app.

See
[`gui2/library/alternate_views.py`](https://github.com/kovidgoyal/calibre/blob/master/src/calibre/gui2/library/alternate_views.py)
— the original `GridView.wheelEvent` gates on `or islinux` and applies
`math.ceil(... * singleStep / 2.0)`, forcing half-row snaps.

## What the plugin does

At calibre startup it replaces `GridView.wheelEvent` with a handler that:

- Honors `pixelDelta()` when the compositor provides it (libinput
  high-resolution wheels, trackpads), giving true pixel-granular scrolling.
- Falls back to `angleDelta` → pixel conversion **without** the half-row
  quantization.
- Animates each wheel step via a short `QPropertyAnimation` tween
  (`OutQuad`, ~85 ms) and accumulates successive ticks so a fast wheel spin
  builds momentum instead of queuing discrete jumps.

Linux-only by design: the upstream `wheelEvent` on macOS and Windows already
uses `pixelDelta` and does not quantize, so there is nothing to fix there.

## Install

### From a release zip

1. Download `SmoothGridScroll.zip` from the
   [latest release](https://github.com/CR0CKER/calibre-smooth-grid-scroll/releases).
2. In calibre: **Preferences → Plugins → Load plugin from file** →
   select the zip → confirm → **restart calibre**.

Alternative (CLI, for the flatpak install):

```
flatpak run --command=calibre-customize com.calibre_ebook.calibre \
    -a /path/to/SmoothGridScroll.zip
```

### Building from source

```
git clone https://github.com/CR0CKER/calibre-smooth-grid-scroll.git
cd calibre-smooth-grid-scroll
zip -r SmoothGridScroll.zip __init__.py main.py \
    plugin-import-name-smooth_grid_scroll.txt
```

Then load the zip as above.

## Tuning

Three constants at the top of `main.py` control feel. Edit, rebuild the zip,
reinstall.

| Constant                 | Default | Effect                                                        |
| ------------------------ | ------- | ------------------------------------------------------------- |
| `LINES_PER_NOTCH`        | `14`    | Speed for discrete-notch wheels (`angleDelta` path).          |
| `PIXEL_DELTA_MULTIPLIER` | `4.0`   | Speed for trackpads / hi-res wheels (`pixelDelta` path).      |
| `ANIM_MS`                | `85`    | Tween duration per step. `0` disables animation (most direct, slightly choppier). |

On most Linux systems with libinput the `pixelDelta` path is what fires, so
`PIXEL_DELTA_MULTIPLIER` is the dominant speed knob.

## Uninstall

**Preferences → Plugins → User plugins → Smooth Grid Scroll → Remove plugin**,
then restart calibre.

## Upstream

The underlying `or islinux` guard and `ceil(... / 2.0)` quantization in
calibre's `GridView.wheelEvent` are almost certainly obsolete on modern
libinput. If you are a calibre maintainer or contributor, dropping both would
benefit all Linux users and make this plugin unnecessary — which is the best
outcome.

## Attribution

This plugin was developed with the assistance of
[Claude Code](https://claude.com/claude-code), Anthropic's agentic coding CLI.
