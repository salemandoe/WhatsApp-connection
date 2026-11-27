import os, time
from whatsapp_agent import WhatsAppAgentClient
from google import genai

wa = WhatsAppAgentClient(api_key=os.environ["WHATSAPP_API_KEY"])
gemini = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

print("Bot started... polling WhatsApp")
seen = set()

while True:
    try:
        updates = wa.get_updates()
        for msg in updates:
            if msg.id in seen:
                continue
            seen.add(msg.id)
            if not msg.text:
                continue
            print(f"Got: {msg.text}")
            resp = gemini.models.generate_content(
                model="gemini-2.0-flash",
                contents=f"You are a helpful WhatsApp assistant. Reply short and friendly. User: {msg.text}"
            )
            reply = resp.text or "Sorry, I didn't get that."
            wa.send_text(reply)
            print(f"Replied: {reply}")
    except Exception as e:
        print(f"Error: {e}")
    time.sleep(3)
