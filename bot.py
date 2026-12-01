import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ቁልፎቹን በደህንነት ከሰርቨሩ (Environment Variables) ያነባል
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent?key={GEMINI_API_KEY}"

# Render ነጻ ሰርቨር ቦቱን እንዳያቋርጠው የሚያገለግል ትንሽ ዌብ ሰርቨር
class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Beki AI Bot is running!")

def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), SimpleHandler)
    server.serve_forever()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ሰላም! እኔ Beki AI ነኝ ✦\nበአማርኛም ሆነ በእንግሊዝኛ የፈለግከውን ጥያቄ ጠይቀኝ!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    await update.message.chat.send_action(action="typing")

    payload = {
        "system_instruction": {
            "parts": [{
                "text": "ስምህ Beki AI ነው። የተሰራኸውም በቤኪ (Beki) ነው። ሁልጊዜ በትህትና፣ በግልጽ እና ተጠቃሚው በጠየቀበት ቋንቋ መልስ ስጥ።"
            }]
        },
        "contents": [
            {"role": "user", "parts": [{"text": user_text}]}
        ]
    }

    try:
        response = requests.post(API_URL, json=payload)
        data = response.json()

        if "error" in data:
            reply = f"❌ ስህተት ተፈጥሯል፦ {data['error']['message']}"
        else:
            reply = data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        reply = "❌ የኢንተርኔት ወይም የግንኙነት ችግር አጋጥሟል።"

    await update.message.reply_text(reply)

if __name__ == "__main__":
    # ዌብ ሰርቨሩን በጀርባ (Background) ያስነሳል
    threading.Thread(target=run_web_server, daemon=True).start()
    
    print("Beki AI ቴሌግራም ቦት ሰርቨር ላይ እየሰራ ነው...")
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()