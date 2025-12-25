# Cách tạo ra 1 project python chuẩn chỉ
- B1) Gõ: python3 -m venv .venv
+ Trong đó:
    - **-m venv**: chạy module có tên venv (module chuẩn của Python để tạo virtual environment)
    - **.venv**: tên thư mục môi trường ảo sẽ được tạo trong project (bạn có thể đặt tên khác, nhưng .venv là convention phổ biến)
    => Kết luận: Tạo một môi trường Python riêng biệt trong thư mục .venv.
```py
+ Trong .venv sẽ có:
    - Một bản python riêng (trỏ đến python interpreter)
    - pip riêng
    - Folder chứa toàn bộ packages cài cho project
    - Các script activate/deactivate
+ Mục tiêu là: tách dependencies của project khỏi Python global.

.venv là nơi chứa:
- Python interpreter riêng
- Thư viện cài đặt (requests, dotenv,...)
- Nó là môi trường chạy, không phải code/app của bạn
- Code project phải ở root (hoặc trong folder src/ nếu muốn cấu trúc lớn hơn)
```

- B2) Gõ: source .venv/bin/activate
+ Sau khi đã tạo .venv, lệnh này dùng để activate (bật) môi trường đó. Trong đó:
    - **source**: source là lệnh của shell (bash/zsh) để chạy một script trong current shell session
    - **.venv/bin/activate**: .venv/bin/activate là script activate của virtualenv
    => Kết luận: Bật môi trường ảo .venv lên để khi bạn chạy python/pip thì nó dùng môi trường này.
```py
+ Khi activate xong sẽ có gì thay đổi ?
    - Terminal sẽ hiện thêm prefix: (.venv)
    - python trỏ về: .venv/bin/python
    - pip trỏ về: .venv/bin/pip
    - packages bạn cài sẽ nằm trong .venv thay vì global
```

> Bonus thêm
```py
+ Nếu không dùng venv:
    - Project này cài lib sẽ dính vào Python chung của máy
    - Dễ bị xung đột version giữa các project
    - Khi share project cho người khác sẽ gặp cảnh: máy anh chạy được, máy em không chạy
```

# Cách tạo ra file requirements.txt 1 cách chuẩn chỉ
- ========== pip freeze > requirements.txt ==========
- Trong đó: +++ pip freeze +++ sẽ liệt kê ra toàn bộ các package Python đang được cài trong môi trường hiện tại (thường là virtualenv .venv) theo format: tên_package==phiên_bản
- Tóm lại: pip freeze = chụp lại danh sách thư viện đang có trong môi trường Python hiện tại

# Những mục đích chính của file requirements.txt
- Liệt kê tất cả các thư viện (dependencies) mà dự án Python của bạn cần để chạy
- Chỉ định phiên bản cụ thể của mỗi thư viện để đảm bảo tính ổn định của dự án

# Các câu lệnh chạy dự án
- **pip install --upgrade pip**
- **pip install -r requirements.txt**
- **python tên_file.py** hoặc **python3 tên_file.py**

# Nội dung dự án

# Hướng dẫn đóng gói file python .py thành file cài đặt .exe
> **Lưu ý: sử dụng module `venv` của Python để tạo một môi trường ảo.**
- B1) Tạo một môi trường ảo: **python3 -m venv .venv** (Lệnh này sẽ tạo một thư mục .venv trong thư mục dự án của bạn, chứa môi trường ảo.)
- B2) Kích hoạt môi trường ảo: **source .venv/bin/activate**
- B3) **pip install pyinstaller**
- B4) Di chuyển đến thư mục chứa file Python, sau đó chạy lệnh: **pyinstaller --onefile your_script.py**
Trong đó: 
- **--onefile**: đóng gói tất cả vào một file .exe duy nhất
- **your_script.py**: file Python chính của bạn
> Các tùy chọn hữu ích
- **--noconsole**: ẩn cửa sổ console khi chạy (hữu ích cho ứng dụng GUI)
- **--icon=icon.ico**: thêm icon cho file .exe (Chỉ áp dụng file có đuôi là ico)
- **--name=AppName**: đặt tên cho file .exe
- **-w**: Tạo ra ứng dụng dạng Windows (GUI) mà không hiển thị cửa sổ console/terminal. Hữu ích cho các ứng dụng đồ họa như các ứng dụng Tkinter, PyQt, wxPython, v.v.
- B6) PyInstaller sẽ tạo một thư mục dist chứa file .exe của bạn, 1 folder build và 1 file .spec