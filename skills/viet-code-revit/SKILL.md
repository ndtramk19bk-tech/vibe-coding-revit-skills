---
name: viet-code-revit
description: Luật viết và sửa code Revit API cho nút bấm pyRevit (script.py, thư mục lib/) mà không bịa hàm. Dùng mỗi khi viết mới, sửa lỗi hoặc nâng cấp một tool pyRevit có gọi Revit API hay thư viện pyRevit, kể cả khi tool báo AttributeError, TypeError hoặc "no overload". Bắt buộc kiểm từng hàm trong tài liệu đúng phiên bản Revit trước khi dùng.
---

# Viết code Revit cho nút bấm pyRevit, không bịa hàm

Skill này dành cho code **chạy khi người dùng bấm nút** trên ribbon. Nó bổ sung cho Phần 4 của CLAUDE.md (luật kỹ thuật), không thay thế. Hai bên khác nhau thì làm theo CLAUDE.md.

Vì sao cần: Revit API đổi qua từng phiên bản, và trí nhớ của bạn trộn lẫn nhiều phiên bản. Một hàm "nghe rất quen" có thể không có trong bản Revit của tôi, hoặc tên gần đúng nhưng sai một chữ. **Đừng tin trí nhớ. Kiểm rồi mới viết.**

## 1. Code nút bấm khác code chạy qua MCP

Nếu bộ tool có cài thêm skill `pyrevit-library` hoặc `revit-scripting` của pyRevit: hai skill đó viết cho lúc bạn gửi script chạy thẳng trong Revit qua MCP. Khi viết code nút bấm, làm theo cột bên phải:

| | Chạy qua MCP | Nút bấm (skill này) |
|---|---|---|
| Lấy file đang mở | Biến `doc` do MCP đưa vào | `doc = revit.doc` (hoặc `__revit__.ActiveUIDocument.Document`) |
| Hỏi và báo người dùng | Không dùng hộp thoại | **Dùng `pyrevit.forms`** để hỏi, xác nhận, báo kết quả |
| Sửa model | Chạy thử khô, người dùng bấm Keep/Discard | **Mỗi lần bấm là một Transaction**, Ctrl+Z hoàn tác được |
| Trả kết quả | Gán biến `result` | Báo bằng `forms.alert` hoặc output window, bằng lời dễ hiểu |

## 2. Tra ở đâu (theo thứ tự ưu tiên)

### Nguồn 1: file tài liệu API đi kèm Revit trên máy (tốt nhất)
- Đường dẫn: `C:\Program Files\Autodesk\Revit <năm>\RevitAPI.xml` (phần UI nằm trong `RevitAPIUI.xml`). Lấy `<năm>` theo phiên bản Revit ở Phần 1 của CLAUDE.md.
- File này liệt kê **mọi class, hàm, thuộc tính đúng của phiên bản Revit đang cài**. Không cần mạng, không cần mở Revit.
- File rất lớn (khoảng 12 MB). **Không bao giờ đọc cả file.** Chỉ tìm bằng công cụ tìm kiếm (Grep) với mẫu chính xác, giới hạn số dòng trả về.
- Mỗi mục có dạng `<member name="X:Autodesk.Revit.DB.TenClass.TenMuc">`, chữ cái `X` cho biết loại:

| Ký hiệu | Nghĩa | Ví dụ mẫu tìm |
|---|---|---|
| `T:` | Class / kiểu | `name="T:Autodesk\.Revit\.DB\.RevitLinkGraphicsSettings"` |
| `M:` | Hàm (method) | `name="M:Autodesk\.Revit\.DB\.View\.SetFilterOverrides` |
| `P:` | Thuộc tính | `name="P:Autodesk\.Revit\.DB\.ElementId\.Value"` |
| `F:` | Giá trị của enum | `name="F:Autodesk\.Revit\.DB\.BuiltInCategory\.OST_Walls"` |
| `#ctor` | Hàm tạo mới (gọi bằng `TenClass(...)` trong Python) | `name="M:Autodesk\.Revit\.DB\.ElementId\.#ctor` |

- Phần trong ngoặc sau tên hàm là **kiểu của từng tham số**. Đọc kỹ để truyền đúng kiểu, và để biết hàm có mấy cách gọi.
- Thuộc tính có tham số, ví dụ `P:Autodesk.Revit.DB.Element.Parameter(Autodesk.Revit.DB.BuiltInParameter)`, trong Python gọi là `element.get_Parameter(BuiltInParameter.XXX)`.
- Không thấy ở class đang dùng thì có thể mục đó khai báo ở **class cha**. Ví dụ `Name` của view khai báo ở `Element` (`P:Autodesk.Revit.DB.Element.Name`). Thử ở các class cha hay gặp (`Element`, `ElementType`, `View`, `FamilyInstance`). Vẫn không chắc thì xem cây kế thừa của class đó trên revitapidocs.com.
- Đọc thêm vài dòng `<summary>` ngay dưới mục tìm được: chỗ đó thường ghi điều kiện dùng, lỗi có thể xảy ra, hoặc chữ *deprecated* (sắp bỏ).
- **So phiên bản:** máy cài nhiều bản Revit thì tìm cùng một mẫu trong file XML của từng năm. Ví dụ `P:Autodesk.Revit.DB.ElementId.IntegerValue` có trong file của Revit 2024 và 2025, **không có** trong file của Revit 2026.
- Không có file này (máy không cài Revit, bản Revit cũ không kèm file, đang làm trên Claude Code web) thì chuyển sang nguồn 2 hoặc 3, và nói rõ với tôi.

### Nguồn 2: MCP của pyRevit (chỉ khi đã cài và đang bật)
- Chỉ dùng khi danh sách công cụ của bạn **thật sự có** các lệnh này. Không có thì bỏ qua, đừng giả định.
- `lookup_revit_api`: tra class/hàm trong Revit đang mở, trả về tên gần đúng nếu gõ sai.
- `lookup_revit_api_versions`: hàm có từ Revit năm nào, bị bỏ từ năm nào, nên dùng gì thay.
- `lookup_pyrevit_api`: tra hàm trong thư viện pyRevit.

### Nguồn 3: revitapidocs.com
- Mở đúng năm phiên bản, ví dụ `https://www.revitapidocs.com/2025/`. Ghi lại trang đã xem.

### Hàm của thư viện pyRevit (`pyrevit.revit`, `pyrevit.forms`, `pyrevit.compat`…)
- Tra trong **mã nguồn pyRevit đã cài trên máy**: `%APPDATA%\pyRevit-Master\pyrevitlib\pyrevit\` (cài cho một người dùng) hoặc `C:\Program Files\pyRevit-Master\pyrevitlib\pyrevit\` (cài cho cả máy). Phiên bản ghi trong file `pyrevitlib\pyrevit\version`.
- Tìm `def ten_ham` hoặc `class TenClass` trong **cả thư mục** `pyrevitlib`, vì vị trí file khác nhau giữa các bản pyRevit. Đọc chữ ký và phần mô tả của hàm trước khi gọi.
- **Không tin danh sách hàm** trong skill khác hay bài trên mạng. Có hàm chỉ có ở bản pyRevit mới. Ví dụ `query.find_level` có ở pyRevit 7 nhưng không có ở pyRevit 6.5.
- Không tìm thấy mã nguồn thì xem tài liệu pyRevit trên GitHub (`github.com/pyrevitlabs/pyrevit`), và báo tôi là chưa kiểm được trên máy.

## 3. Quy trình mỗi lần viết hoặc sửa code

1. **Xác định phiên bản:** Revit và pyRevit lấy ở Phần 1 của CLAUDE.md. Thiếu thì hỏi tôi trước.
2. **Liệt kê trước khi viết:** các class, hàm, thuộc tính, giá trị enum của Revit API và các hàm pyRevit bạn định dùng.
3. **Kiểm từng mục** theo mục 2. Đánh dấu cho mình:
   - ✓ đã kiểm, kèm nguồn (ví dụ "RevitAPI.xml 2025");
   - ⚠ chưa kiểm được.
4. **Chỉ viết code bằng mục ✓.** Mục ⚠ thì nói với tôi trước, đề xuất cách khác, hoặc nói rõ cần tôi bấm thử trên file mẫu.
5. **Chỗ phụ thuộc phiên bản:** ghi chú ngay trong code (ví dụ `# Revit 2024+: ...`) và gom vào `lib/[ten_bo_tool]/compat.py`, không rải trong từng `script.py`.
6. **Khi tool báo lỗi kiểu** `AttributeError: ... has no attribute ...`, `TypeError: expected ..., got ...`, `Multiple targets could match` hoặc `no overload`: gần như chắc chắn là sai tên hoặc sai kiểu tham số. **Tra lại chữ ký**, đừng đoán một tên mới rồi thử tiếp.
7. **Không bọc lỗi bằng `try/except` trống** để tool "chạy được". Cách đó giấu luôn hàm bị gọi sai, và tool âm thầm làm sai model.

## 4. Báo lại cho tôi

Trong báo cáo cuối (mục 6, Phần 2 của CLAUDE.md), thêm một bảng ngắn, **chỉ ghi hàm mới dùng lần này**:

| Hàm mới dùng | Đã kiểm ở | Ghi chú phiên bản |
|---|---|---|
| `View.SetFilterOverrides` | RevitAPI.xml 2025 | Có từ lâu, không đổi |
| `ElementId.Value` | RevitAPI.xml 2025 | Chỉ có từ Revit 2024, đã đi qua `compat.py` |

Còn mục ⚠ thì ghi rõ ở đây, và nói tôi cần bấm thử gì để biết nó chạy đúng.

## 5. Tiết kiệm lượt dùng

- Tìm bằng mẫu chính xác, mỗi lần chỉ lấy vài dòng. Không đọc cả file XML hay cả thư mục pyRevit.
- Hàm đã kiểm trong phiên làm việc này, hoặc đã có trong code đang chạy đúng của bộ tool, thì không cần kiểm lại.
- Kiểm nhiều hàm của cùng một class thì tìm một lần theo tên class (ví dụ `Autodesk\.Revit\.DB\.OverrideGraphicSettings\.`), rồi lọc trong kết quả.
