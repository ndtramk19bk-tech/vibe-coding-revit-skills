# Skill cho khóa học Vibe Coding Revit với Claude

Các skill dùng kèm khóa học **Vibe Coding Revit với Claude** (Point Edu). Skill là một thư mục hướng dẫn mà Claude đọc khi gặp đúng loại việc, để làm việc đó theo đúng cách bạn muốn.

## Danh sách skill

| Skill | Dùng khi nào | Làm gì |
|---|---|---|
| [`viet-code-revit`](skills/viet-code-revit/SKILL.md) | Viết mới hoặc sửa code của nút bấm pyRevit | Bắt Claude **kiểm từng hàm Revit API đúng phiên bản Revit của bạn** trước khi dùng, để không bịa hàm. Cuối mỗi lần làm, Claude báo lại đã kiểm hàm nào, ở đâu |
| [`giao-dien-tool`](skills/giao-dien-tool/SKILL.md) | Làm hoặc sửa cửa sổ (WPF) của tool pyRevit | Mọi cửa sổ tool **cùng một kiểu**: cùng khung, màu, cỡ chữ, cách báo lỗi. Kèm bộ style `ui_kit` dùng được ngay, 2 cửa sổ mẫu và script kiểm tra trước khi mở Revit |

![Cửa sổ mẫu của giao-dien-tool](skills/giao-dien-tool/assets/minh-hoa-cua-so.png)

`giao-dien-tool` là phong cách giao diện của giảng viên. Bạn dùng luôn, hoặc làm skill phong cách của riêng mình từ ảnh chụp giao diện bạn thích (chương 3 của khóa học).

## An toàn

Cả hai skill **không gửi dữ liệu ra ngoài mạng** và **không tự chạy chương trình nào**.
- `viet-code-revit` chỉ là một file chữ hướng dẫn cách tra cứu.
- `giao-dien-tool` có code Python để chép vào bộ tool. Code đó chỉ ghi file cài đặt nhỏ vào `%APPDATA%\<tên bộ tool>\`: ngôn ngữ bạn chọn, vị trí cửa sổ và các giá trị bạn nhập lần trước. Script `scripts/kiem_tra.py` chỉ đọc code của bạn để kiểm tra, không sửa gì.

## Cách cài

Mỗi skill là một thư mục, đặt trong thư mục bộ tool của bạn:

```
[TenBoTool].extension/
└── .claude/
    └── skills/
        ├── viet-code-revit/
        │   └── SKILL.md
        └── giao-dien-tool/
            ├── SKILL.md
            └── ... (giữ nguyên các thư mục con)
```

### Cách 1: nhờ Claude cài (khuyên dùng)

Mở tab Code trong app Claude, chọn thư mục bộ tool, rồi gõ (đổi `[tên skill]` thành `viet-code-revit` hoặc `giao-dien-tool`):

```
Mình muốn cài skill từ repo GitHub này: https://github.com/ndtramk19bk-tech/vibe-coding-revit-skills/tree/main/skills/[tên skill]. Trước khi cài, bạn làm giúp mình mấy việc:
1. Đọc file README, tóm tắt ngắn skill này dùng để làm gì và có ích gì cho công việc Revit của mình.
2. Đọc hết các file của skill, xem nó có gửi dữ liệu ra ngoài mạng không, có chạy lệnh lạ không, có đụng tới file ngoài thư mục này không. Có gì đáng ngờ thì chỉ rõ cho mình.
3. Kết luận: có an toàn với máy mình không, có nên cài không.
Chưa cài gì cả. Mình đồng ý thì bạn mới cài.
```

Bạn đồng ý thì Claude tạo thư mục và chép skill vào đúng chỗ.

### Cách 2: tự tải

1. Trên trang repo, bấm nút xanh **Code** → **Download ZIP**, rồi giải nén.
2. Trong thư mục bộ tool, tạo thư mục `.claude\skills\`.
3. Chép **cả thư mục** skill (trong `skills\` của file vừa giải nén) vào `.claude\skills\`. Giữ nguyên tên thư mục và các file bên trong.

### Sau khi cài

Mở `CLAUDE.md` của bộ tool, tìm mục **Skill của bộ tool** và ghi thêm một dòng cho mỗi skill, để Claude biết skill đó **bắt buộc**:

```
- `viet-code-revit`: bắt buộc đọc mỗi khi viết mới hoặc sửa code của nút bấm.
- `giao-dien-tool`: mọi cửa sổ WPF bắt buộc làm theo skill này.
```

File `CLAUDE.md` mẫu của khóa học đã có sẵn chỗ cho hai dòng này.

## Cập nhật

Khi repo có bản mới, tải lại thư mục skill và chép đè lên thư mục cũ. Các luật riêng bạn đã ghi thêm trong `CLAUDE.md` của bộ tool không bị ảnh hưởng.
