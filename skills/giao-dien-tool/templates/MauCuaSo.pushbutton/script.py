# -*- coding: utf-8 -*-
"""Cửa sổ mẫu (modal) dùng ui_kit: đủ các thành phần chuẩn.

- Mục (SectionBorder) có tiêu đề, lưới số 2 ô / hàng, ComboBox, CheckBox, Radio dạng nút.
- Nút Pick + dòng 'Đã chọn n' (đóng cửa sổ, chọn trên model, mở lại).
- Mục Tùy chọn thu gọn (mặc định đóng) có tóm tắt.
- Dòng trạng thái + nút chính góc phải dưới; ô sai viền đỏ, nút chính tắt.
- Lưu vị trí cửa sổ và giá trị vào %APPDATA%\\<APP_NAME>\\MauCuaSo.json.

Chép thư mục này vào <ten>.extension/<Tab>.tab/<Panel>.panel/ và thư mục ui_kit vào
<ten>.extension/lib/. Đổi tên, chữ, logic theo tool của bạn.
"""
import io
import json
import os

from ui_kit import forms, lang, window as uiw  # noqa: F401  (ui_kit nạp các assembly WPF)
from ui_kit.lang import L

from System.Windows.Controls import Button, CheckBox, ComboBox, ComboBoxItem, RadioButton, TextBlock, TextBox
from Autodesk.Revit.UI import TaskDialog
from Autodesk.Revit.UI.Selection import ObjectType
from Autodesk.Revit.Exceptions import OperationCanceledException

uiapp = __revit__  # noqa: F821 - pyRevit cung cấp

lang.set_app_name('MyRevitTools')          # đổi thành tên extension của bạn
TITLE = L(u'Sample Tool', u'Tool mẫu')
TOOL_KEY = 'MauCuaSo'
DEFAULTS = {'spacing': 1200.0, 'offset': 0.0, 'count': 3, 'mode': 'auto', 'side': 'left',
            'tag': True, 'left': None, 'top': None}
ACTION_CANCEL, ACTION_APPLY, ACTION_PICK = 0, 1, 2

HELP = L(u'1. Pick the elements.\n'
         u'2. Enter the spacing and offset in mm.\n'
         u'3. Create: one Undo removes everything.',
         u'1. Chọn đối tượng.\n'
         u'2. Nhập khoảng cách và độ lệch, đơn vị mm.\n'
         u'3. Tạo: Undo một lần là trả lại như cũ.')

WINDOW_XAML = u'''<Window
    xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
    xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
    Title="Sample Tool" Width="430" SizeToContent="Height" WindowStartupLocation="Manual"
    ResizeMode="NoResize" WindowStyle="None" AllowsTransparency="True" Background="Transparent"
    FontFamily="Segoe UI" FontSize="12" UseLayoutRounding="True" TextOptions.TextFormattingMode="Display">
  <Window.Resources>
    <!--UI_STYLES-->
  </Window.Resources>

  <Border CornerRadius="14" Background="#D3DCE3" BorderBrush="#000000" BorderThickness="1">
    <Grid>
      <Grid.RowDefinitions>
        <RowDefinition Height="40" />
        <RowDefinition Height="Auto" />
      </Grid.RowDefinitions>

      <Border x:Name="TitleBar" Grid.Row="0" Background="#D3DCE3" CornerRadius="14,14,0,0">
        <Grid>
          <TextBlock Margin="14,0,0,0" VerticalAlignment="Center" FontSize="14" FontWeight="Light" Text="Sample Tool" />
          <Button x:Name="closeButton" Content="close" HorizontalAlignment="Right" />
        </Grid>
      </Border>

      <Border Grid.Row="1" Margin="10,0,10,10" Padding="14" CornerRadius="10" Background="#FAFAFA"
              BorderBrush="#D6D6D6" BorderThickness="1">
        <StackPanel>
          <Border Style="{StaticResource SectionBorder}" Margin="0,0,0,10">
            <StackPanel>
              <TextBlock x:Name="pickTitle" Style="{StaticResource SectionTitle}" Text="Elements" />
              <Grid>
                <Grid.ColumnDefinitions>
                  <ColumnDefinition Width="Auto" />
                  <ColumnDefinition Width="*" />
                </Grid.ColumnDefinitions>
                <Button x:Name="pickButton" Style="{StaticResource ModernButton}" MinWidth="110" Content="Pick" />
                <TextBlock x:Name="pickText" Grid.Column="1" Style="{StaticResource Muted}" Margin="10,0,0,0" Text="Not selected" />
              </Grid>
            </StackPanel>
          </Border>

          <Border Style="{StaticResource SectionBorder}" Margin="0,0,0,10">
            <StackPanel>
              <TextBlock x:Name="sizeTitle" Style="{StaticResource SectionTitle}" Text="Layout" />
              <Grid Margin="0,0,0,8">
                <Grid.ColumnDefinitions>
                  <ColumnDefinition Width="*" />
                  <ColumnDefinition Width="80" />
                  <ColumnDefinition Width="16" />
                  <ColumnDefinition Width="*" />
                  <ColumnDefinition Width="80" />
                </Grid.ColumnDefinitions>
                <Grid.RowDefinitions>
                  <RowDefinition Height="Auto" />
                  <RowDefinition Height="8" />
                  <RowDefinition Height="Auto" />
                </Grid.RowDefinitions>
                <TextBlock x:Name="spacingLabel" Style="{StaticResource Label}" Text="Spacing" />
                <TextBox x:Name="spacingBox" Grid.Column="1" Style="{StaticResource NumberBox}" />
                <TextBlock x:Name="offsetLabel" Grid.Column="3" Style="{StaticResource Label}" Text="Offset" />
                <TextBox x:Name="offsetBox" Grid.Column="4" Style="{StaticResource NumberBox}" />
                <TextBlock x:Name="countLabel" Grid.Row="2" Style="{StaticResource Label}" Text="Count" />
                <TextBox x:Name="countBox" Grid.Row="2" Grid.Column="1" Style="{StaticResource NumberBox}" />
                <TextBlock x:Name="modeLabel" Grid.Row="2" Grid.Column="3" Style="{StaticResource Label}" Text="Mode" />
                <ComboBox x:Name="modeCombo" Grid.Row="2" Grid.Column="4" Style="{StaticResource InputComboBox}" />
              </Grid>
              <UniformGrid Rows="1" Columns="2" Margin="0,0,0,8">
                <RadioButton x:Name="leftRadio" Style="{StaticResource SegmentRadio}" GroupName="side" Margin="0,0,4,0" Content="Left" />
                <RadioButton x:Name="rightRadio" Style="{StaticResource SegmentRadio}" GroupName="side" Margin="4,0,0,0" Content="Right" />
              </UniformGrid>
              <CheckBox x:Name="tagCheck" Style="{StaticResource TextCheckBox}" Content="Add tags" />
            </StackPanel>
          </Border>

          <Border Style="{StaticResource SectionBorder}" Margin="0,0,0,10">
            <StackPanel>
              <Button x:Name="optionsToggle" Style="{StaticResource SectionToggle}">
                <Grid>
                  <Grid.ColumnDefinitions>
                    <ColumnDefinition Width="Auto" />
                    <ColumnDefinition Width="*" />
                    <ColumnDefinition Width="Auto" />
                  </Grid.ColumnDefinitions>
                  <TextBlock x:Name="optionsTitle" Style="{StaticResource SectionTitle}" Margin="0" Text="Options" />
                  <TextBlock x:Name="optionsSummary" Grid.Column="1" Style="{StaticResource Muted}" Margin="10,0,8,0"
                             TextTrimming="CharacterEllipsis" TextWrapping="NoWrap" />
                  <TextBlock x:Name="optionsChevron" Grid.Column="2" FontSize="12" Foreground="#667085" VerticalAlignment="Center" Text="&#x25B8;" />
                </Grid>
              </Button>
              <StackPanel x:Name="optionsBody" Margin="0,10,0,0" Visibility="Collapsed">
                <TextBlock x:Name="optionsHint" Style="{StaticResource Muted}" Text="Less used settings go here." />
              </StackPanel>
            </StackPanel>
          </Border>

          <TextBlock x:Name="statusText" Style="{StaticResource Muted}" Margin="2,0,2,12" />
          <Button x:Name="applyButton" Style="{StaticResource PrimaryButton}" Content="Create" HorizontalAlignment="Right" />
        </StackPanel>
      </Border>
    </Grid>
  </Border>
</Window>'''


# ---------------------------------------------------------------- cài đặt

class State(object):
    def __init__(self):
        for name, value in DEFAULTS.items():
            setattr(self, name, value)
        self.action = ACTION_CANCEL
        self.element_ids = []


def _settings_path():
    base = os.environ.get('APPDATA') or os.path.expanduser('~')
    return os.path.join(base, 'MyRevitTools', TOOL_KEY + '.json')


def load_settings(state):
    try:
        with io.open(_settings_path(), 'r', encoding='utf-8') as handle:
            values = json.loads(handle.read())
    except Exception:
        return
    for name, default in DEFAULTS.items():
        value = values.get(name)
        if value is None:
            continue
        if isinstance(default, bool):
            if isinstance(value, bool):
                setattr(state, name, value)
        elif isinstance(default, (int, float)) or default is None:
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                setattr(state, name, value)
        elif isinstance(value, basestring):  # noqa: F821 - IronPython 2.7
            setattr(state, name, value)


def save_settings(state):
    try:
        path = _settings_path()
        if not os.path.isdir(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        values = dict((name, getattr(state, name)) for name in DEFAULTS)
        # ensure_ascii=False: tên có dấu / ký tự như ± không làm lỗi json của IronPython.
        text = json.dumps(values, indent=2, ensure_ascii=False)
        with io.open(path, 'w', encoding='utf-8') as handle:
            handle.write(u'%s' % text)
    except Exception:
        pass


# ---------------------------------------------------------------- cửa sổ

class ToolWindow(object):
    def __init__(self, state, uidoc):
        self._state = state
        self._uidoc = uidoc
        self._loading = True
        self._window = uiw.create(WINDOW_XAML, title=TITLE, help_text=HELP, left=state.left, top=state.top)
        find = uiw.finder(self._window)
        self._spacing = find('spacingBox', TextBox)
        self._offset = find('offsetBox', TextBox)
        self._count = find('countBox', TextBox)
        self._mode = find('modeCombo', ComboBox)
        self._left = find('leftRadio', RadioButton)
        self._right = find('rightRadio', RadioButton)
        self._tag = find('tagCheck', CheckBox)
        self._pick_text = find('pickText', TextBlock)
        self._apply = find('applyButton', Button)
        self._checker = forms.Validator(find('statusText', TextBlock), self._apply)
        self._options = forms.Collapsible(find('optionsToggle', Button), find('optionsBody'),
                                          find('optionsChevron', TextBlock), find('optionsSummary', TextBlock))
        self._translate(find)

        for key, english, vietnamese in (('auto', u'Auto', u'Tự động'), ('fixed', u'Fixed', u'Cố định')):
            item = ComboBoxItem()
            item.Content = L(english, vietnamese)
            item.Tag = key
            self._mode.Items.Add(item)
            if key == state.mode:
                self._mode.SelectedItem = item
        if self._mode.SelectedItem is None:
            self._mode.SelectedIndex = 0
        self._spacing.Text = forms.format_number(state.spacing)
        self._offset.Text = forms.format_number(state.offset)
        self._count.Text = u'%d' % state.count
        self._left.IsChecked = state.side == 'left'
        self._right.IsChecked = state.side != 'left'
        self._tag.IsChecked = state.tag
        self._pick_text.Text = forms.selection_text(len(state.element_ids), L)

        find('pickButton', Button).Click += lambda s, e: self._close(ACTION_PICK)
        self._apply.Click += lambda s, e: self._close(ACTION_APPLY)
        for box in (self._spacing, self._offset, self._count):
            box.TextChanged += lambda s, e: self._validate()
        self._mode.SelectionChanged += lambda s, e: self._validate()
        for control in (self._left, self._right, self._tag):
            control.Click += lambda s, e: self._validate()
        # Mọi cách đóng (close, Esc, nút chính) đều đi qua Closing: lưu vị trí ở đây.
        self._window.Closing += lambda s, e: self._remember()
        self._loading = False
        self._validate()

    def show_dialog(self):
        return self._window.ShowDialog()

    def _translate(self, find):
        find('pickTitle', TextBlock).Text = L(u'Elements', u'Đối tượng')
        find('pickButton', Button).Content = L(u'Pick', u'Chọn')
        find('sizeTitle', TextBlock).Text = L(u'Layout', u'Bố trí')
        find('spacingLabel', TextBlock).Text = L(u'Spacing', u'Khoảng cách')
        find('offsetLabel', TextBlock).Text = L(u'Offset', u'Độ lệch')
        find('countLabel', TextBlock).Text = L(u'Count', u'Số lượng')
        find('modeLabel', TextBlock).Text = L(u'Mode', u'Chế độ')
        self._left.Content = L(u'Left', u'Trái')
        self._right.Content = L(u'Right', u'Phải')
        self._tag.Content = L(u'Add tags', u'Thêm tag')
        find('optionsTitle', TextBlock).Text = L(u'Options', u'Tùy chọn')
        find('optionsHint', TextBlock).Text = L(u'Less used settings go here.', u'Các cài đặt ít dùng đặt ở đây.')
        self._apply.Content = L(u'Create', u'Tạo')

    def _validate(self):
        """Đọc mọi ô; ô sai viền đỏ, trạng thái đỏ và tắt nút chính."""
        if self._loading:
            return
        check = self._checker.begin()
        spacing = check.number(self._spacing, minimum=0, exclusive_minimum=True)
        offset = check.number(self._offset)
        count = check.number(self._count, minimum=1, maximum=500, integer=True)
        if not check.ok:
            check.error(L(u'Enter valid numbers: spacing above 0 mm, count 1 to 500.',
                          u'Nhập số hợp lệ: khoảng cách lớn hơn 0 mm, số lượng từ 1 đến 500.'))
            return
        state = self._state
        state.spacing, state.offset, state.count = spacing, offset, count
        state.mode = self._mode.SelectedItem.Tag if self._mode.SelectedItem is not None else 'auto'
        state.side = 'left' if self._left.IsChecked else 'right'
        state.tag = bool(self._tag.IsChecked)
        self._options.set_summary([self._mode.SelectedItem.Content if self._mode.SelectedItem is not None else u'',
                                   L(u'tags', u'có tag') if state.tag else L(u'no tags', u'không tag')])
        if not state.element_ids:
            check.error(L(u'Pick the elements first.', u'Hãy chọn đối tượng trước.'))
            return
        check.status(L(u'{0} items will be created.', u'Sẽ tạo {0} đối tượng.').format(count * len(state.element_ids)))

    def _close(self, action):
        self._state.action = action
        self._window.Close()

    def _remember(self):
        self._state.left = self._window.Left
        self._state.top = self._window.Top


# ---------------------------------------------------------------- chạy

def main():
    uidoc = uiapp.ActiveUIDocument
    if uidoc is None or uidoc.Document.IsFamilyDocument:
        TaskDialog.Show(TITLE, L(u'Open a Revit project first.', u'Hãy mở một Revit project trước.'))
        return
    state = State()
    load_settings(state)
    # Cửa sổ modal chặn Revit: để chọn trên model, đóng cửa sổ, chọn, rồi mở lại (giữ giá trị trong state).
    while True:
        state.action = ACTION_CANCEL
        ToolWindow(state, uidoc).show_dialog()
        if state.action != ACTION_PICK:
            break
        try:
            references = uidoc.Selection.PickObjects(ObjectType.Element, L(u'Pick elements', u'Chọn đối tượng'))
            state.element_ids = [reference.ElementId for reference in references]
        except OperationCanceledException:
            pass
    save_settings(state)
    if state.action != ACTION_APPLY:
        return
    # Thay đoạn dưới bằng việc của tool, trong một Transaction (một lần Undo).
    TaskDialog.Show(TITLE, L(u'Spacing {0} mm, {1} items.', u'Khoảng cách {0} mm, {1} đối tượng.')
                    .format(forms.format_number(state.spacing), state.count))


main()
