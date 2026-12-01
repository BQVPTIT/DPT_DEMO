# DPT_DEMO

Tìm 5 ảnh chân dung giống nhất với ảnh đầu vào. Kho có 500 ảnh.

## Cài đặt

1. Dùng Python 3.10. Đặt thư mục ở đường dẫn không dấu, vì dlib không đọc được đường dẫn tiếng Việt trên Windows.
2. Chạy `pip install -r requirements.txt`. Nếu cài dlib báo lỗi, cài CMake và Visual Studio Build Tools (C++) rồi chạy lại.
3. Tải http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2, giải nén, rồi đặt tệp
   `shape_predictor_68_face_landmarks.dat` vào thư mục `models/` (tự tạo thư mục này).

## Chạy

```
python giao_dien_demo.py
```

Bấm "Chọn từ CSDL…" để lấy một ảnh có sẵn, hoặc "Tải ảnh…" để dùng ảnh JPG trên máy.
