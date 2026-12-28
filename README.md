# Portfolio Vương Văn Thông

Website tĩnh chạy trên GitHub Pages: https://kurikosho.github.io/my_resume/

| Trang | Tiếng Việt | English |
|---|---|---|
| Trang chủ | `index.html` | `en/index.html` |
| CV | `cv.html` | `en/cv.html` |
| Hồ sơ năng lực | `ho-so-nang-luc.html` | `en/capability-profile.html` |

Bản PDF nằm trong `files/`. `cv-en.html` chỉ chuyển hướng link cũ sang `en/cv.html`.

## Cập nhật nội dung

Không sửa trực tiếp các file HTML, vì chúng được sinh ra từ `tools/`:

- `tools/content.py`: dự án, năng lực, công nghệ (tiếng Việt)
- `tools/build.py`: khung trang và các câu còn lại
- `tools/i18n/en.json`: bản dịch, dạng `"câu tiếng Việt": "bản dịch"`

```bash
python3 tools/build.py --pdf
```

Khi đổi một câu tiếng Việt, đổi luôn khóa tương ứng trong file dịch. Nếu thiếu, lệnh trên sẽ báo câu chưa dịch.

## Thêm ngôn ngữ

1. Chép `tools/i18n/en.json` thành `tools/i18n/<mã>.json` và dịch phần giá trị.
2. Thêm một dòng vào `LANGS` trong `tools/build.py`.
3. Chạy lại lệnh trên. Nút chuyển ngôn ngữ tự có thêm mục mới.
