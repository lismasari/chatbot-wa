from flask import Flask, request
import requests
import json
from rapidfuzz import fuzz

app = Flask(__name__)

# ==================================================
# TOKEN FONNTE
# ==================================================
TOKEN = "ISI_TOKEN_FONNTE_KAMU"

# ==================================================
# LOAD DATA JSON
# ==================================================
try:
    with open("data.json", "r", encoding="utf-8") as file:
        data = json.load(file)
    print("✅ data.json berhasil dimuat")
except Exception as e:
    data = []
    print("❌ Error load JSON:", e)

# ==================================================
# MENU AWAL
# ==================================================
menu_awal = """🎓 Selamat Datang di Smart PMB Sains Data

Silakan pilih:
1. Biaya Kuliah
2. Cara Pendaftaran
3. Beasiswa
4. Fasilitas
5. Prospek Kerja
6. Visi Misi
7. Kontak

Atau ketik pertanyaan langsung 😊
"""

# ==================================================
# CHATBOT LOGIC
# ==================================================
def chatbot_response(msg):

    if not msg:
        return "Pesan kosong ❌"

    msg = msg.lower().strip()

    # ================= MENU ANGKA =================
    if msg in ["1", "biaya"]:
        return "💰 Biaya kuliah: 5.300.000 (semester 1), 2.950.000 (semester 2-8)"

    if msg in ["2", "daftar", "pendaftaran"]:
        return "📝 Daftar di: https://pmb.upgrisba.ac.id"

    if msg in ["3", "beasiswa", "kip"]:
        return "🎓 Tersedia KIP-K dan beasiswa lainnya"

    if msg in ["4", "fasilitas"]:
        return "🏫 Fasilitas: Lab AI, Lab Komputer, Perpustakaan"

    if msg in ["5", "prospek", "kerja"]:
        return "💼 Prospek: Data Scientist, AI Engineer, Data Analyst"

    if msg in ["6", "visi", "misi"]:
        return "🌟 Visi: Unggul di bidang AI & Data Science"

    if msg in ["7", "kontak"]:
        return "📞 0813xxxxxxx / 0823xxxxxxx"

    # ================= SAPAAN =================
    if msg in ["halo", "hai", "hi", "hello", "menu"]:
        return menu_awal

    # ================= FUZZY MATCHING =================
    best_score = 0
    best_answer = None

    for item in data:
        for keyword in item.get("keywords", []):
            score = fuzz.token_set_ratio(msg, keyword.lower())

            if score > best_score:
                best_score = score
                best_answer = item.get("jawaban")

    # LOWER THRESHOLD = LEBIH AKURAT
    if best_score >= 60 and best_answer:
        return best_answer

    return "Maaf 😅 tidak ditemukan. Ketik *menu* untuk bantuan."


# ==================================================
# WEB ROUTE CHECK
# ==================================================
@app.route("/", methods=["GET"])
def home():
    return "BOT AKTIF ✅", 200


# ==================================================
# WEBHOOK FONNTE
# ==================================================
@app.route("/webhook", methods=["POST"])
def webhook():

    try:
        req = request.get_json()

        if req is None:
            req = request.form.to_dict()

        print("🔥 DATA MASUK:", req)

        # ================= AMBIL DATA (AMAN MULTI FORMAT) =================
        sender = (
            req.get("sender") or
            req.get("from") or
            req.get("phone") or
            req.get("chat_id")
        )

        message = (
            req.get("message") or
            req.get("text") or
            req.get("chat")
        )

        print("👤 sender:", sender)
        print("💬 message:", message)

        if not sender or not message:
            print("❌ Data tidak lengkap")
            return "NO DATA", 200

        # ================= RESPONSE BOT =================
        reply = chatbot_response(message)
        print("🤖 reply:", reply)

        # ================= KIRIM BALASAN =================
        res = requests.post(
            "https://api.fonnte.com/send",
            headers={
                "Authorization": TOKEN
            },
            data={
                "target": sender,
                "message": reply
            }
        )

        print("📤 FONNTE RESPONSE:", res.text)

    except Exception as e:
        print("❌ ERROR:", e)

    return "OK", 200


# ==================================================
# RUN APP
# ==================================================
if __name__ == "__main__":
    print("🚀 BOT RUNNING di http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)