import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from google import genai
from whatsapp import WhatsApp

load_dotenv()

app = Flask(__name__)

wa = WhatsApp(token=os.getenv("WHATSAPP_API_KEY"), phone_number_id="760208153414158")
genai_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "mysecret123")

def ask_gemini(prompt):
    try:
        response = genai_client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        return response.text
    except Exception as e:
        print("Gemini error:", e)
        return "Sorry, I'm having trouble thinking right now."

@app.route("/")
def home():
    return "Bot is running"

@app.route("/webhook", methods=["GET"])
def verify():
    # Meta checks this when you set up the webhook
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Forbidden", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    print("Incoming:", data)
    try:
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                for msg in value.get("messages", []):
                    if msg.get("type") == "text":
                        sender = msg.get("from")
                        text = msg.get("text", {}).get("body", "")
                        reply = ask_gemini(text)
                        wa.send_message(sender, reply)
    except Exception as e:
        print("Webhook error:", e)
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
