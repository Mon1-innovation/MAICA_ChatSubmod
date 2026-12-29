# -*- coding: utf-8 -*-
import errno
import subprocess
import sys


_MAC_DIALOG = """on run argv
    try
        set chosenFile to choose file with prompt (item 1 of argv) of type {"public.image"}
        return POSIX path of chosenFile
    on error number -128
        return ""
    end try
end run"""


def _dialog(command):
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, _ = process.communicate()
    if process.returncode == 1 and command[0] in ("zenity", "kdialog"):
        return u""  # User cancelled. Do not open another picker.
    if process.returncode:
        raise RuntimeError("{} exited with status {}".format(command[0], process.returncode))
    # Remove the dialog's line terminator only. Spaces are valid in filenames.
    if output.endswith(b"\n"):
        output = output[:-1]
    return output.decode("utf-8")


def select_file(title=None, file_types=None):
    """Choose an MVista image. Cancellation returns an empty Unicode string."""
    title = title or u"Select an image"
    if sys.platform == "win32":
        return _select_windows_file(title, file_types)

    # Pass the prompt as an argument, including on Ren'Py 6's Python 2.
    if not isinstance(title, bytes):
        title = title.encode("utf-8")
    if sys.platform == "darwin":
        return _dialog(["/usr/bin/osascript", "-e", _MAC_DIALOG, title])
    if sys.platform.startswith("linux"):
        images = "*.png *.jpg *.jpeg *.webp *.gif *.bmp *.PNG *.JPG *.JPEG *.WEBP *.GIF *.BMP"
        for command in (
            ["zenity", "--file-selection", "--title", title, "--file-filter", images],
            ["kdialog", "--title", title, "--getopenfilename", ".", images],
        ):
            try:
                return _dialog(command)
            except OSError as error:
                if error.errno != errno.ENOENT:
                    raise
        raise RuntimeError("Install zenity or kdialog to select images")
    raise RuntimeError("Unsupported desktop platform: {}".format(sys.platform))


def _build_filter_string(file_types):
    """
    构建文件过滤字符串

    Args:
        file_types (list): 文件类型列表，格式为 [('描述', '扩展名'), ...]
                          例如: [('文本文件', '*.txt'), ('所有文件', '*.*')]

    Returns:
        str: Windows文件对话框所需的过滤字符串
    """
    filter_str = u""
    for description, extension in file_types:
        filter_str += description + u"\0" + extension + u"\0"
    return filter_str


def _select_windows_file(title, file_types):
    import ctypes
    from ctypes import wintypes

    class OPENFILENAME(ctypes.Structure):
        _fields_ = [
            ('lStructSize', wintypes.DWORD),
            ('hwndOwner', wintypes.HWND),
            ('hInstance', wintypes.HINSTANCE),
            ('lpstrFilter', wintypes.LPCWSTR),
            ('lpstrCustomFilter', wintypes.LPWSTR),
            ('nMaxCustFilter', wintypes.DWORD),
            ('nFilterIndex', wintypes.DWORD),
            ('lpstrFile', wintypes.LPWSTR),
            ('nMaxFile', wintypes.DWORD),
            ('lpstrFileTitle', wintypes.LPWSTR),
            ('nMaxFileTitle', wintypes.DWORD),
            ('lpstrInitialDir', wintypes.LPCWSTR),
            ('lpstrTitle', wintypes.LPCWSTR),
            ('Flags', wintypes.DWORD),
            ('nFileOffset', wintypes.WORD),
            ('nFileExtension', wintypes.WORD),
            ('lpstrDefExt', wintypes.LPCWSTR),
            ('lCustData', wintypes.LPARAM),
            ('lpfnHook', wintypes.LPVOID),
            ('lpTemplateName', wintypes.LPCWSTR),
            ('pvReserved', wintypes.LPVOID),
            ('dwReserved', wintypes.DWORD),
            ('FlagsEx', wintypes.DWORD),
        ]

    if file_types is None:
        file_types = [(u"所有文件", u"*.*"), (u"文本文件", u"*.txt")]

    buffer = ctypes.create_unicode_buffer(260)
    ofn = OPENFILENAME()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAME)
    ofn.lpstrFile = ctypes.cast(buffer, wintypes.LPWSTR)
    ofn.nMaxFile = 260
    ofn.lpstrFilter = _build_filter_string(file_types)
    ofn.lpstrTitle = title
    ofn.Flags = 0x00001000

    if ctypes.windll.comdlg32.GetOpenFileNameW(ctypes.byref(ofn)):
        return buffer.value
    return u""
