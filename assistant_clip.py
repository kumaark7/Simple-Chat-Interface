#!/usr/bin/env python3
"""
assistant_clip.py
Reads commands from clipboard (sent by the PWA),
passes to Qwen2.5-1.5B via llama.cpp,
executes termux-api commands,
speaks result via Piper TTS.
"""
import subprocess, os, time, sys

HOME    = os.path.expanduser("~")
MODEL   = f"{HOME}/models/qwen1.5b.gguf"
LLAMA   = f"{HOME}/llama.cpp/build/bin/llama-cli"
PIPER_V = f"{HOME}/piper/voice.onnx"

SYSTEM = """You control an Android phone via Termux:API shell commands.
When the user gives a device command, output ONLY a single shell command.
No explanation, no markdown, no backticks. Raw shell command only.
Examples:
  turn on flashlight         -> termux-torch on
  turn off flashlight        -> termux-torch off
  what is the battery level  -> termux-battery-status
  take a photo               -> termux-camera-photo ~/photo.jpg
  set volume to 5            -> termux-volume music 5
  vibrate                    -> termux-vibrate -d 500
  show wifi info             -> termux-wifi-connectioninfo
  get my location            -> termux-location
  send sms to +91XXXXXXXXXX say hello -> termux-sms-send -n "+91XXXXXXXXXX" "hello"
  show notification          -> termux-notification --title "Alert" --content "Done"
  copy hello to clipboard    -> termux-clipboard-set "hello"
  record audio 5 seconds     -> termux-microphone-record -f ~/rec.wav -d 5
If the user asks a question (not a device command), answer briefly in plain text under 2 sentences."""

def speak(text):
    print(f"[Speaking]: {text}")
    try:
        p = subprocess.Popen(
            ["python", "-m", "piper", "--model", PIPER_V, "--output-raw"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        audio, _ = p.communicate(input=text.encode())
        subprocess.run(["termux-audio-play", "-"],
                       input=audio, stderr=subprocess.DEVNULL)
    except Exception:
        subprocess.run(["termux-tts-speak", text],
                       stderr=subprocess.DEVNULL)

def get_clipboard():
    r = subprocess.run(["termux-clipboard-get"],
                       capture_output=True, text=True, timeout=5)
    return r.stdout.strip()

def clear_clipboard():
    subprocess.run(["termux-clipboard-set", ""],
                   stderr=subprocess.DEVNULL)

def ask_llm(user_text):
    prompt = (f"<|im_start|>system\n{SYSTEM}<|im_end|>\n"
              f"<|im_start|>user\n{user_text}<|im_end|>\n"
              f"<|im_start|>assistant\n")
    r = subprocess.run(
        [LLAMA, "-m", MODEL,
         "-c", "1024", "-t", "6",
         "-n", "80", "--temp", "0.1",
         "--log-disable", "-p", prompt],
        capture_output=True, text=True)
    lines = [l.strip() for l in r.stdout.strip().splitlines() if l.strip()]
    return lines[-1] if lines else ""

def run_cmd(cmd):
    print(f"[Running]: {cmd}")
    try:
        out = subprocess.run(cmd, shell=True,
                             capture_output=True, text=True, timeout=15)
        return (out.stdout or out.stderr or "Done.").strip()
    except subprocess.TimeoutExpired:
        return "Command timed out."

def is_device_cmd(text):
    return any(text.startswith(p) for p in [
        "termux-", "am ", "adb ", "su -c",
        "pkg ", "python ", "bash ", "sh "
    ])

def main():
    print("=" * 40)
    print("  AI Assistant — clipboard mode")
    print("  Model : Qwen2.5-1.5B")
    print("  Waiting for commands from PWA...")
    print("=" * 40)
    speak("Assistant ready. Send a command from the app.")

    last_cmd = ""
    clear_clipboard()

    while True:
        try:
            clip = get_clipboard()

            # Skip empty or repeated
            if not clip or clip == last_cmd:
                time.sleep(1)
                continue

            # Skip if it looks like system clipboard noise
            if len(clip) > 300:
                time.sleep(1)
                continue

            last_cmd = clip
            print(f"\n[Command]: {clip}")

            # Exit words
            if clip.lower() in ["exit", "quit", "stop", "bye", "goodbye"]:
                speak("Goodbye.")
                break

            # Ask LLM
            print("[Thinking...]")
            response = ask_llm(clip).strip()
            print(f"[AI]: {response}")

            if is_device_cmd(response):
                speak("Running.")
                result = run_cmd(response)
                print(f"[Result]: {result}")
                if result and result.lower() not in ["done.", ""]:
                    speak(result[:200])
                else:
                    speak("Done.")
            else:
                speak(response)

            # Clear clipboard after processing
            clear_clipboard()

        except KeyboardInterrupt:
            print("\nStopped.")
            speak("Stopped.")
            break
        except Exception as e:
            print(f"[Error]: {e}")
            time.sleep(2)

if __name__ == "__main__":
    main()
