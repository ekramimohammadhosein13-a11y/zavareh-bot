import os
import asyncio
import requests

from flask import Flask, request, jsonify

import bot as bot_module
from config import TOKEN

app = Flask(__name__)

WEBHOOK_PATH = f"/webhook/{TOKEN}"


@app.route("/", methods=["GET"])
def health():
    return "Bot is running ✅", 200


@app.route(WEBHOOK_PATH, methods=["POST"])
def webhook():
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"ok": False}), 400

    try:
        asyncio.run(bot_module.process_webhook_update(data))
    except Exception as e:
        print("Webhook error:", e)
        return jsonify({"ok": False}), 500

    return jsonify({"ok": True}), 200


@app.route("/set_webhook", methods=["GET"])
def set_webhook():
    base_url = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")
    if not base_url:
        return jsonify({"error": "RENDER_EXTERNAL_URL not set"}), 400

    webhook_url = f"{base_url}{WEBHOOK_PATH}"

    # ثبت مستقیم از طریق API بله (شبیه تلگرام)
    api_url = f"https://tapi.bale.ai/bot{TOKEN}/setWebhook"
    try:
        resp = requests.get(api_url, params={"url": webhook_url}, timeout=15)
        return jsonify({
            "ok": resp.status_code == 200,
            "webhook": webhook_url,
            "status": resp.status_code,
            "response": resp.text
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
