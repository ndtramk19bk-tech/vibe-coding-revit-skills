---
name: giao-dien-tool
description: Giao diện cửa sổ WPF thống nhất cho tool pyRevit viết bằng Python (IronPython 2.7) - bộ style ui_kit (một bảng màu, một bộ kích thước), khung cửa sổ có thanh tiêu đề + nút ⓘ hướng dẫn + nút đóng, bố cục chuẩn (mục, lưới số, tùy chọn thu gọn, danh sách, DataGrid, lựa chọn bằng hình, Preview), chữ song ngữ Anh / Việt, cửa sổ modal / modeless và kiểm tra tĩnh. Dùng khi viết mới hoặc sửa XAML / code-behind của cửa sổ tool pyRevit, khi chuyển một script Dynamo / ý tưởng thành tool có giao diện, hoặc khi người dùng nhận xét về giao diện (màu, cỡ, bố cục, chữ).
---

# Giao diện tool pyRevit

Mọi cửa sổ tool phải trông như một bộ: cùng khung, cùng màu, cùng kích thước, cùng cách báo lỗi.
Làm đúng các quy tắc dưới đây ngay lần đầu; khi người dùng đã đưa chữ, nhãn, kích thước cụ thể thì
giữ nguyên, không tự đổi.

![Minh hoạ](assets/minh-hoa-cua-so.png)
(Ảnh mô phỏng bằng HTML để thấy bố cục và màu; cửa sổ thật do WPF vẽ.)

## Bắt đầu nhanh

1. Chép `lib/ui_kit/` vào `<ten>.extension/lib/` (pyRevit tự thêm `lib` vào `sys.path`).
2. Chép một mẫu trong `templates/` vào `<ten>.extension/<Tab>.tab/<Panel>.panel/`:
   - `MauCuaSo.pushbutton`: cửa sổ modal (chọn, nhập, bấm nút chính). Dùng cho phần lớn tool.
   - `MauModeless.pushbutton`: cửa sổ không chặn Revit, sửa model qua `ExternalEvent`.
3. Gọi `lang.set_app_name('<TenExtension>')` một lần ở đầu script (thư mục lưu ngôn ngữ / cài đặt).
4. Sửa chữ, ô nhập, logic; chạy `python scripts/kiem_tra.py <script.py>`; mở thử trong Revit.

```python
from ui_kit import forms, window as uiw
from ui_kit.lang import L
win = uiw.create(WINDOW_XAML, title=L(u'My Tool', u'Tool của tôi'), help_text=HELP,
                 left=state.left, top=state.top)          # style + header + owner Revit + vị trí + Esc
find = uiw.finder(win)                                     # find('spacingBox', TextBox)
win.Closing += lambda s, e: remember_position()            # mọi cách đóng đều qua Closing
win.ShowDialog()
```

## Quy tắc bắt buộc

- Style **không chép** vào tool: đặt `<!--UI_STYLES-->` trong `<Window.Resources>`; `ui_kit` chèn
  bộ style lúc chạy. Muốn khác thì tool định nghĩa style **cùng x:Key** (style đó thắng) - hiếm khi cần.
- Rộng **430**, cao theo nội dung (`SizeToContent="Height"`), `ResizeMode="NoResize"`; cửa sổ có
  danh sách dài thì cho đổi cỡ (`CanResizeWithGrip`, `MinWidth`/`MinHeight`, danh sách ở hàng `*`).
- Một nút chính (`PrimaryButton`, 140x36) ở **góc phải dưới**; các nút khác là `ModernButton`.
- Nhãn **không có đơn vị** (`Spacing`, không phải `Spacing (mm)`): nói đơn vị trong câu báo lỗi và
  trong hướng dẫn ⓘ.
- Ô sai: viền Firebrick + dòng trạng thái chữ Firebrick + nút chính tắt (`forms.Validator`).
  Không dùng hộp thoại để báo ô nhập sai.
- Chọn đối tượng: một nút `Pick` + chữ Muted "Đã chọn n" / "Chưa chọn"; không liệt kê Id.
- Tùy chọn ít dùng: gom vào mục thu gọn, **mặc định đóng**, có dòng tóm tắt khi đóng (`forms.Collapsible`).
- Không `Topmost`; owner là cửa sổ Revit; lưu và khôi phục `Left` / `Top` (khôi phục an toàn khi
  đổi màn hình: `window.restore_position`).
- Mọi chữ hiển thị trong code: `L(u'English', u'Tiếng Việt')`; chuỗi có dấu luôn có `u''`.
- Hướng dẫn ⓘ: các bước đánh số, câu ngắn.

## Khung cửa sổ

```
Border ngoài   CornerRadius 14, nền #D3DCE3, viền đen 1 px
├─ Hàng 0      TitleBar 40 px (x:Name="TitleBar") + Button x:Name="closeButton"
│              -> apply_header: tiêu đề Segoe UI Light 14 #344054 | nút phụ | ⓘ 32x32 | "đóng" 54x32
└─ Hàng 1      mặt nền: Margin 10,0,10,10, Padding 14, CornerRadius 10, #FAFAFA, viền #D6D6D6
               StackPanel: các SectionBorder (Margin 0,0,0,10)
                           statusText (Muted, Margin 2,0,2,12)
                           nút chính (PrimaryButton, HorizontalAlignment Right)
```

Kéo cửa sổ bằng thanh tiêu đề; Esc = đóng; nút đóng = đóng (không áp dụng gì). Nút phụ trên thanh
tiêu đề (ví dụ chọn ngôn ngữ): đặt trong Grid của TitleBar, `apply_header` giữ và xếp bên trái ⓘ.
Chân cửa sổ (liên hệ, phiên bản) là tùy chọn: `create(..., footer=u'...')`.

## Bảng style (x:Key)

| Khóa | Dùng cho |
|---|---|
| `SectionBorder` / `SectionTitle` | mỗi nhóm điều khiển (padding 12, bo 8, `#F2F7FC`) / tiêu đề nhóm (SemiBold 13) |
| `Label` / `Muted` / `ErrorText` | nhãn ô / chữ phụ, trạng thái, đếm (tự xuống dòng) / lỗi cố định |
| `PrimaryButton` | nút chính duy nhất: Tạo / Áp dụng / Sửa |
| `ModernButton` | nút phụ: Pick, Browse, Preview >>, Chọn hết (`MinWidth="110"`) |
| `SectionToggle` | nút đầu mục thu gọn |
| `InputBox` / `NumberBox` / `InputArea` | chữ / số (căn phải) / nhiều dòng |
| `InputComboBox` (+ `ComboBoxItem` ngầm định) | mọi ComboBox (danh sách thả tối đa 320) |
| `TextCheckBox` / `TextRadio` | ô tick (có trạng thái "một phần") / radio tròn |
| `SegmentRadio` | lựa chọn 2-4 phương án dạng nút liền nhau (UniformGrid) |
| `TileRadio` | lựa chọn bằng hình (ô 58 px có hình vẽ) |
| `ListFrame` + `ItemList` + `ItemRow` | danh sách: khung trắng bo 6, dòng hover / chọn |
| `ModernDataGrid` + `GridColumnHeader` / `GridCell` / `GridRow` | bảng nhiều cột (chỉ đọc) |
| `ThinProgress` | thanh tiến trình 8 px |
| `TextBrush`, `MutedBrush`, `PrimaryBrush`, ... | màu dùng trong XAML của tool (xem references) |

Mọi style có trạng thái rê chuột, nhấn, focus bàn phím (viền `#0C1E3F`) và tắt (mờ 0.45-0.55).

## Mẫu bố cục (chi tiết + XAML: `references/mau-bo-cuc.md`)

- **Lưới số**: cột `* 80 16 * 80` (hoặc 90), nhãn trái, `NumberBox` phải, 2 ô / hàng, hàng cách 8.
- **Kiểm tra ô nhập**: đọc lại toàn bộ mỗi khi một ô đổi (`TextChanged`), `Validator.begin()` ->
  `number(...)` -> `error(...)` hoặc `status(...)`.
- **Tùy chọn thu gọn**: `SectionToggle` chứa tiêu đề + tóm tắt Muted + mũi tên `▸` / `▾`; thân
  `Visibility="Collapsed"`.
- **Hai phương án**: ưu tiên `SegmentRadio` (hoặc một nút đảo + chữ Muted nói trạng thái hiện tại).
- **Lựa chọn bằng hình**: `TileRadio` chứa hình vẽ nhỏ; nhiều ô / nhiều nét: vẽ mỗi ô thành một
  `DrawingImage` đã Freeze (gộp nét vào một `StreamGeometry`, cache theo kiểu), không tạo hàng trăm `Line`.
- **Preview >>**: nút phụ bên trái nút chính mở cột xem trước bên phải (mặc định đóng, cửa sổ rộng ra,
  chiều cao giữ nguyên); không vẽ khi đóng; canvas lấp đầy khung, lăn chuột zoom, kéo pan, double-click fit.
- **Danh sách có tick**: `ListFrame` > `ListBox ItemList` (cao cố định hoặc hàng `*`), mỗi dòng một
  `TextCheckBox` + ghi chú bên phải; nút "Chọn hết / Bỏ chọn hết" bên dưới.
- **Bảng**: `ModernDataGrid` trong `ListFrame`, `IsReadOnly`, chọn nhiều dòng, menu chuột phải cho thao tác.
- **Tiến trình**: `ThinProgress` + % bên phải + nút Hủy (`ModernButton`), cập nhật trong vòng lặp.

## Modal hay modeless (chi tiết: `references/revit-pyrevit.md`)

- **Modal** (`ShowDialog`): mặc định. Sửa model sau khi cửa sổ đóng, trong một `Transaction`.
  Chọn trên model: đóng cửa sổ (`ACTION_PICK`), `PickObjects`, mở lại cửa sổ với giá trị cũ.
- **Modeless** (`Show`): khi cần làm việc song song với Revit. Bắt buộc: `bundle.yaml` có
  `engine: persistent: 'true'`; sửa model chỉ trong `IExternalEventHandler.Execute`; giữ cửa sổ bằng
  `AppDomain.SetData`; mọi sự kiện bọc `try/except`; bấm nút lần nữa thì đưa cửa sổ đang mở lên.

## Chữ và song ngữ

- `L(u'English', u'Tiếng Việt')` cho mọi chữ đặt trong code; gom vào `_translate(find)`.
- Chữ cố định trong XAML: để tiếng Anh, dịch bằng `create(..., translations={u'Spacing': u'Khoảng cách'})`
  hoặc đặt lại trong `_translate`.
- Chữ ngắn, rõ; nút là động từ (Tạo, Áp dụng, Sửa); trạng thái là câu ngắn có số lượng.
- Chỉ dùng một ngôn ngữ: `lang.set_language('vi', save=False)`.

## Lỗi hay gặp

- IronPython 2.7: không f-string (dùng `.format`), chuỗi có dấu phải `u''`, `print` không đi tới người dùng.
- `json.dumps(..., ensure_ascii=False)` rồi ghi bằng `io.open(path, 'w', encoding='utf-8')`: không có
  `ensure_ascii=False` thì tên có dấu hoặc `±` làm lỗi `UnicodeDecodeError`.
- Timer Python chạy sau khi script kết thúc: tự đóng thông báo bằng animation WPF (`forms.notify`).
- `ElementId.IntegerValue` lỗi thời từ Revit 2024 và bị bỏ ở 2026; `.Value` chỉ có từ 2024: dùng
  `getattr(eid, 'Value', None)` rồi mới tới `IntegerValue`, hoặc so sánh bằng `eid.ToString()`.
- `XamlReader.Parse` báo lỗi khó đọc: chạy `scripts/kiem_tra.py` trước khi mở Revit.

## Kiểm tra

`python scripts/kiem_tra.py <script.py>` (Python 3, không cần Revit): XAML parse được sau khi chèn
style, `x:Name` không trùng, mọi `{StaticResource}` có định nghĩa, mọi `find('...')` có trong XAML,
không f-string; cảnh báo `json.dumps` thiếu `ensure_ascii=False`, chuỗi có dấu thiếu `u''`, nhãn có
đơn vị. Đây là kiểm tra tĩnh: vẫn phải mở cửa sổ trong Revit (Revit 2023-2026, pyRevit IronPython).

Tham khảo thêm: `references/mau-sac-kich-thuoc.md` (màu, chữ, kích thước, trạng thái),
`references/mau-bo-cuc.md` (XAML từng mẫu), `references/revit-pyrevit.md` (modal, modeless,
ExternalEvent, dockable panel, lưu cài đặt).
