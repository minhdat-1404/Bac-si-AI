AI AGRICULTURE - HƯỚNG DẪN CHẠY

1. Cài Python 3.10 trở lên.
2. Mở thư mục này bằng Visual Studio Code.
3. Mở Terminal trong VS Code và chạy:
   python -m pip install -r requirements.txt
4. Đổi tên file .env.example thành .env.
5. Đăng ký/lấy API Key Plant.id (Kindwise), sau đó dán vào file .env:
   PLANT_ID_API_KEY=API_KEY_CUA_BAN
   Không chia sẻ API Key và không đưa file .env lên GitHub.
6. Chạy:
   python app.py
7. Mở trình duyệt tại:
   http://127.0.0.1:5000

LƯU Ý:
- Cần Internet và API Key Plant.id hợp lệ; dịch vụ có thể yêu cầu gói dùng thử/trả phí hoặc giới hạn lượt.
- Camera thường hoạt động trên localhost. Nếu mở website từ điện thoại, cần HTTPS và máy chủ có thể truy cập từ điện thoại.
- Không chạy index.html bằng cách mở file trực tiếp; hãy chạy app.py như hướng dẫn.
- Kết quả AI chỉ mang tính tham khảo, cần xác minh trước khi xử lý cây hoặc dùng thuốc.
