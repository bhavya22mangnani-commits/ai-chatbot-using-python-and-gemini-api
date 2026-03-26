import speech_recognition as sr
from google import genai
from gtts import gTTS
import pygame
import os

# API Key (Replace with your BRAND NEW key from Google AI Studio)
API_KEY = ""
client = genai.Client(api_key=API_KEY)

# Voice setup
r = sr.Recognizer()
pygame.mixer.init()

# 🧠 Conversation memory
chat_history = []
WAKE_WORD = "jarvis"

# ---------------------------
def listen():
    with sr.Microphone() as source:
        print("\n🎤 Listening...")
        r.adjust_for_ambient_noise(source, duration=0.3)

        try:
            # listen() waits for you to finish speaking naturally
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
            text = r.recognize_google(audio)
            return text.lower()
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            print("Speech API Error. Check your internet connection.")
            return None

# ---------------------------
def speak(text):
    # Clean up markdown formatting so Jarvis doesn't say "asterisk" out loud
    clean_text = text.replace('*', '')
    print(f"\n🤖 Jarvis: {clean_text}")

    filename = "voice.mp3"
    tts = gTTS(text=clean_text, lang='en')
    tts.save(filename)

    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.music.unload()
    if os.path.exists(filename):
        os.remove(filename)

# ---------------------------
def ask_gemini(user_input):
    global chat_history

    # Add memory
    chat_history.append(f"User: {user_input}")

    # Limit memory (keep the last 6 interactions to avoid overload)
    chat_history = chat_history[-6:]

    prompt = "You are a helpful, concise voice assistant named Jarvis. Keep replies to 1-2 sentences.\n\n"
    prompt += "\n".join(chat_history)

    try:
        # Using the updated model name that won't throw a 404 error
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        reply = response.text

        chat_history.append(f"Jarvis: {reply}")
        return reply

    except Exception as e:
        print("Gemini Error:", e)
        return "I am having trouble connecting to my servers right now."

# ---------------------------
def main():
    speak("Jarvis activated. Say my name to wake me up.")

    active = False

    while True:
        text = listen()

        if not text:
            continue

        print(f"👤 You: {text}")

        # 🛑 Check for Exit Commands FIRST
        if any(word in text for word in ["exit", "stop", "shutdown", "go to sleep"]):
            speak("Shutting down. Goodbye.")
            break

        # 🔑 Wake word detection logic
        if WAKE_WORD in text:
            # Check if the user asked a question immediately after the wake word
            # Example: "Jarvis what is the weather"
            command = text.split(WAKE_WORD, 1)[1].strip()

            if command == "":
                # User just said "Jarvis"
                active = True
                speak("Yes?")
                continue
            else:
                # User gave a command with the wake word. Process it immediately!
                text = command
                active = True # Force active for this single command

        # Ignore everything if Jarvis is asleep
        if not active:
            continue

        # Process the query
        speak("Thinking...")
        reply = ask_gemini(text)
        speak(reply)

        # Go back to sleep after answering
        active = False

# ---------------------------
if __name__ == "__main__":
    main()
