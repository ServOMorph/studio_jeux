import ctypes
import sys
from ctypes import wintypes
from pathlib import Path

from PIL import Image

u = ctypes.windll.user32
g = ctypes.windll.gdi32
ctypes.windll.shcore.SetProcessDpiAwareness(2)
u.GetWindowDC.restype = wintypes.HDC
g.CreateCompatibleDC.restype = wintypes.HDC
g.CreateCompatibleBitmap.restype = wintypes.HBITMAP
g.CreateCompatibleDC.argtypes = [wintypes.HDC]
g.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
g.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
g.DeleteObject.argtypes = [wintypes.HGDIOBJ]
g.DeleteDC.argtypes = [wintypes.HDC]
u.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
u.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
g.GetDIBits.argtypes = [wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]


def fenetres(pid):
    trouvees = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visiter(h, _):
        p = wintypes.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u.IsWindowVisible(h):
            titre = ctypes.create_unicode_buffer(256)
            u.GetWindowTextW(h, titre, 256)
            if titre.value:
                trouvees.append((h, titre.value))
        return True

    u.EnumWindows(visiter, 0)
    return trouvees


def capturer(h, chemin):
    r = wintypes.RECT()
    u.GetWindowRect(h, ctypes.byref(r))
    w, ht = r.right - r.left, r.bottom - r.top
    dc = u.GetWindowDC(h)
    mem = g.CreateCompatibleDC(dc)
    bmp = g.CreateCompatibleBitmap(dc, w, ht)
    g.SelectObject(mem, bmp)
    u.PrintWindow(h, mem, 2)

    class BIH(ctypes.Structure):
        _fields_ = [("s", wintypes.DWORD), ("w", wintypes.LONG), ("h", wintypes.LONG), ("p", wintypes.WORD),
                    ("b", wintypes.WORD), ("c", wintypes.DWORD), ("si", wintypes.DWORD), ("x", wintypes.LONG),
                    ("y", wintypes.LONG), ("u", wintypes.DWORD), ("i", wintypes.DWORD)]

    bih = BIH(40, w, -ht, 1, 32, 0, 0, 0, 0, 0, 0)
    tampon = ctypes.create_string_buffer(w * ht * 4)
    g.GetDIBits(mem, bmp, 0, ht, tampon, ctypes.byref(bih), 0)
    Image.frombuffer("RGB", (w, ht), tampon, "raw", "BGRX", 0, 1).save(chemin)
    g.DeleteObject(bmp)
    g.DeleteDC(mem)
    u.ReleaseDC(h, dc)


if __name__ == "__main__":
    pid = int(sys.argv[1])
    print("ecran principal", u.GetSystemMetrics(0), u.GetSystemMetrics(1))
    for h, titre in fenetres(pid):
        r = wintypes.RECT()
        u.GetWindowRect(h, ctypes.byref(r))
        print("fenetre", titre, (r.left, r.top, r.right, r.bottom), "maximisee", bool(u.IsZoomed(h)),
              "dpi", u.GetDpiForWindow(h))
        if len(sys.argv) > 2:
            capturer(h, Path(sys.argv[2]))
        if len(sys.argv) > 3 and sys.argv[3] == "fermer":
            u.PostMessageW(h, 0x0010, 0, 0)
