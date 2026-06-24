"""Capture a Tkinter window to PNG using the Win32 ``PrintWindow`` API.

Why not ``ImageGrab.grab(bbox)``? That grabs a *screen region*, so it captures
whatever happens to be in front of the window — unreliable, and it would leak
unrelated content from the user's desktop. ``PrintWindow`` asks the window to
render *its own* pixels into an off-screen bitmap, so we get a clean, exact
capture even if the window is occluded or positioned off-screen.

Windows-only (the assignment targets a local desktop app). Requires Pillow.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes

from PIL import Image

PW_RENDERFULLCONTENT = 0x00000002


def capture_tk_window(root, path: str) -> str:
    """Render ``root`` (a tk.Tk/Toplevel) to ``path`` as a PNG. Returns path."""
    root.update_idletasks()
    root.update()
    hwnd = root.winfo_id()  # on Windows this is the toplevel's HWND

    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32

    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width = rect.right - rect.left
    height = rect.bottom - rect.top
    if width <= 0 or height <= 0:
        raise RuntimeError("window has zero size; is it realised yet?")

    hwnd_dc = user32.GetWindowDC(hwnd)
    mem_dc = gdi32.CreateCompatibleDC(hwnd_dc)
    bitmap = gdi32.CreateCompatibleBitmap(hwnd_dc, width, height)
    gdi32.SelectObject(mem_dc, bitmap)

    # Render the window into our bitmap.
    user32.PrintWindow(hwnd, mem_dc, PW_RENDERFULLCONTENT)

    # Pull the bitmap bits out via GetDIBits as 32-bit BGRA, top-down.
    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD),
            ("biWidth", wintypes.LONG),
            ("biHeight", wintypes.LONG),
            ("biPlanes", wintypes.WORD),
            ("biBitCount", wintypes.WORD),
            ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD),
            ("biXPelsPerMeter", wintypes.LONG),
            ("biYPelsPerMeter", wintypes.LONG),
            ("biClrUsed", wintypes.DWORD),
            ("biClrImportant", wintypes.DWORD),
        ]

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = width
    bmi.biHeight = -height  # negative => top-down rows
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0  # BI_RGB

    buffer = ctypes.create_string_buffer(width * height * 4)
    gdi32.GetDIBits(mem_dc, bitmap, 0, height, buffer, ctypes.byref(bmi), 0)

    image = Image.frombuffer("RGB", (width, height), buffer, "raw", "BGRX", 0, 1)

    # Clean up GDI objects.
    gdi32.DeleteObject(bitmap)
    gdi32.DeleteDC(mem_dc)
    user32.ReleaseDC(hwnd, hwnd_dc)

    image.save(path)
    return path
