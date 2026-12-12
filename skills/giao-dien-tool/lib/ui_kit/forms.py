# -*- coding: utf-8 -*-
"""Các mẫu xử lý form: đọc số, báo lỗi ô nhập, dòng trạng thái, mục thu gọn, thông báo nhanh.

    from ui_kit import forms
    checker = forms.Validator(status_text, apply_button)
    value = checker.number(spacing_box, minimum=0, exclusive_minimum=True)
    if checker.ok:
        checker.status(L(u'Ready.', u'Sẵn sàng.'))
    else:
        checker.error(L(u'Enter valid numbers in mm.', u'Nhập số hợp lệ, đơn vị mm.'))
"""
import System
from System.Globalization import CultureInfo, NumberStyles
from System.Windows import Visibility, Thickness
from System.Windows.Media import Brushes, Color, SolidColorBrush

from ui_kit import styles

ERROR_BRUSH = Brushes.Firebrick
MUTED_BRUSH = SolidColorBrush(Color.FromRgb(0x66, 0x70, 0x85))
SUCCESS_BRUSH = SolidColorBrush(Color.FromRgb(0x1E, 0x7B, 0x4A))

CHEVRON_COLLAPSED = u'▸'   # ▸
CHEVRON_EXPANDED = u'▾'    # ▾


def parse_number(text):
    """Số từ chữ người dùng gõ: chấp nhận dấu phẩy hoặc chấm, không phụ thuộc Regional settings.
    Trả về float, hoặc None khi không hợp lệ."""
    value = (text or u'').strip().replace(u',', u'.')
    if not value:
        return None
    ok, number = System.Double.TryParse(value, NumberStyles.Float, CultureInfo.InvariantCulture)
    if not ok or System.Double.IsNaN(number) or System.Double.IsInfinity(number):
        return None
    return float(number)


def format_number(value, decimals=3):
    """Hiển thị số gọn: 1200 -> '1200', 0.25 -> '0.25'."""
    text = (u'%.' + str(decimals) + u'f') % value
    if u'.' in text:
        text = text.rstrip(u'0').rstrip(u'.')
    return text if text not in (u'-0', u'') else u'0'


class Validator(object):
    """Kiểm tra một lượt các ô nhập rồi bật / tắt nút chính.

    Ô sai: viền Firebrick; dòng trạng thái chữ Firebrick; nút chính bị tắt.
    Ô đúng: trả lại viền mặc định (lưu từ lúc tạo, không gán cứng màu)."""

    def __init__(self, status_text=None, main_button=None):
        self._status = status_text
        self._button = main_button
        self._defaults = {}
        self.ok = True

    def begin(self):
        """Gọi đầu mỗi lượt kiểm tra."""
        self.ok = True
        return self

    def mark(self, box, valid):
        key = id(box)
        if key not in self._defaults:
            self._defaults[key] = box.BorderBrush
        box.BorderBrush = self._defaults[key] if valid else ERROR_BRUSH
        if not valid:
            self.ok = False
        return valid

    def number(self, box, minimum=None, maximum=None, exclusive_minimum=False, integer=False):
        """Đọc số của một TextBox; đánh dấu đỏ khi sai. Trả về float (hoặc int) hay None."""
        value = parse_number(box.Text)
        valid = value is not None
        if valid and integer:
            valid = abs(value - round(value)) < 1e-9
            value = int(round(value)) if valid else None
        if valid and minimum is not None:
            valid = value > minimum if exclusive_minimum else value >= minimum
        if valid and maximum is not None:
            valid = value <= maximum
        self.mark(box, valid)
        return value if valid else None

    def status(self, text, success=False):
        """Trạng thái bình thường: chữ Muted (hoặc xanh khi xong việc), bật nút chính nếu mọi ô đúng."""
        if self._status is not None:
            self._status.Text = text or u''
            self._status.Foreground = SUCCESS_BRUSH if success else MUTED_BRUSH
        if self._button is not None:
            self._button.IsEnabled = self.ok
        return self.ok

    def error(self, text):
        """Báo lỗi: chữ Firebrick, tắt nút chính. Nêu đơn vị trong câu báo lỗi."""
        self.ok = False
        if self._status is not None:
            self._status.Text = text or u''
            self._status.Foreground = ERROR_BRUSH
        if self._button is not None:
            self._button.IsEnabled = False
        return False


class Collapsible(object):
    """Mục tùy chọn thu gọn (mặc định đóng): nút SectionToggle có tiêu đề + tóm tắt Muted + mũi tên.

    toggle: Button (Style SectionToggle); body: phần thân (Visibility="Collapsed" trong XAML);
    summary: TextBlock tóm tắt, chỉ hiện khi đang thu gọn; chevron: TextBlock ▸ / ▾."""

    def __init__(self, toggle, body, chevron, summary=None, expanded=False, on_change=None):
        self._body = body
        self._chevron = chevron
        self._summary = summary
        self._on_change = on_change
        toggle.Click += lambda sender, args: self.set_expanded(not self.expanded)
        self.set_expanded(expanded)

    @property
    def expanded(self):
        return self._body.Visibility == Visibility.Visible

    def set_expanded(self, expanded):
        self._body.Visibility = Visibility.Visible if expanded else Visibility.Collapsed
        if self._summary is not None:
            self._summary.Visibility = Visibility.Collapsed if expanded else Visibility.Visible
        self._chevron.Text = CHEVRON_EXPANDED if expanded else CHEVRON_COLLAPSED
        if self._on_change is not None:
            self._on_change(expanded)

    def set_summary(self, parts):
        """Tóm tắt các tùy chọn, nối bằng ' · '."""
        if self._summary is not None:
            self._summary.Text = u' · '.join(part for part in parts if part)


def selection_text(count, L):
    """Chữ cho nút Pick: '{n} selected' / 'Not selected' (không liệt kê Id)."""
    if count:
        return L(u'{0} selected', u'Đã chọn {0}').format(count)
    return L(u'Not selected', u'Chưa chọn')


_NOTICE_KEY = 'ui_kit.notice'


def notify(message, seconds=2.5):
    """Thông báo nhỏ cạnh con trỏ chuột, tự tắt (ví dụ 'Copied'). Đóng bằng animation WPF,
    không dùng timer Python (timer chạy sau khi pyRevit đã kết thúc script)."""
    from System.Windows.Controls import ToolTip
    from System.Windows.Controls.Primitives import PlacementMode
    from System.Windows.Media.Animation import BooleanAnimationUsingKeyFrames, DiscreteBooleanKeyFrame, KeyTime
    domain = System.AppDomain.CurrentDomain
    previous = domain.GetData(_NOTICE_KEY)
    if previous is not None:
        try:
            previous.BeginAnimation(ToolTip.IsOpenProperty, None)
            previous.IsOpen = False
        except Exception:
            pass
    tip = ToolTip()
    tip.Content = message
    tip.Placement = PlacementMode.MousePoint
    tip.HorizontalOffset = 12
    tip.VerticalOffset = 16
    tip.StaysOpen = True
    tip.IsHitTestVisible = False
    tip.Focusable = False
    tip.FontSize = 13
    tip.Padding = Thickness(12, 6, 12, 6)
    tip.Background = styles.brush(styles.COLORS['notice_bg'])
    tip.Foreground = styles.brush(styles.COLORS['notice_text'])
    tip.BorderBrush = styles.brush(styles.COLORS['notice_text'])
    tip.BorderThickness = Thickness(1)
    tip.IsOpen = True
    animation = BooleanAnimationUsingKeyFrames()
    animation.KeyFrames.Add(DiscreteBooleanKeyFrame(True, KeyTime.FromTimeSpan(System.TimeSpan.Zero)))
    animation.KeyFrames.Add(DiscreteBooleanKeyFrame(False, KeyTime.FromTimeSpan(System.TimeSpan.FromSeconds(seconds))))
    domain.SetData(_NOTICE_KEY, tip)
    tip.BeginAnimation(ToolTip.IsOpenProperty, animation)
