# Mẫu bố cục (XAML + code)

Các đoạn dưới đây đặt trong StackPanel của mặt nền cửa sổ. Bản đầy đủ chạy được: `templates/`.

## Mục (Section)

```xml
<Border Style="{StaticResource SectionBorder}" Margin="0,0,0,10">
  <StackPanel>
    <TextBlock x:Name="sizeTitle" Style="{StaticResource SectionTitle}" Text="Layout" />
    <!-- nội dung -->
  </StackPanel>
</Border>
```

Một cửa sổ thường có 2-4 mục. Mục cuối là "Tùy chọn" thu gọn nếu có cài đặt ít dùng.

## Lưới số (2 ô một hàng)

```xml
<Grid Margin="0,0,0,8">
  <Grid.ColumnDefinitions>
    <ColumnDefinition Width="*" /><ColumnDefinition Width="80" /><ColumnDefinition Width="16" />
    <ColumnDefinition Width="*" /><ColumnDefinition Width="80" />
  </Grid.ColumnDefinitions>
  <Grid.RowDefinitions>
    <RowDefinition Height="Auto" /><RowDefinition Height="8" /><RowDefinition Height="Auto" />
  </Grid.RowDefinitions>
  <TextBlock x:Name="spacingLabel" Style="{StaticResource Label}" Text="Spacing" />
  <TextBox x:Name="spacingBox" Grid.Column="1" Style="{StaticResource NumberBox}" />
  <TextBlock x:Name="offsetLabel" Grid.Column="3" Style="{StaticResource Label}" Text="Offset" />
  <TextBox x:Name="offsetBox" Grid.Column="4" Style="{StaticResource NumberBox}" />
</Grid>
```

Một ô chiếm cả hàng (ví dụ đường dẫn file): cột `Auto *` hoặc `* Auto` với nút `Browse`.

## Kiểm tra ô nhập

```python
self._checker = forms.Validator(find('statusText', TextBlock), self._apply)
for box in (self._spacing, self._offset):
    box.TextChanged += lambda s, e: self._validate()

def _validate(self):
    check = self._checker.begin()
    spacing = check.number(self._spacing, minimum=0, exclusive_minimum=True)
    offset = check.number(self._offset)
    if not check.ok:
        return check.error(L(u'Enter valid numbers in mm: spacing above 0.',
                             u'Nhập số hợp lệ, đơn vị mm: khoảng cách lớn hơn 0.'))
    if not self._state.element_ids:
        return check.error(L(u'Pick the elements first.', u'Hãy chọn đối tượng trước.'))
    return check.status(L(u'{0} items will be created.', u'Sẽ tạo {0} đối tượng.').format(n))
```

- `parse_number` nhận cả `1,5` và `1.5`, không phụ thuộc Regional settings của Windows.
- Đơn vị nói trong câu lỗi, không ghi trên nhãn. Đổi mm sang feet: `mm / 304.8`.
- Lỗi chung của cả form (chưa chọn đối tượng, không có view phù hợp) cũng đi qua `error()`.

## Nút Pick

```xml
<Grid>
  <Grid.ColumnDefinitions><ColumnDefinition Width="Auto" /><ColumnDefinition Width="*" /></Grid.ColumnDefinitions>
  <Button x:Name="pickButton" Style="{StaticResource ModernButton}" MinWidth="110" Content="Pick" />
  <TextBlock x:Name="pickText" Grid.Column="1" Style="{StaticResource Muted}" Margin="10,0,0,0" Text="Not selected" />
</Grid>
```

`pickText.Text = forms.selection_text(len(ids), L)`. Cửa sổ modal: xem `revit-pyrevit.md`
(đóng -> chọn -> mở lại).

## Tùy chọn thu gọn

```xml
<Border Style="{StaticResource SectionBorder}" Margin="0,0,0,10">
  <StackPanel>
    <Button x:Name="optionsToggle" Style="{StaticResource SectionToggle}">
      <Grid>
        <Grid.ColumnDefinitions>
          <ColumnDefinition Width="Auto" /><ColumnDefinition Width="*" /><ColumnDefinition Width="Auto" />
        </Grid.ColumnDefinitions>
        <TextBlock x:Name="optionsTitle" Style="{StaticResource SectionTitle}" Margin="0" Text="Options" />
        <TextBlock x:Name="optionsSummary" Grid.Column="1" Style="{StaticResource Muted}" Margin="10,0,8,0"
                   TextTrimming="CharacterEllipsis" TextWrapping="NoWrap" />
        <TextBlock x:Name="optionsChevron" Grid.Column="2" FontSize="12" Foreground="#667085"
                   VerticalAlignment="Center" Text="&#x25B8;" />
      </Grid>
    </Button>
    <StackPanel x:Name="optionsBody" Margin="0,10,0,0" Visibility="Collapsed">
      <!-- lưới số / checkbox ít dùng -->
    </StackPanel>
  </StackPanel>
</Border>
```

```python
self._options = forms.Collapsible(find('optionsToggle', Button), find('optionsBody'),
                                  find('optionsChevron', TextBlock), find('optionsSummary', TextBlock))
self._options.set_summary([u'Shared', u'zoom to box', u'margin 500 mm'])   # nối bằng " · "
```

Gọi `set_summary` sau mỗi lần đọc form để tóm tắt luôn đúng.

## Lựa chọn dạng nút (SegmentRadio)

```xml
<UniformGrid Rows="1" Columns="2">
  <RadioButton x:Name="leftRadio" Style="{StaticResource SegmentRadio}" GroupName="side" Margin="0,0,4,0" Content="Left" />
  <RadioButton x:Name="rightRadio" Style="{StaticResource SegmentRadio}" GroupName="side" Margin="4,0,0,0" Content="Right" />
</UniformGrid>
```

2-4 phương án ngắn. Nhiều hơn: `InputComboBox`. Danh sách phương án có giải thích: `TextRadio`
(mỗi dòng một radio, Margin 0,0,0,6).

## Lựa chọn bằng hình (TileRadio)

```xml
<UniformGrid x:Name="patternTiles" Rows="1" Columns="4" />
```

```python
from System.Windows.Controls import Image, RadioButton
from System.Windows.Media import DrawingGroup, DrawingImage, GeometryDrawing, Pen, StreamGeometry
from ui_kit import styles

_ICONS = {}

def pattern_icon(key, lines):
    """Một hình nhỏ cho mỗi kiểu; mọi nét gộp vào một StreamGeometry, Freeze, cache theo kiểu."""
    if key in _ICONS:
        return _ICONS[key]
    geometry = StreamGeometry()
    context = geometry.Open()
    for (x1, y1), (x2, y2) in lines:          # toạ độ 0..40
        context.BeginFigure(System.Windows.Point(x1, y1), False, False)
        context.LineTo(System.Windows.Point(x2, y2), True, False)
    context.Close()
    geometry.Freeze()
    pen = Pen(styles.brush(styles.COLORS['primary']), 1.5)
    pen.Freeze()
    group = DrawingGroup()
    group.Children.Add(GeometryDrawing(None, pen, geometry))
    image = DrawingImage(group)
    image.Freeze()
    _ICONS[key] = image
    return image

for key, label, lines in PATTERNS:
    tile = RadioButton()
    tile.Style = window.FindResource('TileRadio')
    tile.GroupName = 'pattern'
    picture = Image()
    picture.Source = pattern_icon(key, lines)
    picture.Width = picture.Height = 40
    tile.Content = picture
    tile.ToolTip = label
    tile.Tag = key
    tiles.Children.Add(tile)
```

Không tạo hàng trăm `Line` / `Canvas` cho hình mẫu (cửa sổ mở chậm, cuộn giật).

## Danh sách có tick

```xml
<Border Style="{StaticResource ListFrame}">
  <ListBox x:Name="itemList" Height="240" Style="{StaticResource ItemList}"
           ItemContainerStyle="{StaticResource ItemRow}" />
</Border>
<StackPanel Orientation="Horizontal" Margin="0,8,0,0">
  <Button x:Name="allButton" Style="{StaticResource ModernButton}" Content="Check All" />
  <Button x:Name="noneButton" Style="{StaticResource ModernButton}" Content="Uncheck All" Margin="8,0,0,0" />
</StackPanel>
```

Mỗi dòng (tạo trong code): Grid 2 cột (`*`, `Auto`) gồm `CheckBox` style `TextCheckBox` và ghi chú
bên phải (Muted, hoặc Firebrick nếu không xử lý được, `TextTrimming`, MaxWidth 180). `ListBoxItem.Tag`
giữ đối tượng; `ToolTip` giải thích. Double-click một dòng: chọn và zoom tới đối tượng trong Revit
(`uidoc.Selection.SetElementIds`, `uidoc.ShowElements`). Có ô tìm kiếm (`InputBox`) phía trên khi
danh sách dài hơn khoảng 30 dòng.

## Bảng nhiều cột (DataGrid)

```xml
<Border Style="{StaticResource ListFrame}" Padding="0">
  <DataGrid x:Name="resultGrid" Style="{StaticResource ModernDataGrid}"
            ColumnHeaderStyle="{StaticResource GridColumnHeader}"
            CellStyle="{StaticResource GridCell}" RowStyle="{StaticResource GridRow}">
    <DataGrid.Columns>
      <DataGridTextColumn Header="#" Binding="{Binding Number}" Width="44" />
      <DataGridTextColumn Header="Name" Binding="{Binding Name}" Width="*" />
      <DataGridTextColumn Header="Status" Binding="{Binding Status}" Width="90" />
    </DataGrid.Columns>
  </DataGrid>
</Border>
```

Nguồn dữ liệu trong IronPython: danh sách đối tượng .NET hoặc lớp Python có thuộc tính
(`ItemsSource = List[object](rows)`); đổi dữ liệu thì gán lại `ItemsSource` hoặc `Items.Refresh()`
(không gọi khi đang sửa ô). Thao tác trên dòng: `ContextMenu` với `MenuItem` (Sửa / Bỏ qua).

## Tiến trình

```xml
<Grid Margin="0,8,0,0">
  <Grid.ColumnDefinitions><ColumnDefinition Width="*" /><ColumnDefinition Width="42" /><ColumnDefinition Width="Auto" /></Grid.ColumnDefinitions>
  <ProgressBar x:Name="progress" Style="{StaticResource ThinProgress}" VerticalAlignment="Center" />
  <TextBlock x:Name="percentText" Grid.Column="1" Style="{StaticResource Muted}" TextAlignment="Right" />
  <Button x:Name="cancelButton" Grid.Column="2" Style="{StaticResource ModernButton}" Height="24" MinWidth="0" Padding="8,0" Margin="8,0,0,0" Content="Cancel" />
</Grid>
```

Việc dài trong cửa sổ modal: cập nhật `progress.Value` rồi gọi
`System.Windows.Forms.Application.DoEvents()` (hoặc `Dispatcher.Invoke` với `DispatcherPriority.Background`)
để màn hình vẽ lại và nút Hủy nhận click; kiểm tra cờ hủy trong vòng lặp.

## Preview >> (xem trước hình vẽ)

- Nút `ModernButton` "Preview >>" bên trái nút chính (cùng hàng, Grid `* Auto Auto`).
- Bấm: thêm một cột bên phải mặt nền (rộng ~360), cửa sổ rộng thêm đúng bằng cột, chiều cao giữ nguyên;
  chữ nút đổi "Preview <<". Mặc định đóng; lưu trạng thái mở / đóng trong cài đặt.
- Khi đóng: không vẽ gì (không tốn thời gian). Khi mở: vẽ lại mỗi lần form hợp lệ thay đổi.
- Canvas lấp đầy khung (`Border` trắng bo 6), không có dòng chữ dưới hình (tóm tắt đặt trong ToolTip).
- Tương tác: lăn chuột zoom quanh con trỏ, kéo chuột giữa / trái để pan, double-click để fit.

## Panel dài có danh sách (cửa sổ đổi cỡ hoặc dockable panel)

- Nền `#F4F6F8`, Grid `Margin="8"`: hàng `Auto` (hành động + bộ lọc), hàng `*` (danh sách, MinHeight 180),
  hàng `Auto` (chi tiết Muted cao cố định, MaxHeight 84 + nút chính góc phải).
- Danh sách nhóm theo loại, mỗi nhóm có nút thao tác; chọn nhiều dòng (`SelectionMode="Extended"`);
  ComboBox lọc trạng thái; chuột phải: menu thao tác.
