# 🌑 DARK INFINITE ERA - Discord User Status Manager

**24/7 Discord Activity & Status Manager with Auto-Refresh**

![Status](https://img.shields.io/badge/Status-Active-green)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Discord](https://img.shields.io/badge/Discord.py-2.3.2-blue)
![Render](https://img.shields.io/badge/Hosting-Render-purple)

---

## 📋 What is This?

यह एक **real Discord user account** status manager है जो:

✅ 24/7 Discord में active रहता है  
✅ हर 12 seconds में activity refresh करता है  
✅ Profile activity में **"DARK INFINITE ERA"** दिखाता है  
✅ Status को **DND (Do Not Disturb)** रखता है  
✅ **Render.com** पर free hosting के साथ चलता है  
✅ Flask web server से Render को alive रखता है  
✅ **Webpage पर token डालकर connect कर सकते हैं**  

---

## ⚙️ How It Works

1. **Flask Server** - Port 5000 पर listen करता है (Render requirement)
2. **Web UI** - Webpage पर Discord token डालकर connect करें
3. **Discord Client** - Real user account से login करता है
4. **Activity Loop** - हर 12 seconds में presence update करता है
5. **Health Check** - `/health` endpoint से Render को status भेजता है

---

## 🚀 Deploy to Render.com (PRODUCTION)

### Step 1: Push to GitHub

```bash
git add .
git commit -m "DARK INFINITE ERA - Ready for Render"
git push origin main
```

### Step 2: Create Render Web Service

1. Go to **https://render.com**
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repository

### Step 3: Configure Service

| Setting | Value |
|---------|-------|
| **Name** | dark-infinite-era |
| **Environment** | Python 3 |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn alt_account_script:flask_app` |
| **Plan** | Free (or Paid for 24/7) |

### Step 4: Deploy

1. Click **"Create Web Service"**
2. Wait for deployment to complete
3. Service "Live" हो जाएगा ✅

### Step 5: Connect Your Discord Token

1. अपने deployed webpage पर जाएं (जैसे: `https://your-service.onrender.com`)
2. Webpage पर **Discord User Token** डालें
3. **"🔗 Connect"** button दबाएं
4. ✅ Connected! आपका account 24/7 active रहेगा

---

## 🔐 Discord User Token कैसे लें?

1. **Discord** में अपने alt account से login करें
2. **Ctrl + Shift + I** दबाएं (Developer Tools)
3. **Console** tab पर click करें
4. यह paste करें और Enter दबाएं:
   ```javascript
   window.localStorage.token.replaceAll('"', '')
   ```
5. जो token दिखे उसे copy करें
6. Webpage पर paste करके **Connect** दबाएं

---

## 📋 Local Setup (Testing)

### Requirements
- Python 3.11+
- Internet connection
- Discord account (alt/secondary)

### Installation

```bash
# 1. Clone or navigate to project
cd DARK-INFINITE-ERA

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create .env file
copy .env.example .env

# 4. Run locally
python alt_account_script.py
```

### Local Testing

1. Browser में `http://localhost:5000` खोलें
2. Webpage पर अपना Discord token डालें
3. **"🔗 Connect"** दबाएं
4. Status **"Online"** दिखेगा ✅

---

## 🔌 Health Check

Once deployed, test the endpoint:

```bash
curl https://your-service.onrender.com/
```

Response:
```json
{
  "status": "online",
  "service": "DARK INFINITE ERA",
  "bot_status": "running",
  "timestamp": "2026-08-15T20:30:00"
}
```

---

## 📁 Project Structure

```
DARK-INFINITE-ERA/
├── alt_account_script.py   # Main Flask + Discord app
├── requirements.txt         # Python dependencies
├── Procfile                # Render deployment config
├── runtime.txt             # Python version
├── .env                    # Token configuration (local)
├── .env.example            # Template (commit to GitHub)
├── .gitignore              # Security - prevents token leak
└── README.md              # This file
```

---

## 🔒 Security Notes

⚠️ **IMPORTANT:**
- ❌ **NEVER commit `.env` to GitHub** (it has your token)
- ✅ **Only commit `.env.example`**
- ❌ **NEVER share your Discord token**
- ✅ Webpage पर token डालते समय सावधान रहें - किसी और को अपना URL न दें

---

## 🐛 Troubleshooting

### "Improper token has been passed"
- Token might be revoked or fake
- Get a fresh token from console
- Ensure no extra spaces/quotes

### "Connection closed"
- Discord API might be down
- Check internet connection
- Restart the service

### Flask port conflicts
- Render automatically assigns PORT
- For local testing, use different port:
  ```bash
  PORT=8000 python alt_account_script.py
  ```

---

## 📊 Features

```
🌑 DARK INFINITE ERA Status Manager
├── 📝 Activity: "DARK INFINITE ERA"
├── 🔴 Status: DND (Do Not Disturb)
├── ⏱️  Auto-Refresh: 12 seconds
├── 🚀 Flask Web Server: Health checks
├── 👻 Real User Account: Not a bot
├── 💪 24/7 Uptime: Render hosting
├── 🌐 Web UI: Token input on webpage
└── 📊 Logging: Complete activity tracking
```

---

## 📞 Support

If having issues:
1. Check logs: Render Dashboard → Logs
2. Verify token is correct
3. Ensure account is active in Discord
4. Check Render deployment status

---

## 📄 License

This project is for personal use.

---

**Made with  for DARK INFINITE ERA**