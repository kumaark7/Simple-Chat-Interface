# AI Assistant PWA

Offline AI voice/text assistant for Android — pairs with Qwen2.5-1.5B running in Termux.

## Setup

### 1. Host on GitHub Pages
1. Create a new GitHub repo (e.g. `ai-assistant`)
2. Upload `index.html`, `manifest.json`, `sw.js` to the repo
3. Go to repo Settings → Pages → Source → main branch → Save
4. Your PWA is live at `https://yourusername.github.io/ai-assistant`

### 2. Install PWA on phone
1. Open the GitHub Pages URL in Chrome on your POCO X2
2. Tap the 3-dot menu → "Add to Home Screen"
3. It installs like a native app, works fully offline after first load

### 3. Set up Termux script
1. Copy `assistant_clip.py` to your phone
2. Move it to Termux: `cp ~/storage/downloads/assistant_clip.py ~/assistant/`
3. Make executable: `chmod +x ~/assistant/assistant_clip.py`

### 4. Run
**Terminal (Termux):**
```bash
su -c "am kill-all"
python ~/assistant/assistant_clip.py
```

**Phone (PWA):**
- Open AI Assistant from home screen
- Type or use android_transcribe_app keyboard to speak
- Tap Send → command copies to clipboard automatically
- Termux reads it → Qwen processes → Piper speaks result

## How it works
```
PWA (type/voice) → clipboard → Termux polls every 1s → 
Qwen2.5-1.5B → termux-api command → Piper TTS speaks result
```

## Quick commands
- "turn on flashlight"
- "what is the battery level"  
- "take a photo"
- "show wifi info"
- "vibrate"
- "get my location"
- "send sms to +91XXXXXXXXXX say hello"
- Type "stop" or "exit" to quit
