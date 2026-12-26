import os
import base64
import requests
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__, static_folder=None)

API_KEY = os.getenv("PLANT_ID_API_KEY", "").strip()
API_URL = "https://plant.id/api/v3/health_assessment"

@app.get("/")
def home():
    return send_from_directory(".", "index.html")

@app.post("/analyze-leaf")
def analyze_leaf():
    if not API_KEY or API_KEY == "DAN_API_KEY_VAO_DAY":
        return jsonify({
            "error": "Bạn chưa nhập API Key. Mở file .env và dán Plant.id API Key vào."
        }), 400

    uploaded = request.files.get("image")
    if not uploaded or not uploaded.filename:
        return jsonify({"error": "Bạn chưa chọn hoặc chụp ảnh."}), 400

    if not uploaded.mimetype or not uploaded.mimetype.startswith("image/"):
        return jsonify({"error": "Tệp tải lên không phải hình ảnh."}), 400

    image_bytes = uploaded.read()
    if not image_bytes:
        return jsonify({"error": "Ảnh trống. Hãy chọn ảnh khác."}), 400
    if len(image_bytes) > 15 * 1024 * 1024:
        return jsonify({"error": "Ảnh quá lớn (tối đa 15 MB)."}), 400

    encoded = base64.b64encode(image_bytes).decode("ascii")

    try:
        response = requests.post(
            API_URL,
            params={
                "details": "description,treatment,common_names",
                "language": "vi"
            },
            headers={
                "Api-Key": API_KEY,
                "Content-Type": "application/json"
            },
            json={
                "images": [encoded],
                "health": "all",
                "similar_images": True
            },
            timeout=90
        )

        if not response.ok:
            try:
                detail = response.json()
            except ValueError:
                detail = response.text[:1000]
            return jsonify({
                "error": f"Plant.id trả lỗi HTTP {response.status_code}.",
                "detail": detail
            }), 502

        payload = response.json()
        result = payload.get("result") or {}
        health = result.get("is_healthy") or {}
        disease_block = result.get("disease") or {}
        diseases = disease_block.get("suggestions") or []
        plant_block = result.get("classification") or {}
        plants = plant_block.get("suggestions") or []

        plant_name = "Chưa xác định được tên cây"
        if plants:
            first_plant = plants[0]
            plant_name = first_plant.get("name") or plant_name

        healthy_binary = health.get("binary")
        healthy_probability = health.get("probability")
        if healthy_binary is True:
            health_text = "Có vẻ khỏe mạnh"
        elif healthy_binary is False:
            health_text = "Có dấu hiệu không khỏe"
        else:
            health_text = "Chưa đủ dữ liệu để kết luận"

        disease_results = []
        for item in diseases[:5]:
            name = item.get("name", "Vấn đề chưa xác định")
            probability = item.get("probability")
            confidence = f"{probability * 100:.1f}%" if isinstance(probability, (int, float)) else "Chưa có"
            details = item.get("details") or {}
            description = details.get("description", "")
            treatment = details.get("treatment", "")
            disease_results.append({
                "name": name,
                "confidence": confidence,
                "description": description,
                "treatment": treatment
            })

        if not disease_results:
            disease_results = [{
                "name": "AI chưa đưa ra bệnh cụ thể",
                "confidence": "—",
                "description": "Ảnh có thể chưa thể hiện rõ triệu chứng hoặc dữ liệu nhận diện chưa đủ.",
                "treatment": "Chụp lại lá ở nơi đủ sáng, lấy nét rõ cả vùng bị ảnh hưởng và thử lại."
            }]

        return jsonify({
            "plant": plant_name,
            "health": health_text,
            "health_probability": (
                f"{healthy_probability * 100:.1f}%"
                if isinstance(healthy_probability, (int, float)) else "Chưa có"
            ),
            "diseases": disease_results,
            "note": "Kết quả AI chỉ mang tính tham khảo. Cần kiểm tra thực tế trước khi xử lý hoặc phun thuốc."
        })

    except requests.Timeout:
        return jsonify({"error": "AI phản hồi quá lâu. Hãy thử lại với ảnh nhỏ hơn."}), 504
    except requests.RequestException as exc:
        return jsonify({"error": f"Không kết nối được Plant.id: {exc}"}), 502
    except Exception as exc:
        app.logger.exception("Lỗi phân tích ảnh")
        return jsonify({"error": f"Lỗi máy chủ: {exc}"}), 500

if __name__ == "__main__":
    print("AI AGRICULTURE đang chạy tại http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
