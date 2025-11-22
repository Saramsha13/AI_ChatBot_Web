from flask import Flask, render_template, request, jsonify
import threading
import time
import ollama

app = Flask(__name__)

# Simple in-memory chat history
chat_history = []

# Lock to prevent race conditions
history_lock = threading.Lock()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    prompt = data.get("prompt", "").strip()
    model = data.get("model", "tinyllama")

    if not prompt:
        return jsonify({"error": "Empty prompt"}), 400

    with history_lock:
        chat_history.append({"role": "user", "content": prompt})

    try:
        # Call Ollama
        response = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
        reply = response.get("message", {}).get("content", str(response))

        with history_lock:
            chat_history.append({"role": "model", "content": reply})

        return jsonify({"reply": reply, "history": chat_history})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
