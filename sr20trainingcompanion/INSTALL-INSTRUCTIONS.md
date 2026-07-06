# Installation Instructions for Mac

Follow these simple steps to get your SR20 Training Companion running.

## Step 1: Check What's Installed

Open Terminal (press Command+Space, type "Terminal", press Enter) and run:

```bash
./check-requirements.sh
```

This will show you what you have and what you need.

## Step 2: Install Missing Software

### If you need Python:
Download from: https://www.python.org/downloads/
(Get version 3.11 or later)

### If you need Node.js:
Download from: https://nodejs.org/
(Get version 18 or later - choose the LTS version)

### Optional - Install Homebrew (makes installing easier):
Visit: https://brew.sh/

Then you can install with:
```bash
brew install python@3.11
brew install node
```

## Step 3: Get Your Anthropic API Key

1. Go to: https://console.anthropic.com/settings/keys
2. Sign up or log in
3. Click "Create Key"
4. Copy the key (starts with `sk-ant-`)
5. Keep it handy for the next step

## Step 4: Run Setup

In Terminal:

```bash
./setup.sh
```

This will:
- Set up the backend Python environment
- Install all required packages
- Set up the frontend
- Ask you for your API key

**When it asks for your API key**, paste the key you got in Step 3.

## Step 5: Start the App

After setup completes, you have two options:

### Option A: Automatic (Easy)
```bash
./START-APP.sh
```
This opens two terminal windows automatically.

### Option B: Manual
Open two terminal windows:

**Terminal 1 (Backend):**
```bash
cd backend
source venv/bin/activate
python main.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm start
```

## Step 6: Use the App

Your browser should open automatically to: http://localhost:3000

If not, open Safari/Chrome and go to: **http://localhost:3000**

## Access from iPad/iPhone

1. On your Mac, find your IP address:
   - Open System Preferences → Network
   - Look for "IP Address" (something like 192.168.1.xxx)

2. On your iPad/iPhone (connected to same WiFi):
   - Open Safari
   - Go to: `http://YOUR-MAC-IP:3000`
   - Example: `http://192.168.1.100:3000`

3. You may need to update the `.env` file:
   - Add your IP to `CORS_ORIGINS`
   - Example: `CORS_ORIGINS=http://localhost:3000,http://192.168.1.100:3000`

## Troubleshooting

### "Permission denied" when running scripts
```bash
chmod +x check-requirements.sh setup.sh START-APP.sh
```

### "Command not found" errors
Make sure you installed Python and Node.js and restarted Terminal.

### Port already in use
If you see "Port 3000 is already in use":
- Close any other apps using that port
- Or change the port in frontend/.env

### API key issues
Make sure your `.env` file has:
```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

## Need Help?

Check the main README.md and SETUP.md for more detailed information.
