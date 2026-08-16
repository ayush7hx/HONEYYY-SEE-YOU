"""
===============================================================================
                    DARK INFINITE ERA - Discord User Status
                    24/7 Activity & Presence Manager with Web UI
                    Optimized for Render.com Hosting
===============================================================================
"""

import sys
import types
import os
import logging
from datetime import datetime
from threading import Thread
import asyncio
import time

# Handle missing audioop module
try:
    import audioop
except Exception:
    _audioop = types.ModuleType("audioop")
    def _missing(*args, **kwargs):
        raise NotImplementedError("audioop not available in this Python build.")
    def __getattr__(name):
        return _missing
    _audioop.__getattr__ = __getattr__
    sys.modules["audioop"] = _audioop

# Import Discord & Flask
import discord
from discord.ext import tasks
from flask import Flask, jsonify, render_template_string, request
from dotenv import load_dotenv

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load Environment Variables
load_dotenv()
ALT_TOKEN = os.getenv('ALT_ACCOUNT_TOKEN')
PORT = int(os.getenv('PORT', 5000))

# Configuration
ACTIVITY_TEXT = "DARK INFINITE ERA"
REFRESH_INTERVAL = 12  # seconds
ACTIVITY_TYPE = discord.ActivityType.watching
# Logo shown in the Rich Presence (activity) card
ACTIVITY_LOGO_URL = "https://cdn.discordapp.com/attachments/1503971221069627423/1538062303872811018/IMG-20260313-WA0015.jpg?ex=6a81f865&is=6a80a6e5&hm=956bbd27bef0d7ed6c55757d865bc6cf6dc6d032224cd38468cd864f5b610d8b&"

# Global State
client = None
discord_client_instance = None
client_task = None
is_connected = False
current_user = None
status_message = "Waiting for token..."
event_loop = None

# Initialize Flask App
flask_app = Flask(__name__)

# HTML/CSS Template for Web UI
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DARK INFINITE ERA - Discord Status Manager</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        
        .container {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            padding: 40px;
            max-width: 500px;
            width: 100%;
        }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        
        .logo {
            font-size: 48px;
            margin-bottom: 15px;
        }
        
        .title {
            color: #2c3e50;
            font-size: 28px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        
        .subtitle {
            color: #7f8c8d;
            font-size: 14px;
        }
        
        .status-box {
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            padding: 15px;
            margin-bottom: 25px;
            border-radius: 8px;
        }
        
        .status-label {
            color: #7f8c8d;
            font-size: 12px;
            text-transform: uppercase;
            margin-bottom: 5px;
        }
        
        .status-text {
            color: #2c3e50;
            font-size: 16px;
            font-weight: 600;
        }
        
        .status-online { color: #27ae60; }
        .status-offline { color: #e74c3c; }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            color: #2c3e50;
            font-weight: 600;
            margin-bottom: 8px;
            font-size: 14px;
        }
        
        input[type="text"], textarea {
            width: 100%;
            padding: 12px 15px;
            border: 2px solid #ecf0f1;
            border-radius: 8px;
            font-size: 14px;
            font-family: 'Courier New', monospace;
            transition: all 0.3s;
            resize: vertical;
        }
        
        input[type="text"]:focus, textarea:focus {
            outline: none;
            border-color: #3498db;
            box-shadow: 0 0 10px rgba(52, 152, 219, 0.1);
        }
        
        textarea {
            min-height: 100px;
            font-size: 12px;
        }
        
        .button-group {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        
        button {
            flex: 1;
            padding: 12px;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
        }
        
        .btn-connect {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .btn-connect:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
        }
        
        .btn-disconnect {
            background: #ecf0f1;
            color: #e74c3c;
        }
        
        .btn-disconnect:hover {
            background: #e74c3c;
            color: white;
        }
        
        .btn-refresh {
            background: #3498db;
            color: white;
        }
        
        .btn-refresh:hover {
            background: #2980b9;
        }
        
        .info-box {
            background: #e8f8f5;
            border-left: 4px solid #27ae60;
            padding: 15px;
            border-radius: 8px;
            font-size: 13px;
            color: #27ae60;
            margin-bottom: 20px;
        }
        
        .error-box {
            background: #fadbd8;
            border-left: 4px solid #e74c3c;
            padding: 15px;
            border-radius: 8px;
            font-size: 13px;
            color: #c0392b;
            margin-bottom: 20px;
            display: none;
        }
        
        .loading {
            display: inline-block;
            width: 8px;
            height: 8px;
            background: #667eea;
            border-radius: 50%;
            animation: pulse 1.5s infinite;
            margin-right: 5px;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }
        
        .features {
            margin-top: 25px;
            padding-top: 20px;
            border-top: 1px solid #ecf0f1;
        }
        
        .features h3 {
            color: #2c3e50;
            font-size: 12px;
            text-transform: uppercase;
            margin-bottom: 12px;
        }
        
        .features ul {
            list-style: none;
        }
        
        .features li {
            color: #7f8c8d;
            font-size: 12px;
            margin-bottom: 6px;
            padding-left: 20px;
            position: relative;
        }
        
        .features li:before {
            content: "✓";
            position: absolute;
            left: 0;
            color: #27ae60;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">🌑</div>
            <div class="title">DARK INFINITE ERA</div>
            <div class="subtitle">Discord Status Manager</div>
        </div>
        
        <div id="statusBox" class="status-box">
            <div class="status-label">Connection Status</div>
            <div class="status-text" id="statusText">
                <span id="statusDot">●</span> <span id="statusValue">Offline</span>
            </div>
        </div>
        
        <div id="errorBox" class="error-box">
            <span id="errorText"></span>
        </div>
        
        <form id="tokenForm" onsubmit="handleConnect(event)">
            <div class="form-group">
                <label for="token">Discord User Token</label>
                <textarea id="token" placeholder="Paste your Discord user token here..." required></textarea>
                <div class="info-box" style="margin-top: 8px;">
                    💡 Get token: Discord Console → window.localStorage.token
                </div>
            </div>
            
            <div class="button-group">
                <button type="submit" class="btn-connect">🔗 Connect</button>
                <button type="button" class="btn-refresh" onclick="refreshStatus()">🔄 Refresh</button>
            </div>
        </form>
        
        <div class="features">
            <h3>Active Features</h3>
            <ul>
                <li>Activity: "DARK INFINITE ERA"</li>
                <li>Status: DND (Do Not Disturb)</li>
                <li>Auto-Refresh: Every 12 seconds</li>
                <li>24/7 Uptime</li>
            </ul>
        </div>
    </div>
    
    <script>
        // Load status on page load
        window.onload = () => {
            refreshStatus();
            // Auto-refresh every 5 seconds
            setInterval(refreshStatus, 5000);
        };
        
        async function refreshStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                
                const statusText = document.getElementById('statusValue');
                const statusDot = document.getElementById('statusDot');
                const errorBox = document.getElementById('errorBox');
                const errorText = document.getElementById('errorText');
                
                if (data.connected) {
                    statusText.textContent = `Online • ${data.user}`;
                    statusDot.style.color = '#27ae60';
                    statusDot.textContent = '●';
                    errorBox.style.display = 'none';
                } else if (data.status && data.status.includes('Connecting')) {
                    statusText.textContent = 'Connecting...';
                    statusDot.style.color = '#f39c12';
                    statusDot.textContent = '◌';
                    errorBox.style.display = 'none';
                } else {
                    statusText.textContent = 'Offline';
                    statusDot.style.color = '#e74c3c';
                    statusDot.textContent = '●';
                    if (data.error && data.error !== 'Waiting for token...') {
                        errorBox.style.display = 'block';
                        errorText.textContent = '⚠️ ' + data.error;
                    } else {
                        errorBox.style.display = 'none';
                    }
                }
            } catch (error) {
                console.error('Status check failed:', error);
            }
        }
        
        async function handleConnect(event) {
            event.preventDefault();
            
            const token = document.getElementById('token').value.trim();
            const form = document.getElementById('tokenForm');
            const submitBtn = form.querySelector('button[type="submit"]');
            
            if (!token) {
                alert('Please enter a Discord token');
                return;
            }
            
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="loading"></span> Connecting...';
            
            try {
                const response = await fetch('/api/connect', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ token: token })
                });
                
                const data = await response.json();
                
                if (response.ok && data.status === 'connected') {
                    alert('✅ Connected successfully!');
                    document.getElementById('token').value = '';
                    refreshStatus();
                } else if (response.ok) {
                    alert('⏳ Still connecting... Status will update automatically.');
                    refreshStatus();
                } else {
                    alert('❌ Connection failed: ' + (data.error || 'Unknown error'));
                }
            } catch (error) {
                alert('❌ Error: ' + error.message);
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '🔗 Connect';
            }
        }
    </script>
</body>
</html>
"""

@flask_app.route('/')
def index():
    """Serve the web UI"""
    return render_template_string(HTML_TEMPLATE)

@flask_app.route('/api/status', methods=['GET'])
def api_status():
    """Get current connection status"""
    global is_connected, current_user, status_message
    return jsonify({
        'connected': is_connected,
        'user': str(current_user) if current_user else 'None',
        'status': status_message,
        'error': status_message if not is_connected else None,
        'activity': ACTIVITY_TEXT,
        'timestamp': datetime.now().isoformat()
    }), 200

@flask_app.route('/api/connect', methods=['POST'])
def api_connect():
    """Connect with provided token"""
    global ALT_TOKEN, discord_client_instance, event_loop, is_connected, status_message
    
    data = request.get_json()
    token = data.get('token', '').strip()
    
    if not validate_token(token):
        return jsonify({'error': 'Invalid token format'}), 400
    
    ALT_TOKEN = token
    
    # Start Discord client in background thread
    try:
        # Stop existing client if connected
        if discord_client_instance is not None and is_connected and event_loop is not None and not event_loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                discord_client_instance.close(),
                event_loop
            )
            time.sleep(2)
        
        status_message = "Connecting..."
        is_connected = False
        
        # Create new event loop and run client in background thread
        def run_client():
            global event_loop, discord_client_instance
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            event_loop = loop
            try:
                loop.run_until_complete(start_discord_client(token))
            except Exception as e:
                logger.error(f"Client error: {e}")
                global is_connected
                is_connected = False
            finally:
                try:
                    if not loop.is_closed():
                        loop.close()
                except Exception:
                    pass
        
        thread = Thread(target=run_client, daemon=True)
        thread.start()
        
        # Wait up to 12 seconds for a definitive connection result
        for _ in range(12):
            if is_connected:
                return jsonify({'status': 'connected', 'message': 'Connected successfully!'}), 200
            if status_message not in ('Connecting...', 'Waiting for token...', 'Connected'):
                # Connection attempt finished with a definitive error
                return jsonify({'error': status_message}), 400
            time.sleep(1)
        
        return jsonify({'status': 'connecting', 'message': 'Still connecting... status will update automatically'}), 202
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flask_app.route('/health')
def health():
    """Health check endpoint"""
    return "OK", 200

def validate_token(token: str) -> bool:
    """Validate Discord token format"""
    if not token or not isinstance(token, str):
        return False
    token = token.strip()
    if token.lower().startswith('your') or 'token' in token.lower():
        return False
    if len(token) < 50:  # Discord tokens are usually longer
        return False
    return True

async def start_discord_client(token: str):
    """Start Discord client with token"""
    global is_connected, current_user, discord_client_instance, ALT_TOKEN, status_message
    
    client = discord.Client(
        status=discord.Status.dnd
    )
    
    @client.event
    async def on_ready():
        global is_connected, current_user, status_message
        is_connected = True
        current_user = client.user
        status_message = "Connected"
        logger.info(f"LOGGED IN: {client.user}")
        logger.info("DARK INFINITE ERA - Script Active")
        
        # Set initial activity explicitly - constructor activity may not persist
        try:
            activity = discord.Activity(
                type=ACTIVITY_TYPE,
                name=ACTIVITY_TEXT,
                assets=discord.ActivityAssets(
                    large_image=ACTIVITY_LOGO_URL,
                    large_text=ACTIVITY_TEXT
                )
            )
            await client.change_presence(
                activity=activity,
                status=discord.Status.dnd,
                edit_settings=True
            )
            logger.info("Activity set: Watching DARK INFINITE ERA")
        except Exception as e:
            logger.error(f"Initial activity set failed: {e}")
        
        if not update_activity.is_running():
            update_activity.start()
    
    @tasks.loop(seconds=REFRESH_INTERVAL)
    async def update_activity():
        try:
            activity = discord.Activity(
                type=ACTIVITY_TYPE,
                name=ACTIVITY_TEXT,
                assets=discord.ActivityAssets(
                    large_image=ACTIVITY_LOGO_URL,
                    large_text=ACTIVITY_TEXT
                )
            )
            await client.change_presence(
                activity=activity,
                status=discord.Status.dnd,
                edit_settings=True
            )
            logger.info(f"Activity Refreshed | {datetime.now().strftime('%H:%M:%S')}")
        except Exception as e:
            logger.error(f"Activity update failed: {e}")
    
    @update_activity.before_loop
    async def before_update_activity():
        await client.wait_until_ready()
    
    @client.event
    async def on_error(event, *args, **kwargs):
        logger.error(f"Event Error [{event}]", exc_info=True)
    
    try:
        discord_client_instance = client
        await client.start(token)
    except discord.errors.LoginFailure:
        is_connected = False
        status_message = "Login failed - Invalid token"
        logger.error("Login failed - Invalid token")
    except Exception as e:
        is_connected = False
        status_message = f"Error: {str(e)}"
        logger.error(f"Error: {e}")

def auto_connect_if_token():
    """Auto-connect using .env token if available"""
    global status_message
    if not ALT_TOKEN:
        logger.info("No token in .env - Enter token on web page")
        return

    logger.info("Token found in .env - Auto-connecting Discord client...")
    status_message = "Connecting..."

    def _run_client_loop():
        global event_loop
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            event_loop = loop
            loop.run_until_complete(start_discord_client(ALT_TOKEN))
        except Exception as e:
            logger.error(f"Auto-connect error: {e}")
        finally:
            try:
                if not loop.is_closed():
                    loop.close()
            except Exception:
                pass

    thread = Thread(target=_run_client_loop, daemon=True)
    thread.start()

def run_flask():
    """Run Flask server"""
    logger.info(f"Starting Flask server on port {PORT}...")
    flask_app.run(host='0.0.0.0', port=PORT, debug=False, use_reloader=False, threaded=True)

def main():
    """Main entry point"""
    print("\n" + "=" * 80)
    print("                    DARK INFINITE ERA - Status Manager")
    print("                    Web UI + Discord Integration")
    print("=" * 80 + "\n")
    
    logger.info("Web Interface: Open browser and go to:")
    logger.info(f"Local: http://localhost:{PORT}")
    logger.info(f"Remote: https://your-service.onrender.com")
    
    # Start Flask server
    run_flask()

# Auto-connect if token is set in .env (works both locally and on Render/gunicorn)
auto_connect_if_token()

if __name__ == "__main__":
    main()