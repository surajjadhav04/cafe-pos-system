"""
Flask webhook server for receiving orders from Swiggy and Zomato
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from config.settings import Settings
from webhook.swiggy_handler import SwiggyHandler
from webhook.zomato_handler import ZomatoHandler
import threading

app = Flask(__name__)
CORS(app)

swiggy_handler = SwiggyHandler()
zomato_handler = ZomatoHandler()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'service': 'cafe-pos-webhook'})

@app.route('/webhook/swiggy', methods=['POST'])
def swiggy_webhook():
    """Handle Swiggy webhook"""
    try:
        data = request.get_json()
        result = swiggy_handler.process_webhook(data)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/webhook/zomato', methods=['POST'])
def zomato_webhook():
    """Handle Zomato webhook"""
    try:
        data = request.get_json()
        result = zomato_handler.process_webhook(data)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def run_server():
    """Run Flask webhook server"""
    app.run(
        host=Settings.WEBHOOK_HOST,
        port=Settings.WEBHOOK_PORT,
        debug=False,
        use_reloader=False
    )

def start_webhook_server():
    """Start webhook server in background thread"""
    if not Settings.WEBHOOK_ENABLED:
        print("Webhook server is disabled")
        return None
    
    try:
        thread = threading.Thread(target=run_server, daemon=True)
        thread.start()
        print(f"Webhook server started on port {Settings.WEBHOOK_PORT}")
        return thread
    except Exception as e:
        print(f"Warning: Could not start webhook server: {e}")
        print("Application will continue without webhook server")
        return None
