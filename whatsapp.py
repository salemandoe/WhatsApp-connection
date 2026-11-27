import requests

class WhatsApp:
    def __init__(self, token, phone_number_id):
        self.token = token
        self.phone_number_id = phone_number_id
        self.url = f"https://graph.facebook.com/v21.0/{phone_number_id}/messages"
        self.headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    def send_message(self, to, text):
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text}
        }
        r = requests.post(self.url, headers=self.headers, json=payload)
        print("Send:", r.status_code, r.text[:500])
        return r.json()
