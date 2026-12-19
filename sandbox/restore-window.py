"""Minimal Windows restore experiment; no input, screen capture or permission changes."""
import argparse
import ctypes as c
from ctypes import wintypes as w
import time

u = c.WinDLL("user32", use_last_error=True)
def bind(name, result, *args):
    f = getattr(u, name)
    f.restype, f.argtypes = result, args
    return f

is_window = bind("IsWindow", w.BOOL, w.HWND)
is_iconic = bind("IsIconic", w.BOOL, w.HWND)
is_visible = bind("IsWindowVisible", w.BOOL, w.HWND)
window_pid = bind("GetWindowThreadProcessId", w.DWORD, w.HWND, c.POINTER(w.DWORD))
get_title = bind("GetWindowTextW", c.c_int, w.HWND, w.LPWSTR, c.c_int)
restore = bind("ShowWindowAsync", w.BOOL, w.HWND, c.c_int)
focus = bind("SetForegroundWindow", w.BOOL, w.HWND)
foreground = bind("GetForegroundWindow", w.HWND)

def matches(hwnd, pid, title):
    owner = w.DWORD()
    buf = c.create_unicode_buffer(512)
    return (is_window(hwnd) and window_pid(hwnd, c.byref(owner))
            and owner.value == pid and get_title(hwnd, buf, len(buf))
            and buf.value == title)

def visible(hwnd):
    return bool(is_visible(hwnd) and not is_iconic(hwnd))

def wait_for(condition, limit=1.5):
    deadline = time.monotonic() + limit
    while not condition():
        if time.monotonic() >= deadline:
            return False
        time.sleep(.05)
    return True

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--hwnd", required=True, type=int)
    p.add_argument("--pid", required=True, type=int)
    p.add_argument("--title", required=True)
    p.add_argument("--inspect-only", action="store_true")
    p.add_argument("--restore-only", action="store_true")
    a = p.parse_args()
    same = lambda: matches(a.hwnd, a.pid, a.title)
    if a.hwnd <= 0 or a.pid <= 0 or not same():
        print("Stopped: exact window identity did not match.")
        return 2
    if a.inspect_only:
        print(f"Match: visible={visible(a.hwnd)}, foreground={foreground() == a.hwnd}")
        return 0
    if not visible(a.hwnd):
        if not is_iconic(a.hwnd) or not restore(a.hwnd, 9):  # SW_RESTORE
            print("Stopped: Windows did not accept restore for that minimized window.")
            return 3
        if not wait_for(lambda: not same() or visible(a.hwnd)):
            print("Stopped: window stayed minimized after one request.")
            return 3
    if not same() or not visible(a.hwnd):
        print("Stopped: the window changed or is not visible.")
        return 4
    if a.restore_only:
        print("Verified visible. Focus must be verified after clicking the intended control.")
        return 0
    if foreground() != a.hwnd:
        focus(a.hwnd)  # Do not circumvent Windows foreground restrictions.
    if not wait_for(lambda: not same() or foreground() == a.hwnd) or not same() or not visible(a.hwnd):
        print("Restored, but Windows did not verify foreground focus. Stop.")
        return 5
    print("Verified: exact window is visible and foreground.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

