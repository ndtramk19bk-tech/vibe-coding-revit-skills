# giao-dien-tool

Skill cho Claude: giao diện cửa sổ WPF thống nhất cho tool pyRevit (Python / IronPython 2.7),
kèm bộ style `ui_kit` dùng được ngay và hai cửa sổ mẫu.

## Cài skill

- **Claude Code**: giải nén để có thư mục `giao-dien-tool/` (chứa `SKILL.md`) trong
  `~/.claude/skills/` (mọi project) hoặc `<project>/.claude/skills/` (một project).
- **Claude.ai / Claude Desktop**: Settings > Capabilities > Skills > Upload skill, chọn file .zip.

Sau đó chỉ cần nhờ Claude làm hoặc sửa giao diện tool pyRevit; skill tự được dùng.

## Nội dung

| Đường dẫn | Nội dung |
|---|---|
| `SKILL.md` | quy tắc giao diện, bảng style, mẫu bố cục, lỗi hay gặp |
| `references/` | màu - chữ - kích thước - trạng thái; XAML từng mẫu bố cục; modal / modeless / dockable panel trong Revit |
| `lib/ui_kit/` | thư viện chép vào `<ten>.extension/lib/`: `styles` (bộ style + marker), `window` (khung, header ⓘ / đóng, vị trí, Esc), `forms` (đọc số, báo lỗi ô, mục thu gọn, thông báo nhanh), `lang` (song ngữ Anh / Việt) |
| `templates/` | `MauCuaSo.pushbutton` (modal), `MauModeless.pushbutton` (modeless + ExternalEvent) |
| `scripts/kiem_tra.py` | kiểm tra tĩnh XAML và code (Python 3, không cần Revit) |
| `assets/minh-hoa-cua-so.png` | ảnh mô phỏng giao diện (HTML, không phải chụp từ Revit) |

## Yêu cầu

Revit 2023-2026, pyRevit với engine IronPython 2.7 (mặc định). Thư viện và mẫu đã qua kiểm tra
tĩnh (cú pháp IronPython 2.7, pyflakes, XAML, import với module Revit giả lập); hãy mở thử trong
Revit trước khi dùng rộng.
