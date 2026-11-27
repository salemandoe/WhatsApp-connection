import os, time, threading
from flask import Flask
from dotenv import load_dotenv
from google import genai
from whatsapp import WhatsApp

load_dotenv()

# Fake website so Render sees an open port
app = Flask(__name__)
@app.route("/")
def home():
    return "Bot is running"

threading.Thread(target=lambda: app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000))), daemon=True).start()

wa = WhatsApp(token=os.getenv("WHATSAPP_API_KEY"), phone_number_id="760208153414158")

genai_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

chats = {}

def ask_gemini(prompt):
    try:
        response = genai_client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        return response.text
    except Exception as e:
        print("Gemini error:", e)
        return "Sorry, I'm having trouble thinking right now."

while True:
    try:
        messages = wa.get_messages()
        for msg in messages:
            if msg.get("type") == "text":
                sender = msg.get("from")
                text = msg.get("text", {}).get("body", "")
                if sender not in chats:
                    chats[sender] = []
                chats[sender].append({"role": "user", "parts": [{"text": text}]})
                if len(chats[sender]) > 10:
                    chats[sender] = chats[sender][-10:]
                history_text = "\n".join([f"{m['role']}: {m['parts'][0]['text']}" for m in chats[sender]])
                reply = ask_gemini(history_text + "\nassistant:")
                chats[sender].append({"role": "model", "parts": [{"text": reply}]})
                wa.send_message(sender, reply)
        time.sleep(2)
    except Exception as e:
        print("Loop error:", e)
        time.sleep(5)
