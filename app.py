
from flask import Flask, render_template, jsonify, request
import speech_recognition as sr
import pyttsx3
import os
import webbrowser
import socket
import subprocess
import requests
from datetime import datetime

app = Flask(__name__)

engine = pyttsx3.init()

GROQ_API_KEY = ""

def speak(text):
    engine.say(text)
    engine.runAndWait()

def check_internet():
    result = subprocess.getoutput("ping google.com")
    return result

def wifi_details():
    result = subprocess.getoutput("netsh wlan show interfaces")
    return result

def connected_devices():
    result = subprocess.getoutput("arp -a")
    return result

def network_stats():
    result = subprocess.getoutput("netstat -an | find \"ESTABLISHED\"")
    return result

def open_application(command):
    if "chrome" in command:
        os.system("start chrome")
        return "Opening Chrome Browser..."
    elif "youtube" in command:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube..."
    elif "google" in command:
        webbrowser.open("https://google.com")
        return "Opening Google..."
    elif "facebook" in command:
        webbrowser.open("https://facebook.com")
        return "Opening Facebook..."
    elif "instagram" in command:
        webbrowser.open("https://instagram.com")
        return "Opening Instagram..."
    elif "gmail" in command:
        webbrowser.open("https://mail.google.com")
        return "Opening Gmail..."
    elif "chatgpt" in command:
        webbrowser.open("https://chat.openai.com")
        return "Opening ChatGPT..."
    elif "vs code" in command:
        os.system("code")
        return "Opening VS Code..."
    elif "notepad" in command:
        os.system("notepad")
        return "Opening Notepad..."
    elif "calculator" in command:
        os.system("calc")
        return "Opening Calculator..."
    elif "paint" in command:
        os.system("mspaint")
        return "Opening Paint..."
    elif "file explorer" in command:
        os.system("explorer")
        return "Opening File Explorer..."
    return "Application not found"

def system_control(command):
    if "shutdown" in command:
        os.system("shutdown /s /t 1")
        return "System will shutdown in 1 second"
    elif "restart" in command:
        os.system("shutdown /r /t 1")
        return "System restarting..."
    elif "lock" in command:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "System locked"
    return "Command not recognized"

def get_ip():
    hostname = socket.gethostname()
    ip = socket.gethostbyname(hostname)
    return f"Your IP Address is: {ip}"

def battery_status():
    result = subprocess.getoutput("WMIC Path Win32_Battery Get EstimatedChargeRemaining")
    return result

def current_user():
    result = subprocess.getoutput("whoami")
    return result

def disk_info():
    result = subprocess.getoutput("wmic logicaldisk get size,freespace,caption")
    return result

def process_command(command):
    command = command.lower()
    if "internet" in command or "ping" in command:
        return check_internet()
    elif "wifi details" in command:
        return wifi_details()
    elif "connected devices" in command:
        return connected_devices()
    elif "network statistics" in command:
        return network_stats()
    elif "open" in command:
        return open_application(command)
    elif "shutdown" in command or "restart" in command or "lock" in command:
        return system_control(command)
    elif "ip address" in command:
        return get_ip()
    elif "time" in command:
        current = datetime.now().strftime("%I:%M %p")
        return f"Current Time: {current}"
    elif "date" in command:
        today = datetime.now().strftime("%d-%m-%Y")
        return f"Today's Date is: {today}"
    elif "battery" in command:
        return battery_status()
    elif "current user" in command:
        return current_user()
    elif "disk information" in command:
        return disk_info()
    else:
        return "Command not available"

@app.route("/network_data")
def network_data():
    ping = check_internet()
    wifi = wifi_details()
    devices = connected_devices()
    ports = network_stats()
    ip = get_ip()
    return jsonify({"ping": ping, "wifi": wifi, "devices": devices, "ports": ports, "ip": ip})

@app.route("/listen", methods=["POST"])
def listen():
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=3, phrase_time_limit=5)
            command = recognizer.recognize_google(audio)
            result = process_command(command)
            return jsonify({"command": command, "response": result})
    except sr.UnknownValueError:
        return jsonify({"command": "", "response": "Could not understand voice"})
    except Exception as e:
        return jsonify({"command": "", "response": str(e)})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")
    if not user_message:
        return jsonify({"response": "Koi message nahi aaya"})
    try:
        res = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "You are an educational AI assistant for a Network & System Manager project."
                    " Only answer questions related to computer networks, WiFi, IP addresses, ports, system controls, cybersecurity, "
                    "and related IT topics. If user asks anything outside this topic, say: "
                    "'I only answer network and system related questions.' Keep answers short, maximum 3-4 lines."},
                    {"role": "user", "content": user_message}
                ],
                "max_tokens": 500
            }
        )
        result = res.json()
        if "error" in result:
            return jsonify({"response": f"Groq Error: {result['error']['message']}"})
        reply = result["choices"][0]["message"]["content"]
        return jsonify({"response": reply})
    except Exception as e:
        return jsonify({"response": f"Exception: {str(e)}"})

@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)