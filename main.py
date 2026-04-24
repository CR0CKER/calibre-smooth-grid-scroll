from calibre.gui2.actions import InterfaceAction


# Lines scrolled per mouse-wheel notch in the fallback (angleDelta) path.
LINES_PER_NOTCH = 14

# Multiplier applied to pixelDelta events (trackpad / hi-res wheel on libinput).
PIXEL_DELTA_MULTIPLIER = 4.0

# Animation duration in ms for each wheel step. 0 disables animation.
ANIM_MS = 85


def _ensure_animation(bar):
    anim = getattr(bar, '_smooth_scroll_anim', None)
    if anim is None:
        from qt.core import QPropertyAnimation, QEasingCurve
        anim = QPropertyAnimation(bar, b'value', bar)
        anim.setEasingCurve(QEasingCurve.Type.OutQuad)
        bar._smooth_scroll_anim = anim
        bar._smooth_scroll_target = bar.value()
    return anim


def _animate_to(bar, target):
    target = max(bar.minimum(), min(bar.maximum(), int(target)))
    if ANIM_MS <= 0:
        bar.setValue(target)
        return
    anim = _ensure_animation(bar)
    anim.stop()
    anim.setDuration(ANIM_MS)
    anim.setStartValue(bar.value())
    anim.setEndValue(target)
    bar._smooth_scroll_target = target
    anim.start()


def _current_target(bar):
    return getattr(bar, '_smooth_scroll_target', bar.value())


def _smooth_wheel_event(self, ev):
    from qt.core import Qt

    phase = ev.phase()
    if phase not in (
        Qt.ScrollPhase.ScrollUpdate,
        Qt.ScrollPhase.NoScrollPhase,
        Qt.ScrollPhase.ScrollMomentum,
    ):
        return

    bar = self.verticalScrollBar()
    px = ev.pixelDelta()

    if not px.isNull():
        dy = int(round(px.y() * PIXEL_DELTA_MULTIPLIER))
        if dy:
            _animate_to(bar, _current_target(bar) - dy)
        ev.accept()
        return

    degrees = ev.angleDelta().y() / 8.0
    notches = degrees / 15.0
    row = self.gridSize().height() or bar.singleStep() or 20
    dy = int(round(notches * LINES_PER_NOTCH * row / 8.0))

    if dy:
        _animate_to(bar, _current_target(bar) - dy)
    ev.accept()


class SmoothGridScrollAction(InterfaceAction):

    name = 'Smooth Grid Scroll'
    action_spec = (None, None, None, None)
    action_type = 'current'
    dont_add_to = frozenset(('context-menu', 'context-menu-device', 'toolbar',
                             'toolbar-device', 'menubar', 'menubar-device',
                             'context-menu-cover-browser'))

    def genesis(self):
        try:
            from calibre.gui2.library.alternate_views import GridView
            GridView.wheelEvent = _smooth_wheel_event
        except Exception:
            import traceback
            traceback.print_exc()
