# J.A.R.V.I.S. desktop assistant exit 




## 1. Install
Install Python 3.10 or newer (tick "Add Python to PATH"). In this folder:

    python -m venv venv
    venv\Scripts\activate
    pip install openai python-dotenv SpeechRecognition PyAudio edge-tts pygame-ce psutil pyautogui pillow screen-brightness-control pypdf

## 2. Add your free API key
1. Sign in at https://console.groq.com/keys and create a key.
2. Run `copy .env.example .env`
3. Open `.env` and replace `paste-your-key-here` with your key.

Never put the key in the code or push `.env` to GitHub. The free plan has per-minute and daily limits; if you hit one, wait and try again.

## 3. Run
    python main.py --text    (type commands: test this first)
    python main.py           (voice)

Say "Jarvis, how is my battery?" or say "Jarvis", wait for the reply, then speak.
Say "Jarvis, goodbye" or press Ctrl+C to stop.

## Things to try
- Jarvis, open VS Code
- Friday, search YouTube for Python tutorials
- Jarvis, set brightness to 60
- Jarvis, create a file called todo.txt with revise DBMS
- Jarvis, summarise todo.txt   (files live in the JarvisFiles folder in your user folder)
- Jarvis, turn off Bluetooth
- Jarvis, open display settings

## Add your own command
Create any file in `skills/`, for example `skills/github.py`:

    import webbrowser
    from skills import tool

    @tool("Open my GitHub profile.")
    def open_github():
        webbrowser.open("https://github.com/")
        return "Opened GitHub."

Restart. To add an app, add one line to `APPS` in `config.py`.

## Privacy and limits
- While running, every phrase the mic picks up is sent to Google's free speech service to check for the wake word.
- Commands, and any file you ask it to read, go to the Groq API. Replies go to Microsoft's voice service via edge-tts.
- Needs internet. It does not listen while it is speaking.
- Brightness control often fails on external desktop monitors.
- Spotify may minimise to the tray instead of quitting.

## Troubleshooting
- PyAudio fails to install: use Python 3.12 or 3.13.
- App will not open: change its `launch` value in `config.py` to the full path of the .exe.
- It mishears the wake word: check the default microphone, or add the misheard spelling to `WAKE_WORDS`.
