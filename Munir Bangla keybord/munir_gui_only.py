import tkinter as tk
from tkinter import ttk
import json
import os

MAPPING_FILE = "mapping.json"

# Load saved mapping
if os.path.exists(MAPPING_FILE):
    with open(MAPPING_FILE, "r", encoding="utf-8") as f:
        mapping = json.load(f)
else:
    mapping = {}

def save_mapping():
    with open(MAPPING_FILE, "w", encoding="utf-8") as f:
        json.dump(mapping, f, ensure_ascii=False, indent=4)

def add_mapping():
    key = key_entry.get()
    value = value_entry.get()

    if key and value:
        mapping[key] = value
        save_mapping()
        update_list()
        key_entry.delete(0, tk.END)
        value_entry.delete(0, tk.END)

def update_list():
    listbox.delete(0, tk.END)
    for k, v in mapping.items():
        listbox.insert(tk.END, f"{k}  →  {v}")

def typing_event(event):
    ch = event.char
    if ch in mapping:
        text.insert(tk.INSERT, mapping[ch])
        return "break"

root = tk.Tk()
root.title("Bangla Keyboard Builder")
root.geometry("900x600")

frame = ttk.Frame(root)
frame.pack(fill="both", expand=True, padx=10, pady=10)

# --- Mapping editor ---
editor_frame = ttk.LabelFrame(frame, text="Add Mapping")
editor_frame.pack(fill="x", pady=10)

ttk.Label(editor_frame, text="Key:").grid(row=0, column=0)
key_entry = ttk.Entry(editor_frame, width=10)
key_entry.grid(row=0, column=1)

ttk.Label(editor_frame, text="Bangla:").grid(row=0, column=2)
value_entry = ttk.Entry(editor_frame, width=10)
value_entry.grid(row=0, column=3)

ttk.Button(editor_frame, text="Add / Update", command=add_mapping).grid(row=0, column=4, padx=10)

# --- Mapping list ---
listbox = tk.Listbox(frame, height=8)
listbox.pack(fill="x", pady=10)

update_list()

# --- Typing area ---
typing_frame = ttk.LabelFrame(frame, text="Typing Area")
typing_frame.pack(fill="both", expand=True)

text = tk.Text(typing_frame, font=("Nirmala UI", 16))
text.pack(fill="both", expand=True)

text.bind("<Key>", typing_event)

root.mainloop()