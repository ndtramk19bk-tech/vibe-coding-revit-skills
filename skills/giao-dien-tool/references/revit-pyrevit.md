# Cửa sổ trong Revit với pyRevit (IronPython 2.7)

## Cấu trúc một nút

```
<Ten>.extension/
  lib/ui_kit/                      bộ giao diện dùng chung (chép từ skill)
  <Tab>.tab/<Panel>.panel/
    <TenTool>.pushbutton/
      script.py                    XAML + code-behind + logic
      bundle.yaml                  title, tooltip, (engine persistent cho modeless)
      icon.png / icon.dark.png     32x32 (dark: Revit 2024+)
```

Tool lớn: tách `script.py` (mở cửa sổ) và module logic trong `lib/` để thử logic không cần Revit.

## Modal (mặc định)

```python
state = State(); load_settings(state)
while True:
    state.action = ACTION_CANCEL
    ToolWindow(state, uidoc).show_dialog()          # nút chính đặt state.action rồi Close()
    if state.action != ACTION_PICK:
        break
    try:
        refs = uidoc.Selection.PickObjects(ObjectType.Element, L(u'Pick elements', u'Chọn đối tượng'))
        state.element_ids = [r.ElementId for r in refs]
    except OperationCanceledException:
        pass
save_settings(state)
if state.action == ACTION_APPLY:
    run(document, state)                            # một Transaction / TransactionGroup = một Undo
```

- Cửa sổ modal khóa Revit: không chọn trên model khi cửa sổ đang mở. Đóng -> chọn -> mở lại, giữ
  giá trị trong `state`.
- Sửa model sau khi cửa sổ đóng. Kết quả báo bằng `TaskDialog` ngắn (số lượng đã làm, số bị bỏ qua
  và lý do).
- Có thể sửa model ngay trong cửa sổ modal (bấm "Áp dụng" mà không đóng) vì lệnh vẫn đang chạy:
  mở `Transaction` trong handler của nút.

## Modeless

```yaml
# bundle.yaml
engine:
  persistent: 'true'
```

- Sự kiện của cửa sổ chạy **sau** khi lệnh pyRevit kết thúc: không được mở Transaction ở đó. Đặt
  yêu cầu vào handler rồi `ExternalEvent.Raise()`; `IExternalEventHandler.Execute(uiapp)` làm việc với
  model và báo kết quả về cửa sổ.
- Giữ cửa sổ sống: `AppDomain.CurrentDomain.SetData(KEY, window)` và `window.Tag = (panel, handler, event)`;
  xóa khi `Closed`. Bấm nút lần nữa: `GetData(KEY)` còn và `IsLoaded` -> `Activate()`.
- Bọc mọi xử lý sự kiện trong `try/except` (lỗi thoát ra làm Revit báo lỗi hoặc treo engine).
- Cửa sổ đọc lại model khi `Activated` (người dùng có thể đã sửa model hoặc đổi document);
  kiểm tra `uiapp.ActiveUIDocument` có `None` không.
- Lựa chọn trên model trong modeless: đọc `uidoc.Selection.GetElementIds()` khi bấm nút, hoặc gọi
  `PickObjects` bên trong `Execute`.

## Dockable panel

Panel neo bên cạnh Revit (như Properties) phải đăng ký **lúc Revit khởi động**: pyRevit có
`forms.WPFPanel` và `forms.register_dockable_panel(...)` gọi trong `startup.py` của extension
(kiểm tra trong tài liệu pyRevit của phiên bản đang dùng). Nội dung là `UserControl`: nền `#F4F6F8`,
không thanh tiêu đề, dùng cùng marker `<!--UI_STYLES-->` trong `UserControl.Resources`, bố cục như
"Panel dài có danh sách" (`mau-bo-cuc.md`). Sửa model vẫn qua `ExternalEvent`.

## Lưu cài đặt

- Một file JSON mỗi tool: `%APPDATA%\<TenExtension>\<TenTool>.json` (hoặc `%LOCALAPPDATA%`).
- Đọc: mọi giá trị có mặc định, kiểm tra kiểu từng giá trị, sai thì dùng mặc định (file có thể cũ
  hoặc hỏng).
- Ghi: `json.dumps(values, indent=2, ensure_ascii=False)` rồi `io.open(path, 'w', encoding='utf-8')`
  ghi một lần. Không `json.dump` thẳng vào file (lỗi giữa chừng để lại file hỏng).
- Giá trị .NET (`ElementId`, `Int64`, `Byte`) đổi sang `int()` / `float()` / `unicode()` trước khi lưu.
- Lưu `Left` / `Top` trong `window.Closing`; khôi phục bằng `ui_kit.window.restore_position`
  (tự đưa về giữa màn hình nếu vị trí cũ nằm ngoài các màn hình hiện có).

## Báo lỗi

- Lỗi ô nhập: trên form (viền đỏ + dòng trạng thái), không hộp thoại.
- Lỗi khi chạy: `TaskDialog.Show(TITLE, message)` ngắn, nói cách sửa. Ghi traceback đầy đủ vào file
  log (ví dụ `%LOCALAPPDATA%\<TenExtension>\tools.log`) để gửi cho người viết tool.
- Hỏi xác nhận (xóa, ghi đè): `MessageBox.Show(window, text, TITLE, MessageBoxButton.YesNo,
  MessageBoxImage.Question)` với owner là cửa sổ tool.
- Thông báo nhanh tự tắt (ví dụ "Đã copy"): `forms.notify(L(u'Copied', u'Đã copy'))`.

## Revit 2023-2026

- Revit 2025+ chạy .NET 8: WPF vẫn như cũ; tránh API .NET Framework riêng (ví dụ `System.Web`).
- `ElementId.IntegerValue` lỗi thời từ 2024, bị bỏ ở 2026; `.Value` và `ElementId(Int64)` chỉ có từ 2024.
  Viết một hàm dùng cho mọi năm:

  ```python
  def id_value(element_id):
      value = getattr(element_id, 'Value', None)
      return int(value) if value is not None else int(element_id.IntegerValue)
  ```
- Icon dark theme: `icon.dark.png` cạnh `icon.png` (Revit 2024+).
