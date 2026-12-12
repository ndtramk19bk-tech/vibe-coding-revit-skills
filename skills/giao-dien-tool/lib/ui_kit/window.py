# -*- coding: utf-8 -*-
"""Khung cửa sổ: tạo cửa sổ từ XAML, thanh tiêu đề (tiêu đề, nút ⓘ hướng dẫn, nút đóng),
kéo cửa sổ, owner là cửa sổ Revit, lưu / khôi phục vị trí, phím Esc.

Nút đóng, phím Esc và nút chính đều chỉ gọi window.Close(): lưu vị trí / cài đặt trong sự kiện
window.Closing để không cách đóng nào bị sót.

    from ui_kit import window as uiw
    win = uiw.create(WINDOW_XAML, title=L(u'My Tool', u'Tool của tôi'),
                     help_text=L(HELP_EN, HELP_VI), left=state.left, top=state.top)
    find = uiw.finder(win)
    ...
    win.Closing += lambda s, e: save_state(win)   # lưu Left / Top ở đây
    win.ShowDialog()

XAML cần: Border x:Name="TitleBar" ở hàng 0 và Button x:Name="closeButton" trong đó
(xem templates/). Nếu XAML không có TitleBar, create() tự bọc nội dung vào khung chuẩn.
"""
import System
from System.Windows import (CornerRadius, FontWeights, FrameworkElement, GridLength, GridUnitType,
                            HorizontalAlignment, SystemParameters, TextTrimming, TextWrapping, Thickness,
                            VerticalAlignment, WindowStartupLocation, WindowStyle)
from System.Windows.Controls import (Border, Button, ColumnDefinition, Grid, Orientation, Panel,
                                     RowDefinition, StackPanel, TextBlock, ToolTip, ToolTipService)
from System.Windows.Controls.Primitives import PlacementMode
from System.Windows.Data import Binding
from System.Windows.Input import Key, MouseButtonState
from System.Windows.Interop import WindowInteropHelper
from System.Windows.Markup import XamlReader
from System.Windows.Media import Brushes, Colors, FontFamily, VisualTreeHelper
from System.Windows.Media.Effects import DropShadowEffect

from ui_kit import styles
from ui_kit.lang import L

HEADER_HEIGHT = 40.0
INFO_GLYPH = u'\u24D8'   # ⓘ
_INFO_KEY = 'ui_kit.infoButton'
C = styles.COLORS


# ---------------------------------------------------------------- tạo cửa sổ

def create(xaml, title=None, help_text=None, left=None, top=None, owner_revit=True, footer=None,
           translations=None):
    """Window từ chuỗi XAML: chèn style (marker <!--UI_STYLES-->), dịch chữ cố định, gắn header,
    owner Revit, vị trí. Không Topmost: cửa sổ nằm trên Revit nhưng không che ứng dụng khác."""
    from ui_kit.lang import localize_xaml
    window = XamlReader.Parse(localize_xaml(styles.apply(xaml), translations))
    window.Topmost = False
    if title:
        window.Title = title
    if owner_revit:
        set_revit_owner(window)
    apply_header(window, help_text, footer)
    close_on_escape(window)
    restore_position(window, left, top)
    return window


def finder(window):
    """find('name', Type) -> control; lỗi rõ ràng khi XAML thiếu x:Name."""
    def find(name, expected_type=None):
        control = window.FindName(name)
        if control is None or (expected_type is not None and not isinstance(control, expected_type)):
            raise System.InvalidOperationException('UI control not found: ' + name)
        return control
    return find


def set_revit_owner(window):
    """Cửa sổ luôn nằm trên cửa sổ Revit, thu nhỏ cùng Revit."""
    try:
        handle = System.Diagnostics.Process.GetCurrentProcess().MainWindowHandle
        if handle != System.IntPtr.Zero:
            WindowInteropHelper(window).Owner = handle
    except Exception:
        pass


def restore_position(window, left, top):
    """Đặt lại vị trí đã lưu; nếu vị trí nằm ngoài các màn hình hiện có (đổi màn hình,
    tháo màn hình phụ) thì đặt giữa màn hình chính."""
    try:
        screen_left = SystemParameters.VirtualScreenLeft
        screen_top = SystemParameters.VirtualScreenTop
        screen_right = screen_left + SystemParameters.VirtualScreenWidth
        screen_bottom = screen_top + SystemParameters.VirtualScreenHeight
        if (left is not None and top is not None and
                screen_left <= left <= screen_right - 120 and screen_top <= top <= screen_bottom - 60):
            window.WindowStartupLocation = WindowStartupLocation.Manual
            window.Left = left
            window.Top = top
            return
    except Exception:
        pass
    window.WindowStartupLocation = WindowStartupLocation.CenterScreen


def close_on_escape(window, on_close=None):
    """Esc đóng cửa sổ (như nút đóng). on_close: hàm gọi thay cho window.Close().
    Dùng KeyDown (không Preview): Esc trong ComboBox đang mở chỉ đóng danh sách thả."""
    def key_down(sender, args):
        if args.Key == Key.Escape:
            args.Handled = True
            (on_close or window.Close)()
    window.KeyDown += key_down


def drag(window, args):
    try:
        if args.LeftButton == MouseButtonState.Pressed:
            window.DragMove()
    except Exception:
        pass


# ---------------------------------------------------------------- header

def apply_header(window, help_text=None, footer=None):
    """Header chuẩn: tiêu đề chữ Light 14, các nút phụ (nếu có), nút ⓘ (tooltip hướng dẫn),
    nút 'close' / 'đóng'. footer: chữ nhỏ dưới cùng (ví dụ thông tin liên hệ), tùy chọn."""
    title_bar = window.FindName('TitleBar')
    if not isinstance(title_bar, Border):
        title_bar = _wrap_window(window)
        close_button = Button()
    else:
        close_button = _find_close_button(window)
        if close_button is None:
            close_button = Button()
    auxiliary = _auxiliary_elements(title_bar, close_button)
    _detach(close_button)
    for element in auxiliary:
        _detach(element)
    close_button.Click += lambda sender, args: window.Close()

    title_bar.Height = HEADER_HEIGHT
    title_bar.Background = styles.brush(C['frame'])
    title_bar.CornerRadius = CornerRadius(14, 14, 0, 0)
    _style_close_button(close_button)
    title_bar.Child = _header_grid(window, help_text, close_button, auxiliary)
    title_bar.MouseLeftButtonDown += lambda sender, args: drag(window, args)
    if footer:
        _add_footer(window, title_bar, footer)


def set_help(window, help_text):
    """Đổi nội dung hướng dẫn của nút ⓘ (ví dụ khi đổi ngôn ngữ)."""
    info = window.Resources[_INFO_KEY] if window.Resources.Contains(_INFO_KEY) else None
    if info is None:
        return
    info.ToolTip = _help_tooltip(help_text) if help_text else None
    info.Visibility = System.Windows.Visibility.Visible if help_text else System.Windows.Visibility.Collapsed


def _header_grid(window, help_text, close_button, auxiliary):
    grid = Grid()
    grid.Margin = Thickness(16, 0, 10, 0)
    for width in ('auto', 'star', 'auto', 36, 58):
        column = ColumnDefinition()
        column.Width = (GridLength.Auto if width == 'auto' else
                        GridLength(1, GridUnitType.Star) if width == 'star' else GridLength(width))
        grid.ColumnDefinitions.Add(column)

    title = TextBlock()
    title.FontFamily = FontFamily('Segoe UI')
    title.FontSize = 14
    title.FontWeight = FontWeights.Light
    title.Foreground = styles.brush(C['header_text'])
    title.VerticalAlignment = VerticalAlignment.Center
    title.TextTrimming = TextTrimming.CharacterEllipsis
    title.MaxWidth = 360
    binding = Binding('Title')
    binding.Source = window
    title.SetBinding(TextBlock.TextProperty, binding)
    grid.Children.Add(title)

    if auxiliary:
        panel = StackPanel()
        panel.Orientation = Orientation.Horizontal
        panel.VerticalAlignment = VerticalAlignment.Center
        panel.Margin = Thickness(0, 0, 6, 0)
        for element in auxiliary:
            element.Margin = Thickness(4, 0, 0, 0)
            panel.Children.Add(element)
        Grid.SetColumn(panel, 2)
        grid.Children.Add(panel)

    info = _info_button(help_text)
    window.Resources[_INFO_KEY] = info
    Grid.SetColumn(info, 3)
    grid.Children.Add(info)
    Grid.SetColumn(close_button, 4)
    grid.Children.Add(close_button)
    return grid


def _info_button(help_text):
    glyph = TextBlock()
    glyph.Text = INFO_GLYPH
    glyph.FontFamily = FontFamily('Segoe UI Symbol')
    glyph.FontSize = 16
    glyph.Foreground = styles.brush(C['header_text'])
    glyph.HorizontalAlignment = HorizontalAlignment.Center
    glyph.VerticalAlignment = VerticalAlignment.Center
    button = Button()
    button.Width = 32
    button.Height = 32
    button.Content = glyph
    button.Focusable = False
    button.Style = styles.header_button_style()
    if help_text:
        button.ToolTip = _help_tooltip(help_text)
    else:
        button.Visibility = System.Windows.Visibility.Collapsed
    ToolTipService.SetInitialShowDelay(button, 120)
    ToolTipService.SetBetweenShowDelay(button, 0)
    ToolTipService.SetShowDuration(button, 60000)
    return button


def _help_tooltip(help_text):
    block = TextBlock()
    block.Text = L(u'HOW TO USE', u'HƯỚNG DẪN') + u'\n\n' + (help_text or u'')
    block.FontFamily = FontFamily('Segoe UI')
    block.FontSize = 12.5
    block.Foreground = styles.brush(C['text'])
    block.TextWrapping = TextWrapping.Wrap
    block.LineHeight = 20
    block.MaxWidth = 420
    shadow = DropShadowEffect()
    shadow.BlurRadius = 12
    shadow.ShadowDepth = 2
    shadow.Opacity = 0.2
    shadow.Color = Colors.Black
    surface = Border()
    surface.Background = Brushes.White
    surface.BorderBrush = styles.brush(C['tooltip_border'])
    surface.BorderThickness = Thickness(1)
    surface.CornerRadius = CornerRadius(8)
    surface.Padding = Thickness(14, 11, 14, 12)
    surface.Effect = shadow
    surface.Child = block
    tip = ToolTip()
    tip.Content = surface
    tip.Background = Brushes.Transparent
    tip.BorderThickness = Thickness(0)
    tip.Padding = Thickness(0)
    tip.Placement = PlacementMode.Bottom
    return tip


def _style_close_button(button):
    button.Content = L(u'close', u'đóng')
    button.Width = 54
    button.MinWidth = 54
    button.Height = 32
    button.Margin = Thickness(0)
    button.HorizontalAlignment = HorizontalAlignment.Center
    button.VerticalAlignment = VerticalAlignment.Center
    button.FontFamily = FontFamily('Segoe UI')
    button.FontSize = 13
    button.FontWeight = FontWeights.Light
    button.Foreground = styles.brush(C['header_text'])
    button.Focusable = False
    button.Style = styles.header_button_style()
    button.ToolTip = L(u'Close this window', u'Đóng cửa sổ này')
    Grid.SetRow(button, 0)
    Grid.SetRowSpan(button, 1)
    Grid.SetColumnSpan(button, 1)


def _add_footer(window, title_bar, text):
    host = title_bar.Parent
    if not isinstance(host, Grid):
        return
    row = RowDefinition()
    row.Height = GridLength.Auto
    host.RowDefinitions.Add(row)
    block = TextBlock()
    block.Text = text
    block.FontFamily = FontFamily('Segoe UI')
    block.FontSize = 11
    block.Foreground = styles.brush(C['footer_text'])
    block.TextTrimming = TextTrimming.CharacterEllipsis
    block.Margin = Thickness(16, 0, 16, 5)
    Grid.SetRow(block, host.RowDefinitions.Count - 1)
    Grid.SetColumnSpan(block, max(1, host.ColumnDefinitions.Count))
    host.Children.Add(block)
    if window.SizeToContent == System.Windows.SizeToContent.Manual and window.Height > 0:
        window.Height += 22


def _wrap_window(window):
    """Bọc nội dung của một Window thường vào khung chuẩn (viền, header, mặt nền)."""
    original = window.Content
    window.Content = None
    window.WindowStyle = getattr(WindowStyle, 'None')
    window.AllowsTransparency = True
    window.Background = Brushes.Transparent
    root = Grid()
    first = RowDefinition()
    first.Height = GridLength(HEADER_HEIGHT)
    second = RowDefinition()
    second.Height = GridLength(1, GridUnitType.Star)
    root.RowDefinitions.Add(first)
    root.RowDefinitions.Add(second)
    title_bar = Border()
    root.Children.Add(title_bar)
    if isinstance(original, FrameworkElement):
        surface = Border()
        surface.Margin = Thickness(10, 0, 10, 10)
        surface.Padding = Thickness(14)
        surface.CornerRadius = CornerRadius(10)
        surface.Background = styles.brush(C['surface'])
        surface.BorderBrush = styles.brush(C['line'])
        surface.BorderThickness = Thickness(1)
        surface.Child = original
        Grid.SetRow(surface, 1)
        root.Children.Add(surface)
    frame = Border()
    frame.CornerRadius = CornerRadius(14)
    frame.Background = styles.brush(C['frame'])
    frame.BorderBrush = styles.brush(C['frame_border'])
    frame.BorderThickness = Thickness(1)
    frame.Child = root
    window.Content = frame
    return title_bar


def _find_close_button(window):
    for name in ('closeButton', 'btnClose'):
        button = window.FindName(name)
        if isinstance(button, Button):
            return button
    return None


def _auxiliary_elements(title_bar, close_button):
    """Các nút phụ trong TitleBar (Tag="HeaderAuxiliary" hoặc Button có nội dung) giữ lại,
    xếp bên trái nút ⓘ."""
    grid = title_bar.Child if title_bar is not None else None
    if not isinstance(grid, Grid):
        return []
    result = []
    for element in grid.Children:
        if not isinstance(element, FrameworkElement) or element == close_button:
            continue
        if isinstance(element, Button) and element.Content is not None:
            result.append(element)
        elif System.Convert.ToString(element.Tag) == 'HeaderAuxiliary':
            result.append(element)
    return sorted(result, key=lambda element: Grid.GetColumn(element))


def _detach(element):
    if element is None:
        return
    parent = VisualTreeHelper.GetParent(element) or getattr(element, 'Parent', None)
    if isinstance(parent, Panel):
        parent.Children.Remove(element)


def _visuals(root, expected_type):
    if root is None:
        return
    for index in range(VisualTreeHelper.GetChildrenCount(root)):
        child = VisualTreeHelper.GetChild(root, index)
        if isinstance(child, expected_type):
            yield child
        for nested in _visuals(child, expected_type):
            yield nested
