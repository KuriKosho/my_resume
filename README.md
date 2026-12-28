# Portfolio Vương Văn Thông

Website tĩnh chạy trên GitHub Pages: https://kurikosho.github.io/my_resume/

| Trang | Nội dung |
|---|---|
| `index.html` | Trang chủ |
| `cv.html`, `cv-en.html` | CV tiếng Việt, tiếng Anh |
| `ho-so-nang-luc.html` | Hồ sơ năng lực đầy đủ |
| `files/` | Bản PDF để tải |

## Cập nhật nội dung

Các file HTML được sinh ra từ `tools/build.py`, nên hãy sửa ở đó:

```bash
python3 tools/build.py --pdf
```

Bỏ `--pdf` nếu chỉ cần HTML. Xuất PDF cần Chrome hoặc Chromium. Giao diện nằm ở `assets/style.css`.
