import tkinter as tk
from tkinter import scrolledtext, messagebox
import pickle
import sqlite3
from datetime import datetime

# -------- LOAD MODEL --------
model = pickle.load(open("spam_model.pkl", "rb"))

# -------- DATABASE --------
def init_db():
    conn = sqlite3.connect("history.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (message TEXT, result TEXT, date TEXT)''')
    conn.commit()
    conn.close()

init_db()

# -------- DETECT FUNCTION --------
def detect_spam():
    msg = text_input.get("1.0", tk.END).strip()

    if msg == "":
        messagebox.showwarning("Input Error", "Please enter a message!")
        return

    vec = vectorizer.transform([msg])
    result = model.predict(vec)[0]

    label = "Spam" if result == 1 else "Not Spam"

    # Show result
    result_label.config(text=label, fg="red" if label == "Spam" else "green")

    # Save to DB
    conn = sqlite3.connect("history.db")
    c = conn.cursor()
    c.execute("INSERT INTO history VALUES (?, ?, ?)",
              (msg, label, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

# -------- LOAD HISTORY --------
def load_history(filter_type="all"):
    conn = sqlite3.connect("history.db")
    c = conn.cursor()

    if filter_type == "all":
        c.execute("SELECT * FROM history")
    else:
        c.execute("SELECT * FROM history WHERE result=?", (filter_type,))

    rows = c.fetchall()
    conn.close()

    history_box.delete("1.0", tk.END)

    for row in rows:
        history_box.insert(tk.END, f"{row[2]} | {row[1]} | {row[0]}\n\n")

# -------- UI SETUP --------
root = tk.Tk()
root.title("Spam Detection System")
root.geometry("700x600")

# Title
tk.Label(root, text="Spam Detection System", font=("Arial", 18, "bold")).pack(pady=10)

# Input Box
text_input = scrolledtext.ScrolledText(root, width=70, height=5)
text_input.pack(pady=10)

# Detect Button
tk.Button(root, text="Detect", command=detect_spam, bg="blue", fg="white").pack()

# Result Label
result_label = tk.Label(root, text="", font=("Arial", 16))
result_label.pack(pady=10)

# History Buttons
frame = tk.Frame(root)
frame.pack()

tk.Button(frame, text="All", command=lambda: load_history("all")).grid(row=0, column=0, padx=5)
tk.Button(frame, text="Spam", command=lambda: load_history("Spam")).grid(row=0, column=1, padx=5)
tk.Button(frame, text="Not Spam", command=lambda: load_history("Not Spam")).grid(row=0, column=2, padx=5)

# History Box
history_box = scrolledtext.ScrolledText(root, width=80, height=15)
history_box.pack(pady=10)

# Run App
root.mainloop()