from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv
import json
import os
from pypdf import PdfReader

app = Flask(__name__)

load_dotenv()

# ================== DeepSeek ==================
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# ================== memory ==================
MEMORY_FILE = "memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_memory(data):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

memory = load_memory()

# ================== PDF ==================
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

pdf_content = ""


@app.route("/")
def index():
    return render_template("index.html")


# ================== 聊天 ==================
@app.route("/chat", methods=["POST"])
def chat():
    global memory, pdf_content

    try:
        user_msg = request.json.get("message", "")

        memory.append({
            "role": "user",
            "content": user_msg
        })

        messages = [
            {
                "role": "system",
                "content": f"你是大学生学习助手。请优先根据以下资料回答问题：\n{pdf_content[:3000]}"
            }
        ] + memory[-10:]

        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            temperature=0.7
        )

        ai_msg = response.choices[0].message.content

        memory.append({
            "role": "assistant",
            "content": ai_msg
        })

        save_memory(memory)

        return jsonify({
            "reply": ai_msg
        })

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({
            "error": str(e)
        }), 500


# ================== 上传PDF ==================
@app.route("/upload_pdf", methods=["POST"])
def upload_pdf():
    global pdf_content

    try:
        file = request.files["file"]

        path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(path)

        reader = PdfReader(path)

        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

        pdf_content = text

        return jsonify({
            "filename": file.filename,
            "content_preview": text[:1000]
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)