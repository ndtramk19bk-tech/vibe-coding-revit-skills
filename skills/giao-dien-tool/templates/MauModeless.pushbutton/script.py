# -*- coding: utf-8 -*-
"""Cửa sổ mẫu không chặn Revit (modeless) dùng ui_kit.

Quy tắc của cửa sổ modeless trong pyRevit:
- bundle.yaml phải có  engine: persistent: 'true'  (nếu không, các sự kiện chạy khi engine đã mất).
- Chỉ sửa model trong ExternalEvent (Handler.Execute), không sửa trực tiếp trong sự kiện của nút.
- Giữ cửa sổ sống bằng AppDomain.SetData; bấm nút lần nữa thì đưa cửa sổ đang mở lên trước.
- Bọc mọi xử lý sự kiện trong try/except (_safe): lỗi không được thoát ra ngoài.
- Không Topmost; owner là cửa sổ Revit; dòng trạng thái báo tiến trình / kết quả.
"""
import traceback

import System
from ui_kit import forms, lang, window as uiw
from ui_kit.lang import L

from System.Windows import MessageBox, MessageBoxButton, MessageBoxImage
from System.Windows.Controls import Button, ListBox, ListBoxItem, TextBlock, TextBox
from Autodesk.Revit.DB import FilteredElementCollector, Transaction, ViewSheet
from Autodesk.Revit.UI import ExternalEvent, IExternalEventHandler, TaskDialog

uiapp = __revit__  # noqa: F821 - pyRevit cung cấp

lang.set_app_name('MyRevitTools')
TITLE = L(u'Sample Panel', u'Bảng mẫu')
WINDOW_KEY = 'MyRevitTools.MauModeless.window'
HELP = L(u'1. Type to filter the sheets.\n2. Select sheets in the list.\n3. Rename: adds the prefix, one Undo.',
         u'1. Gõ để lọc sheet.\n2. Chọn sheet trong danh sách.\n3. Đổi tên: thêm tiền tố, Undo một lần.')

WINDOW_XAML = u'''<Window
    xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
    xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
    Title="Sample Panel" Width="430" Height="560" MinWidth="430" MinHeight="420" WindowStartupLocation="Manual"
    ResizeMode="CanResizeWithGrip" WindowStyle="None" AllowsTransparency="True" Background="Transparent"
    FontFamily="Segoe UI" FontSize="12" UseLayoutRounding="True" ShowInTaskbar="False">
  <Window.Resources>
    <!--UI_STYLES-->
  </Window.Resources>

  <Border CornerRadius="14" Background="#D3DCE3" BorderBrush="#000000" BorderThickness="1">
    <Grid>
      <Grid.RowDefinitions>
        <RowDefinition Height="40" />
        <RowDefinition Height="*" />
      </Grid.RowDefinitions>

      <Border x:Name="TitleBar" Grid.Row="0" Background="#D3DCE3" CornerRadius="14,14,0,0">
        <Grid>
          <TextBlock Margin="14,0,0,0" VerticalAlignment="Center" FontSize="14" FontWeight="Light" Text="Sample Panel" />
          <Button x:Name="closeButton" Content="close" HorizontalAlignment="Right" />
        </Grid>
      </Border>

      <Border Grid.Row="1" Margin="10,0,10,10" Padding="14" CornerRadius="10" Background="#FAFAFA"
              BorderBrush="#D6D6D6" BorderThickness="1">
        <Grid>
          <Grid.RowDefinitions>
            <RowDefinition Height="*" />
            <RowDefinition Height="Auto" />
            <RowDefinition Height="Auto" />
          </Grid.RowDefinitions>
          <Border Style="{StaticResource SectionBorder}" Margin="0,0,0,10">
            <Grid>
              <Grid.RowDefinitions>
                <RowDefinition Height="Auto" />
                <RowDefinition Height="Auto" />
                <RowDefinition Height="*" />
                <RowDefinition Height="Auto" />
              </Grid.RowDefinitions>
              <TextBlock x:Name="listTitle" Style="{StaticResource SectionTitle}" Text="Sheets" />
              <TextBox x:Name="searchBox" Grid.Row="1" Style="{StaticResource InputBox}" Margin="0,0,0,8" ToolTip="Filter" />
              <Border Grid.Row="2" Style="{StaticResource ListFrame}">
                <ListBox x:Name="itemList" Style="{StaticResource ItemList}" ItemContainerStyle="{StaticResource ItemRow}"
                         SelectionMode="Extended" />
              </Border>
              <TextBlock x:Name="countText" Grid.Row="3" Style="{StaticResource Muted}" Margin="0,6,0,0" />
            </Grid>
          </Border>
          <Border Grid.Row="1" Style="{StaticResource SectionBorder}" Margin="0,0,0,10">
            <Grid>
              <Grid.ColumnDefinitions>
                <ColumnDefinition Width="*" />
                <ColumnDefinition Width="140" />
              </Grid.ColumnDefinitions>
              <TextBlock x:Name="prefixLabel" Style="{StaticResource Label}" Text="Prefix" />
              <TextBox x:Name="prefixBox" Grid.Column="1" Style="{StaticResource InputBox}" />
            </Grid>
          </Border>
          <Grid Grid.Row="2">
            <Grid.ColumnDefinitions>
              <ColumnDefinition Width="*" />
              <ColumnDefinition Width="Auto" />
            </Grid.ColumnDefinitions>
            <TextBlock x:Name="statusText" Style="{StaticResource Muted}" Margin="2,0,12,0" />
            <Button x:Name="applyButton" Grid.Column="1" Style="{StaticResource PrimaryButton}" Content="Rename" />
          </Grid>
        </Grid>
      </Border>
    </Grid>
  </Border>
</Window>'''


class Handler(IExternalEventHandler):
    """Nơi duy nhất sửa model. Cửa sổ đặt request rồi gọi event.Raise()."""

    def __init__(self):
        self.request = None
        self.done = None      # hàm(text, is_error) báo kết quả về cửa sổ

    def Execute(self, application):
        request, self.request = self.request, None
        if request is None:
            return
        document = application.ActiveUIDocument.Document
        sheet_ids, prefix = request
        try:
            renamed = 0
            transaction = Transaction(document, 'Add sheet prefix')
            transaction.Start()
            try:
                for sheet_id in sheet_ids:
                    sheet = document.GetElement(sheet_id)
                    if sheet is not None and not sheet.Name.startswith(prefix):
                        sheet.Name = prefix + sheet.Name
                        renamed += 1
                transaction.Commit()
            except Exception:
                if transaction.HasStarted() and not transaction.HasEnded():
                    transaction.RollBack()
                raise
            if self.done is not None:
                self.done(L(u'Renamed {0} sheets.', u'Đã đổi tên {0} sheet.').format(renamed), False)
        except Exception as error:
            if self.done is not None:
                self.done(u'%s' % error, True)

    def GetName(self):
        return 'Sample Panel'


class PanelWindow(object):
    def __init__(self, handler, external_event):
        self._handler = handler
        self._event = external_event
        self._sheets = []
        self._window = uiw.create(WINDOW_XAML, title=TITLE, help_text=HELP, left=None, top=None)
        find = uiw.finder(self._window)
        self._search = find('searchBox', TextBox)
        self._list = find('itemList', ListBox)
        self._count = find('countText', TextBlock)
        self._prefix = find('prefixBox', TextBox)
        self._apply = find('applyButton', Button)
        self._checker = forms.Validator(find('statusText', TextBlock), self._apply)
        find('listTitle', TextBlock).Text = L(u'Sheets', u'Sheet')
        find('prefixLabel', TextBlock).Text = L(u'Prefix', u'Tiền tố')
        self._search.ToolTip = L(u'Filter by number or name', u'Lọc theo số hoặc tên')
        self._apply.Content = L(u'Rename', u'Đổi tên')
        self._prefix.Text = u'NEW-'
        handler.done = self._done
        self._search.TextChanged += lambda s, e: self._safe(self._fill)
        self._list.SelectionChanged += lambda s, e: self._safe(self._validate)
        self._prefix.TextChanged += lambda s, e: self._safe(self._validate)
        self._apply.Click += lambda s, e: self._safe(self._request)
        self._window.Activated += lambda s, e: self._safe(self._reload)
        self._window.Closed += lambda s, e: System.AppDomain.CurrentDomain.SetData(WINDOW_KEY, None)

    @property
    def window(self):
        return self._window

    def _safe(self, action):
        """Sự kiện chạy sau khi lệnh pyRevit đã kết thúc: không để lỗi thoát ra ngoài."""
        try:
            action()
        except Exception as error:
            MessageBox.Show(self._window, u'%s\n\n%s' % (error, traceback.format_exc()), TITLE,
                            MessageBoxButton.OK, MessageBoxImage.Warning)

    def _reload(self):
        """Đọc lại model mỗi khi cửa sổ được kích hoạt (người dùng có thể đã sửa model)."""
        uidoc = uiapp.ActiveUIDocument
        if uidoc is None:
            self._sheets = []
        else:
            self._sheets = sorted(
                ((sheet.SheetNumber, sheet.Name, sheet.Id) for sheet in
                 FilteredElementCollector(uidoc.Document).OfClass(ViewSheet) if not sheet.IsPlaceholder),
                key=lambda row: row[0])
        self._fill()

    def _fill(self):
        # ElementId.ToString(): giống nhau ở mọi năm Revit (IntegerValue lỗi thời từ 2024, bị bỏ ở 2026).
        selected = set(item.Tag.ToString() for item in self._list.SelectedItems)
        text = (self._search.Text or u'').strip().lower()
        self._list.Items.Clear()
        for number, name, element_id in self._sheets:
            label = u'%s - %s' % (number, name)
            if text and text not in label.lower():
                continue
            item = ListBoxItem()
            item.Content = label
            item.Tag = element_id
            self._list.Items.Add(item)
            if element_id.ToString() in selected:
                item.IsSelected = True
        self._validate()

    def _validate(self):
        check = self._checker.begin()
        prefix = self._prefix.Text or u''
        check.mark(self._prefix, len(prefix.strip()) > 0)
        count = self._list.SelectedItems.Count
        self._count.Text = L(u'{0} of {1} sheets selected', u'Đã chọn {0} / {1} sheet').format(count, self._list.Items.Count)
        if not check.ok:
            return check.error(L(u'Enter a prefix.', u'Nhập tiền tố.'))
        if not count:
            return check.error(L(u'Select sheets in the list.', u'Chọn sheet trong danh sách.'))
        return check.status(L(u'Ready.', u'Sẵn sàng.'))

    def _request(self):
        if not self._validate():
            return
        self._handler.request = ([item.Tag for item in self._list.SelectedItems], self._prefix.Text)
        self._checker.status(L(u'Working...', u'Đang xử lý...'))
        self._event.Raise()

    def _done(self, text, is_error):
        if is_error:
            self._checker.error(text)
        else:
            self._reload()
            self._checker.status(text, success=True)


def main():
    existing = System.AppDomain.CurrentDomain.GetData(WINDOW_KEY)
    if existing is not None:
        try:
            if existing.IsLoaded:
                existing.Activate()
                return
        except Exception:
            pass
    if uiapp.ActiveUIDocument is None:
        TaskDialog.Show(TITLE, L(u'Open a Revit project first.', u'Hãy mở một Revit project trước.'))
        return
    handler = Handler()
    external_event = ExternalEvent.Create(handler)
    panel = PanelWindow(handler, external_event)
    # Giữ cửa sổ (và qua Tag: handler, event) sống sau khi lệnh kết thúc.
    panel.window.Tag = (panel, handler, external_event)
    System.AppDomain.CurrentDomain.SetData(WINDOW_KEY, panel.window)
    panel.window.Show()


main()
