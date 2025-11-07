from Xlib.display import Display
from Xlib import X
import time


class OptimizedMouseControl:
    """Mouse control helper using python-xlib.

    Methods provided:
      - move_to_position(x, y)
      - get_current_position() -> (x, y)
      - left_click(), left_hold(), left_release()
      - right_click(), right_hold(), right_release()

    All methods are no-ops if X display can't be opened.
    """

    def __init__(self):
        try:
            self.display = Display()
        except Exception:
            self.display = None

    def move_to_position(self, target_x, target_y):
        if self.display is None:
            return
        root = self.display.screen().root
        root.warp_pointer(target_x, target_y)
        self.display.flush()

    def get_current_position(self):
        if self.display is None:
            return 0, 0
        qp = self.display.screen().root.query_pointer()
        return qp.root_x, qp.root_y

    # --- Click helpers -------------------------------------------------
    def _button_press(self, button):
        if self.display is None:
            return
        # Use XTEST to fake the input
        try:
            self.display.xtest_fake_input(X.ButtonPress, button)
            self.display.flush()
        except Exception:
            # If xtest isn't available, ignore silently
            pass

    def _button_release(self, button):
        if self.display is None:
            return
        try:
            self.display.xtest_fake_input(X.ButtonRelease, button)
            self.display.flush()
        except Exception:
            pass

    def left_click(self, delay=0.02):
        """Perform a left click (press+release). Optional small delay between events."""
        if self.display is None:
            return
        self._button_press(1)
        time.sleep(delay)
        self._button_release(1)

    def left_hold(self):
        """Press and hold left button (no release)."""
        if self.display is None:
            return
        self._button_press(1)

    def left_release(self):
        """Release left button."""
        if self.display is None:
            return
        self._button_release(1)

    def right_click(self, delay=0.02):
        """Perform a right click (press+release)."""
        if self.display is None:
            return
        self._button_press(3)
        time.sleep(delay)
        self._button_release(3)

    def right_hold(self):
        """Press and hold right button (no release)."""
        if self.display is None:
            return
        self._button_press(3)

    def right_release(self):
        """Release right button."""
        if self.display is None:
            return
        self._button_release(3)
"""

mCtrl.left_click()

mCtrl.left_release()
mCtrl.left_hold()

mCtrl.right_click()

mCtrl.right_hold()
mCtrl.right_release()

"""