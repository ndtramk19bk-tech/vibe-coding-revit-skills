# Skill cho khóa học Vibe Coding Revit với Claude

Các skill dùng kèm khóa học **Vibe Coding Revit với Claude** (Point Edu). Skill là một file hướng dẫn mà Claude đọc khi gặp đúng loại việc, để làm việc đó theo đúng cách bạn muốn.

## Danh sách skill

| Skill | Dùng khi nào | Làm gì |
|---|---|---|
| [`viet-code-revit`](skills/viet-code-revit/SKILL.md) | Viết mới hoặc sửa code của nút bấm pyRevit | Bắt Claude **kiểm từng hàm Revit API đúng phiên bản Revit của bạn** trước khi dùng, để không bịa hàm. Cuối mỗi lần làm, Claude báo lại đã kiểm hàm nào, ở đâu |

## `viet-code-revit` kiểm hàm ở đâu

Claude tra theo thứ tự:

1. **File `RevitAPI.xml` đi kèm Revit trên máy bạn** (`C:\Program Files\Autodesk\Revit <năm>\`). File này ghi đúng tên mọi hàm của phiên bản đang cài, không cần mạng, không cần mở Revit.
2. **MCP của pyRevit**, nếu bạn đã cài và bật.
3. **revitapidocs.com**, chọn đúng năm phiên bản.

Hàm của thư viện pyRevit thì Claude tra trong mã nguồn pyRevit đã cài trên máy, vì mỗi bản pyRevit có bộ hàm khác nhau.

Skill này **không gửi dữ liệu ra ngoài**, **không chạy chương trình nào**, chỉ là một file chữ hướng dẫn cách tra cứu.

## Cách cài

Skill đặt trong thư mục bộ tool của bạn, theo đường dẫn:

```
[TenBoTool].extension/
└── .claude/
    └── skills/
        └── viet-code-revit/
            └── SKILL.md
```

### Cách 1: nhờ Claude cài (khuyên dùng)

Mở tab Code trong app Claude, chọn thư mục bộ tool, rồi gõ:

```
Mình muốn cài skill từ repo GitHub này: https://github.com/ndtramk19bk-tech/vibe-coding-revit-skills/tree/main/skills/viet-code-revit. Trước khi cài, bạn làm giúp mình mấy việc:
1. Đọc file README, tóm tắt ngắn skill này dùng để làm gì và có ích gì cho công việc Revit của mình.
2. Đọc hết các file của skill, xem nó có gửi dữ liệu ra ngoài mạng không, có chạy lệnh lạ không, có đụng tới file ngoài thư mục này không. Có gì đáng ngờ thì chỉ rõ cho mình.
3. Kết luận: có an toàn với máy mình không, có nên cài không.
Chưa cài gì cả. Mình đồng ý thì bạn mới cài.
```

Bạn đồng ý thì Claude tạo thư mục và chép file `SKILL.md` vào đúng chỗ.

### Cách 2: tự tải

1. Mở [file SKILL.md](skills/viet-code-revit/SKILL.md), bấm nút **Download raw file** (biểu tượng mũi tên xuống) ở góc trên bên phải.
2. Trong thư mục bộ tool, tạo thư mục `.claude\skills\viet-code-revit\`.
3. Chép file `SKILL.md` vừa tải vào thư mục đó. Giữ nguyên tên `SKILL.md`.

### Sau khi cài

Mở `CLAUDE.md` của bộ tool, tìm mục **Skill của bộ tool** và ghi thêm một dòng, để Claude biết skill này **bắt buộc** khi viết code:

```
- `viet-code-revit`: bắt buộc đọc mỗi khi viết mới hoặc sửa code của nút bấm.
```

File `CLAUDE.md` mẫu của khóa học đã có sẵn dòng này.

## Cập nhật

Khi repo có bản mới, tải lại `SKILL.md` và chép đè lên file cũ. Các luật riêng bạn đã ghi thêm trong `CLAUDE.md` của bộ tool không bị ảnh hưởng.
