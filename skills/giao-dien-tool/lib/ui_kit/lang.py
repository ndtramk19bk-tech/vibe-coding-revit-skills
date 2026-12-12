# -*- coding: utf-8 -*-
"""Song ngữ Anh / Việt cho chữ hiển thị.

    from ui_kit.lang import L
    label.Text = L(u'Spacing', u'Khoảng cách')

Ngôn ngữ lưu ở %APPDATA%\\<APP_NAME>\\language.txt ('en' hoặc 'vi').
Đổi APP_NAME một lần cho extension của bạn (set_app_name) trước khi dùng.
Chỉ dùng một ngôn ngữ: gọi set_language('en') hoặc set_language('vi') và bỏ qua file.
"""
import io
import os
import re

ENGLISH = 'en'
VIETNAMESE = 'vi'

_state = {'app': 'MyRevitTools', 'language': None}


def set_app_name(name):
    """Tên thư mục lưu cài đặt (ví dụ tên extension). Gọi một lần lúc khởi động tool."""
    _state['app'] = name or 'MyRevitTools'
    _state['language'] = None


def _language_file():
    base = os.environ.get('APPDATA') or os.path.expanduser('~')
    return os.path.join(base, _state['app'], 'language.txt')


def current_language():
    if _state['language'] is None:
        value = ENGLISH
        try:
            with io.open(_language_file(), 'r', encoding='utf-8-sig') as handle:
                if handle.read().strip().lower() == VIETNAMESE:
                    value = VIETNAMESE
        except Exception:
            pass
        _state['language'] = value
    return _state['language']


def set_language(language, save=True):
    value = VIETNAMESE if language == VIETNAMESE else ENGLISH
    _state['language'] = value
    if not save:
        return
    try:
        path = _language_file()
        if not os.path.isdir(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with io.open(path, 'w', encoding='utf-8') as handle:
            handle.write(u'%s' % value)
    except Exception:
        pass


def is_vietnamese():
    return current_language() == VIETNAMESE


def L(english, vietnamese):
    """Chữ theo ngôn ngữ hiện tại. Luôn truyền chuỗi u'' (IronPython 2.7)."""
    return vietnamese if is_vietnamese() else english


_ATTRIBUTE = re.compile(r'\b(Text|Content|Header|ToolTip|Title)="([^"{][^"]*)"')


def localize_xaml(xaml, table):
    """Dịch các chuỗi cố định trong XAML (Text, Content, Header, ToolTip, Title) theo bảng
    {u'English': u'Tiếng Việt'}. Không đụng binding ({...}). Tiếng Anh: trả nguyên xaml."""
    if not is_vietnamese() or not table:
        return xaml

    def replace(match):
        value = table.get(match.group(2))
        if value is None:
            return match.group(0)
        value = value.replace(u'&', u'&amp;').replace(u'"', u'&quot;').replace(u'<', u'&lt;')
        return u'%s="%s"' % (match.group(1), value)

    return _ATTRIBUTE.sub(replace, xaml)
