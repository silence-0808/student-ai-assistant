async function send() {
    const input = document.getElementById("input");
    const text = input.value.trim();

    if (!text) return;

    addMessage("user", text);
    input.value = "";

    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message: text })
        });

        const data = await res.json();

        if (data.reply) {
            addMessage("ai", data.reply);
        } else {
            addMessage("ai", "错误：" + data.error);
        }

    } catch (err) {
        addMessage("ai", "网络错误：" + err.message);
    }
}


// ===== 上传PDF =====
async function uploadPDF() {
    const file = document.getElementById("pdfFile").files[0];

    if (!file) {
        alert("请选择PDF");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch("/upload_pdf", {
        method: "POST",
        body: formData
    });

    const data = await res.json();

    addMessage("ai", "📄 已学习PDF：" + data.filename);
}


// ===== UI =====
function addMessage(role, text) {
    const box = document.getElementById("chatBox");

    const div = document.createElement("div");
    div.className = "msg " + role;

    div.innerText = text;

    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}