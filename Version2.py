import tkinter as tk
from tkinter import scrolledtext, ttk
import threading
import time
import ollama

# ==========================================================
# Utility
# ==========================================================
def timestamp():
    return time.strftime("%H:%M:%S")

# ==========================================================
# Typing animation
# ==========================================================
_typing_running = False

def start_typing_animation():
    """Shows animated dots while waiting for model reply."""
    global _typing_running
    _typing_running = True
    dots = ["", ".", "..", "..."]

    def animate():
        i = 0
        while _typing_running:
            typing_label.config(text="Typing" + dots[i % 4])
            i += 1
            time.sleep(0.4)

    threading.Thread(target=animate, daemon=True).start()

def stop_typing_animation():
    """Stops animated dots."""
    global _typing_running
    _typing_running = False
    typing_label.config(text="")

# ==========================================================
# Model call
# ==========================================================
def call_model(prompt, model, system_prompt):
    """Wrapper for ollama.chat, returns model reply or error."""
    try:
        messages = []
        if system_prompt.strip():
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        response = ollama.chat(model=model, messages=messages)
        if "message" in response:
            return True, response["message"]["content"]
        return True, str(response)
    except Exception as e:
        return False, str(e)

# ==========================================================
# GUI handlers
# ==========================================================
def send_message():
    prompt = input_box.get("1.0", tk.END).strip()
    if not prompt:
        return

    # insert user message bubble (right aligned)
    insert_bubble(prompt, "user")
    input_box.delete("1.0", tk.END)

    # prepare call
    model = model_var.get()
    system_prompt = system_box.get("1.0", tk.END)

    start_typing_animation()

    def worker():
        success, result = call_model(prompt, model, system_prompt)

        def update_ui():
            stop_typing_animation()
            if success:
                insert_bubble(result, "model")
            else:
                insert_bubble("Error: " + result, "error")

        root.after(0, update_ui)

    threading.Thread(target=worker, daemon=True).start()

def insert_bubble(text, sender):
    """Creates left/right aligned chat bubbles."""
    chat_box.config(state="normal")

    if sender == "user":
        chat_box.insert(tk.END, f"[{timestamp()}] You:\n", "time-right")
        chat_box.insert(tk.END, text + "\n\n", "bubble-right")

    elif sender == "model":
        m = model_var.get()
        chat_box.insert(tk.END, f"[{timestamp()}] {m}:\n", "time-left")
        chat_box.insert(tk.END, text + "\n\n", "bubble-left")

    else:   # error
        chat_box.insert(tk.END, text + "\n\n", "error")

    chat_box.config(state="disabled")
    chat_box.yview(tk.END)

# ==========================================================
# Tkinter UI
# ==========================================================
root = tk.Tk()
root.title("Saramsha ChatBot")
root.geometry("900x700")
root.configure(bg="#1e1e1e")

# ---------------------------
# Top selector panel
# ---------------------------
top_frame = tk.Frame(root, bg="#1e1e1e")
top_frame.pack(fill="x", pady=5)

model_var = tk.StringVar(value="tinyllama")
model_label = tk.Label(top_frame, text="Model:", fg="white", bg="#1e1e1e")
model_label.pack(side="left", padx=(10, 5))

model_combo = ttk.Combobox(top_frame, textvariable=model_var, width=20)
model_combo["values"] = ["tinyllama", "llama3:8b"]
model_combo.pack(side="left", padx=5)

# ---------------------------
# Chat display
# ---------------------------
chat_box = scrolledtext.ScrolledText(root, wrap="word", bg="#111", fg="white",
                                     font=("Segoe UI", 12))
chat_box.pack(fill="both", expand=True, padx=10, pady=5)
chat_box.config(state="disabled")

# Tags for bubbles
chat_box.tag_config("bubble-left", foreground="white", background="#2d2d2d",
                    justify="left", wrap="word", lmargin1=10, lmargin2=20, rmargin=150)
chat_box.tag_config("bubble-right", foreground="white", background="#0e639c",
                    justify="right", wrap="word", lmargin1=150, lmargin2=20, rmargin=10)
chat_box.tag_config("time-left", foreground="#9b9b9b", justify="left")
chat_box.tag_config("time-right", foreground="#9b9b9b", justify="right")
chat_box.tag_config("error", foreground="red")

# ---------------------------
# System prompt box
# ---------------------------
sys_frame = tk.LabelFrame(root, text="System Prompt (optional)", fg="white", bg="#1e1e1e")
sys_frame.pack(fill="x", padx=10, pady=3)

system_box = scrolledtext.ScrolledText(sys_frame, height=3, wrap="word",
                                       bg="#222", fg="white")
system_box.pack(fill="x")

# ---------------------------
# Message input area
# ---------------------------
bottom_frame = tk.Frame(root, bg="#1e1e1e")
bottom_frame.pack(fill="x", padx=10, pady=10)

input_box = scrolledtext.ScrolledText(bottom_frame, height=4, wrap="word",
                                      bg="#2d2d2d", fg="white")
input_box.pack(side="left", fill="both", expand=True)

send_btn = ttk.Button(bottom_frame, text="Send", command=send_message)
send_btn.pack(side="left", padx=10)

# ---------------------------
# Typing animation label
# ---------------------------
typing_label = tk.Label(root, text="", fg="white", bg="#1e1e1e", font=("Segoe UI", 11))
typing_label.pack(pady=(0, 5))

# Ctrl+Enter = send
def ctrl_enter(event):
    send_message()
    return "break"

input_box.bind("<Control-Return>", ctrl_enter)

# Run app
root.mainloop()
