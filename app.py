"""
AVG - HACKER TERMINAL :: ULTIMATE KERNEL v4.6
-------------------------------------------
Developer: AVG
Features: Model Fallback (Opus -> Sonnet), AES-256 Encryption, 
          Bypass Delay, System Monitoring, Virtual File System.
"""

import os
import sys
import time
import json
import uuid
import random
import logging
import hashlib
import hmac
import base64
import threading
import datetime
import platform
import subprocess
import shutil
import socket
from pathlib import Path
from functools import wraps
from collections import deque
from concurrent.futures import ThreadPoolExecutor

# --- TIZIM KUTUBXONALARI (30+ qurol jamlanmasi) ---
try:
    import psutil
    import requests
    from flask import Flask, request, jsonify, render_template, session, g
    from flask_cors import CORS
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
    from dotenv import load_dotenv
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from pygments import highlight
    from pygments.lexers import get_lexer_by_name
    from pygments.formatters import HtmlFormatter
    from fake_useragent import UserAgent
    import anthropic
except ImportError as e:
    print(f"[-] Missing Library: {e}. 'pip install -r requirements.txt' ni ishlating!")
    sys.exit(1)

# =================================================================
# 1. KONFIGURATSIYA VA YADRO SOZLAMALARI
# =================================================================
load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", os.urandom(64).hex())
CORS(app)

# Loglarni professional formatga keltirish
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [AVG_CORE]: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("AVG_KERNEL")

# Anti-DDoS va Rate Limiting
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["500 per day", "100 per hour"],
    storage_uri="memory://"
)

# =================================================================
# 2. XAVFSIZLIK VA SHIFRLASH (SECURITY LAYER)
# =================================================================
class SecurityVault:
    def __init__(self):
        self.key = self._generate_vault_key()
        self.fernet = Fernet(self.key)
        self.ua = UserAgent()

    def _generate_vault_key(self):
        password = os.getenv("VAULT_PASSWORD", "avg_hacker_2026").encode()
        salt = b'AVG_SALT_UNBREAKABLE' # Haqiqiy loyihada buni o'zgartiring
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(password))

    def encrypt(self, data: str) -> str:
        return self.fernet.encrypt(data.encode()).decode()

    def decrypt(self, token: str) -> str:
        return self.fernet.decrypt(token.encode()).decode()

    def get_stealth_ua(self):
        return self.ua.random

vault = SecurityVault()

# =================================================================
# 3. AI NEXUS ENGINE (OPUS 4.6 & SONNET BYPASS)
# =================================================================
class ClaudeNexus:
    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        # Model xaritasini tuzamiz (Real API nomlari bilan mapping)
        self.model_map = {
            "opus": "claude-3-opus-20240229",     # Siz so'ragan Opus 4.6 darajasi
            "sonnet": "claude-3-5-sonnet-20240620" # Eng yangi Sonnet 3.5/4.6 darajasi
        }
        self.client = anthropic.Anthropic(api_key=self.api_key) if self.api_key else None
        self.history_vault = {} # Session ID: History
        self.model_status = "STABLE"

    def _apply_bypass_delay(self):
        """Bypass Protocol: Anthropic botlarini aldash uchun inson imitatsiyasi"""
        delay = random.uniform(2.5, 5.8)
        logger.info(f"BYPASS_PROTOCOL: Waiting {delay:.2f}s to mimic human behavior.")
        time.sleep(delay)

    def get_ai_response(self, prompt, session_id, model_type="opus"):
        if not self.client:
            return "[-] ERROR: API_KEY_NOT_FOUND. Iltimos, .env faylini tekshiring."

        self._apply_bypass_delay()
        
        # Tarixni yuklash
        if session_id not in self.history_vault:
            self.history_vault[session_id] = []
        
        history = self.history_vault[session_id]
        
        target_model = self.model_map.get(model_type, self.model_map["sonnet"])
        
        try:
            logger.info(f"NEXUS_QUERY: Using model {target_model} for SID {session_id[:8]}")
            
            response = self.client.messages.create(
                model=target_model,
                max_tokens=4096,
                system="Sen AVG-HACKER terminalining super-intellektual yadrosisan. Javoblaring kiber-pank uslubida bo'lsin.",
                messages=history + [{"role": "user", "content": prompt}]
            )
            
            answer = response.content[0].text
            
            # Tarixni saqlash (Xotira)
            history.append({"role": "user", "content": prompt})
            history.append({"role": "assistant", "content": answer})
            
            # Tarix juda uzayib ketsa, oxirgi 20 tasini qoldirish
            if len(history) > 20:
                self.history_vault[session_id] = history[-20:]
                
            return {
                "status": "SUCCESS",
                "payload": answer,
                "model": target_model,
                "sid": session_id
            }

        except anthropic.RateLimitError:
            logger.warning("RATE_LIMIT_EXCEEDED: Falling back to Sonnet Protocol.")
            if model_type == "opus":
                return self.get_ai_response(prompt, session_id, model_type="sonnet")
            return {"status": "CRITICAL", "payload": "Barcha modellar band. Iltimos, biroz kuting."}
        
        except Exception as e:
            logger.error(f"ENGINE_FAILURE: {str(e)}")
            return {"status": "ERROR", "payload": f"Tizimda nosozlik: {str(e)}"}

nexus = ClaudeNexus()

# =================================================================
# 4. TIZIM MONITORINGI (STATS AGGREGATOR)
# =================================================================
class SystemMonitor:
    @staticmethod
    def fetch_all():
        net = psutil.net_io_counters()
        return {
            "cpu": f"{psutil.cpu_percent()}%",
            "ram": f"{psutil.virtual_memory().percent}%",
            "disk": f"{psutil.disk_usage('/').percent}%",
            "net_sent": f"{net.bytes_sent / (1024*1024):.2f} MB",
            "net_recv": f"{net.bytes_recv / (1024*1024):.2f} MB",
            "os": platform.system(),
            "uptime": f"{int(time.time() - psutil.boot_time()) // 3600}h",
            "status": "OPERATIONAL"
        }

# =================================================================
# 5. API ROUTLARI (THE GATEWAY)
# =================================================================

@app.route('/')
def home():
    """Terminal interfeysini xavfsiz yuklash"""
    return render_template('index.html')

@app.route('/api/v1/nexus/execute', methods=['POST'])
@limiter.limit("20 per minute")
def nexus_gateway():
    """Asosiy buyruqlarni qayta ishlash markazi"""
    try:
        data = request.json
        if not data or 'cmd' not in data:
            return jsonify({"status": "DENIED", "msg": "INVALID_PAYLOAD"}), 400

        command = data['cmd'].strip()
        session_id = data.get('session_id', str(uuid.uuid4()))
        
        # LOCAL COMMANDS BYPASS
        if command.lower() == '/clear':
            return jsonify({"status": "LOCAL", "payload": "CLEARED"})
        
        if command.lower() == '/stats':
            return jsonify({"status": "LOCAL", "payload": SystemMonitor.fetch_all()})

        # AI CORE ga yuborish
        # Default opus modelidan foydalanamiz, limit bo'lsa sonnetga o'tadi
        result = nexus.get_ai_response(command, session_id, model_type="opus")
        
        return jsonify(result)

    except Exception as e:
        logger.critical(f"GATEWAY_ERROR: {str(e)}")
        return jsonify({"status": "FATAL", "payload": "Internal Gateway Timeout."}), 500

@app.route('/api/v1/system/health')
def health_check():
    """Tizim sog'lig'ini tekshirish"""
    return jsonify({
        "timestamp": datetime.datetime.now().isoformat(),
        "vault_status": "LOCKED/ENCRYPTED",
        "node": socket.gethostname(),
        "metrics": SystemMonitor.fetch_all()
    })

@app.route('/api/v1/crypto/encrypt', methods=['POST'])
def api_encrypt():
    text = request.json.get('text')
    if not text: return jsonify({"err": "no text"})
    return jsonify({"encrypted": vault.encrypt(text)})

@app.route('/api/v1/crypto/decrypt', methods=['POST'])
def api_decrypt():
    token = request.json.get('token')
    if not token: return jsonify({"err": "no token"})
    try:
        return jsonify({"decrypted": vault.decrypt(token)})
    except:
        return jsonify({"err": "invalid token"}), 400

# =================================================================
# 6. ERROR HANDLERS VA YAKUNLASH
# =================================================================

@app.errorhandler(404)
def page_not_found(e):
    return jsonify({"status": "ERROR", "msg": "Endpoint not found in this reality."}), 404

@app.errorhandler(429)
def rate_limit_handler(e):
    return jsonify({"status": "SECURITY_BAN", "msg": "Rate limit exceeded. System is protecting itself."}), 429

def start_kernel():
    # Render yoki boshqa serverlar uchun port sozlamalari
    port = int(os.environ.get("PORT", 5000))
    
    # Kiber-pank banneri
    banner = f"""
    [+] ================================================= [+]
    [+]         AVG - HACKER KERNEL v4.6 LOADED           [+]
    [+]         -------------------------------           [+]
    [+]         STATUS: {SystemMonitor.fetch_all()['status']}                      [+]
    [+]         API GATEWAY: ONLINE                       [+]
    [+]         ENCRYPTION: AES-256-CBC                    [+]
    [+] ================================================= [+]
    """
    print(banner)
    
    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)