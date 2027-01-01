"""A picture of the game's window and nothing else.

A game under Proton is an X window, which Steam marks with its app id. Its contents can be read
even when it is covered or another monitor has the focus. There is no fall back to the screen."""

import ctypes
import ctypes.util
import struct
import zlib

from folders import APP_ID

CLASS = f"steam_app_{APP_ID}"


class CaptureError(Exception):
    pass


class Attributes(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int), ("width", ctypes.c_int), ("height", ctypes.c_int),
                ("rest", ctypes.c_byte * 256)]


class Image(ctypes.Structure):
    _fields_ = [("width", ctypes.c_int), ("height", ctypes.c_int), ("xoffset", ctypes.c_int),
                ("format", ctypes.c_int), ("data", ctypes.c_void_p), ("byte_order", ctypes.c_int),
                ("bitmap_unit", ctypes.c_int), ("bitmap_bit_order", ctypes.c_int),
                ("bitmap_pad", ctypes.c_int), ("depth", ctypes.c_int), ("bytes_per_line", ctypes.c_int),
                ("bits_per_pixel", ctypes.c_int)]


HANDLER = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)
# An X error would otherwise end the whole program, as when the window closes under us.
IGNORE = HANDLER(lambda display, event: 0)


def xlib():
    x = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
    window, pointer, number = ctypes.c_ulong, ctypes.c_void_p, ctypes.c_int
    for name, answer, asks in (
            ("XOpenDisplay", pointer, [ctypes.c_char_p]), ("XCloseDisplay", number, [pointer]),
            ("XDefaultRootWindow", window, [pointer]),
            ("XInternAtom", window, [pointer, ctypes.c_char_p, number]),
            ("XGetWindowProperty", number, [pointer, window, window, ctypes.c_long, ctypes.c_long, number,
                                            window, pointer, pointer, pointer, pointer, pointer]),
            ("XGetWindowAttributes", number, [pointer, window, pointer]),
            ("XGetImage", ctypes.POINTER(Image), [pointer, window, number, number, ctypes.c_uint,
                                                  ctypes.c_uint, window, number]),
            ("XDestroyImage", number, [pointer]), ("XFree", number, [pointer]),
            ("XSync", number, [pointer, number]), ("XSetErrorHandler", pointer, [HANDLER])):
        function = getattr(x, name)
        function.restype, function.argtypes = answer, asks
    return x


def prop(x, display, window, name):
    """A window property: a list of numbers for 32 bit ones, otherwise bytes."""
    kind, form, count, left = ctypes.c_ulong(), ctypes.c_int(), ctypes.c_ulong(), ctypes.c_ulong()
    data = ctypes.c_void_p()
    status = x.XGetWindowProperty(display, window, x.XInternAtom(display, name, 0), 0, 4096, 0, 0,
                                  ctypes.byref(kind), ctypes.byref(form), ctypes.byref(count),
                                  ctypes.byref(left), ctypes.byref(data))
    if status or not data:
        return b""
    try:
        if form.value == 32:  # Xlib hands these over as longs
            return list((ctypes.c_ulong * count.value).from_address(data.value))
        return ctypes.string_at(data, count.value)
    finally:
        x.XFree(data)


def game_window(x, display, wanted=CLASS):
    """The game's biggest window as (window, width, height), or None."""
    found = []
    for window in prop(x, display, x.XDefaultRootWindow(display), b"_NET_CLIENT_LIST"):
        if wanted.encode() not in prop(x, display, window, b"WM_CLASS").split(b"\0"):
            continue
        attributes = Attributes()
        if x.XGetWindowAttributes(display, window, ctypes.byref(attributes)):
            found.append((attributes.width * attributes.height, window, attributes.width, attributes.height))
    return max(found)[1:] if found else None


def png(width, height, pixels, stride):
    """pixels are blue, green, red and one unused byte, rows stride bytes apart."""
    rows = bytearray()
    for line in range(height):
        row = pixels[line * stride:line * stride + width * 4]
        rgb = bytearray(width * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = row[2::4], row[1::4], row[0::4]
        rows.append(0)  # no filter
        rows += rgb

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 4)) + chunk(b"IEND", b""))


def shot(wanted=CLASS):
    """The game's window as PNG bytes."""
    x = xlib()
    display = x.XOpenDisplay(None)
    if not display:
        raise CaptureError("No X display, so the game's window cannot be read.")
    try:
        x.XSetErrorHandler(IGNORE)
        window = game_window(x, display, wanted)
        if not window:
            raise CaptureError("The game's window was not found. Is the game running?")
        identity, width, height = window
        image = x.XGetImage(display, identity, 0, 0, width, height, ctypes.c_ulong(-1).value, 2)
        x.XSync(display, 0)
        if not image:
            raise CaptureError("The game's window could not be read. Is it minimised?")
        try:
            found = image.contents
            if found.bits_per_pixel != 32:
                raise CaptureError("The game's window has a colour format this cannot save.")
            pixels = ctypes.string_at(found.data, found.bytes_per_line * found.height)
            return png(found.width, found.height, pixels, found.bytes_per_line)
        finally:
            x.XDestroyImage(image)
    finally:
        x.XCloseDisplay(display)
