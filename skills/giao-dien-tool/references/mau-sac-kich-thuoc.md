# Màu, chữ, kích thước, trạng thái

Nguồn duy nhất: `ui_kit/styles.py` (`COLORS` cho code Python, `RESOURCES` cho XAML). Đổi màu thì
đổi cả hai chỗ cho khớp.

## Màu

| Vai trò | Mã | Brush trong XAML | Dùng cho |
|---|---|---|---|
| Chữ chính | `#172033` | `TextBrush` | nhãn, tiêu đề mục, nội dung ô |
| Chữ phụ | `#667085` | `MutedBrush` | trạng thái, đếm, tóm tắt, mũi tên thu gọn |
| Đường viền | `#D6D6D6` | `LineBrush` | viền ô, mục, khung danh sách |
| Viền đậm | `#AAB4C0` | | viền checkbox / radio |
| Chính | `#0C1E3F` | `PrimaryBrush` | nút chính, ô đang chọn, viền focus |
| Chính - rê chuột | `#18345F` | `PrimaryHoverBrush` | |
| Chính - nhấn | `#081529` | | |
| Nền nút phụ | `#E8EDF3` | `SoftBrush` | ModernButton, ComboBox, SegmentRadio |
| Nút phụ - rê chuột | `#DCE4EE` | `SoftHoverBrush` | cũng là dòng đang chọn trong danh sách |
| Nút phụ - nhấn | `#CFD8E3` | | |
| Đang chọn | `#E7EEF8` | `SelectedBrush` | dòng rê chuột, ô bảng đang chọn, ô hình đang chọn |
| Nền mục | `#F2F7FC` | `SectionBrush` | SectionBorder |
| Mặt nền | `#FAFAFA` | `SurfaceBrush` | vùng nội dung cửa sổ |
| Khung ngoài | `#D3DCE3` | `FrameBrush` | viền ngoài + thanh tiêu đề |
| Nền panel | `#F4F6F8` | | dockable panel |
| Chữ thanh tiêu đề | `#344054` | | tiêu đề, ⓘ, "đóng" |
| Rê chuột thanh tiêu đề | `#E8ECF1` | | nút ⓘ / đóng |
| Chỉ đọc | `#F4F6F9` | | nền ô `IsReadOnly` |
| Đường lưới bảng | `#E6E9ED` | | DataGrid |
| Đầu cột bảng | `#F7F8FA` | | DataGridColumnHeader |
| Chữ mờ | `#98A2B3` | | dòng bảng bị tắt |
| Lỗi | `#B22222` (Firebrick) | `ErrorBrush` | viền ô sai, câu báo lỗi |
| Thành công | `#1E7B4A` | | trạng thái "Đã xong" |
| Thông báo nhanh | nền `#C4F9FF`, chữ / viền `#393A73` | | `forms.notify` |

Hình vẽ (preview, ô hình): nét chính `#0C1E3F`, phụ `#667085`, nền trắng; đối tượng đang chọn
`#1AA8E1`; cảnh báo `#B22222`. Không dùng quá 3 màu nổi trong một hình.

## Chữ

- Font Segoe UI (đặt `FontFamily="Segoe UI" FontSize="12"` trên Window).
- 12: nội dung, nhãn, nút. 13 SemiBold: tiêu đề mục. 14 Light: tiêu đề cửa sổ. 11: chân cửa sổ.
- Hướng dẫn ⓘ: 12.5, giãn dòng 20, rộng tối đa 420.
- `UseLayoutRounding="True"` và `TextOptions.TextFormattingMode="Display"` cho chữ nét trên màn
  hình 100%.

## Kích thước

| Thành phần | Kích thước |
|---|---|
| Cửa sổ | rộng 430; cao theo nội dung; có danh sách: cao cố định + MinHeight, đổi cỡ được |
| Thanh tiêu đề | 40; lề trái 16; ⓘ 32x32 (cột 36); "đóng" 54x32 (cột 58) |
| Mặt nền | Margin 10,0,10,10; Padding 14; bo 10 |
| Mục | Padding 12; bo 8; cách nhau 10 |
| Tiêu đề mục | cách nội dung 10 |
| Nút chính | 140 x 36, bo 6 |
| Nút phụ | cao 30, Padding 12,0, MinWidth 110, bo 6, cách nhau 8 |
| Ô nhập | cao 28, Padding 8,0, bo 6; ô số rộng 80 (hoặc 90) |
| ComboBox | cao 30, Padding 10,0, bo 6, thả xuống tối đa 320 |
| Checkbox / radio | 18 x 18, chữ cách 8 |
| SegmentRadio | cao 30, bo 6, cách nhau 8 |
| TileRadio | cao 58, bo 6, viền 2 khi chọn |
| Dòng danh sách | Padding 6,4, bo 4, cách 1 |
| DataGrid | dòng 30, đầu cột 32, ô Padding 9,0 |
| Thanh tiến trình | cao 8, bo 4 |
| Dòng trạng thái | Margin 2,0,2,12 (trên nút chính) |

## Trạng thái

| Trạng thái | Cách thể hiện |
|---|---|
| Rê chuột | nền nhạt hơn một bậc (`#DCE4EE` / `#18345F` / `#F2F7FC`) |
| Nhấn | nền đậm hơn một bậc (`#CFD8E3` / `#081529`) |
| Focus bàn phím | viền `#0C1E3F` (nút chính: viền `#7FA6D9`); bỏ khung chấm mặc định |
| Tắt | mờ 0.55 (nút phụ, ô nhập) / 0.45 (nút chính, checkbox, combo); con trỏ mũi tên |
| Chỉ đọc | nền `#F4F6F9` |
| Sai | viền Firebrick; câu lỗi Firebrick ở dòng trạng thái; nút chính tắt |
| Đang chạy | dòng trạng thái "Đang xử lý..."; nút chính tắt; có thanh tiến trình nếu lâu hơn 2 giây |
