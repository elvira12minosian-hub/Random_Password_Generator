import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
import json
import os
from datetime import datetime

# ---------- Конфигурация ----------
HISTORY_FILE = "password_history.json"

# ---------- Функции генерации ----------
def generate_password(length, use_digits, use_letters, use_symbols):
    """Генерирует случайный пароль на основе выбранных наборов символов."""
    chars = ""
    if use_digits:
        chars += string.digits
    if use_letters:
        chars += string.ascii_letters
    if use_symbols:
        chars += string.punctuation

    if not chars:
        raise ValueError("Не выбран ни один набор символов")

    # Генерация пароля: выбираем length случайных символов
    password = ''.join(random.choice(chars) for _ in range(length))
    return password

# ---------- Работа с историей ----------
def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def add_to_history(password, length, digits, letters, symbols):
    entry = {
        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "password": password,
        "length": length,
        "digits": digits,
        "letters": letters,
        "symbols": symbols
    }
    history = load_history()
    history.insert(0, entry)   # новые записи сверху
    # Ограничим историю 50 записями
    if len(history) > 50:
        history = history[:50]
    save_history(history)
    return history

def update_history_table(history):
    for row in history_table.get_children():
        history_table.delete(row)
    for entry in history:
        # Показываем только первые 20 символов пароля (для безопасности)
        password_display = entry["password"][:20] + "…" if len(entry["password"]) > 20 else entry["password"]
        history_table.insert("", tk.END, values=(
            entry["datetime"],
            password_display,
            entry["length"],
            "✓" if entry["digits"] else "✗",
            "✓" if entry["letters"] else "✗",
            "✓" if entry["symbols"] else "✗"
        ))

def load_history_into_table():
    history = load_history()
    update_history_table(history)

# ---------- Генерация и отображение ----------
def generate_and_display():
    try:
        length = int(slider_length.get())
    except ValueError:
        length = 12

    # Проверка длины (ограничения)
    if length < 4:
        messagebox.showwarning("Неверная длина", "Длина пароля не может быть меньше 4 символов.")
        return
    if length > 50:
        messagebox.showwarning("Неверная длина", "Длина пароля не может быть больше 50 символов.")
        return

    use_digits = var_digits.get()
    use_letters = var_letters.get()
    use_symbols = var_symbols.get()

    if not (use_digits or use_letters or use_symbols):
        messagebox.showwarning("Нет символов", "Выберите хотя бы один тип символов (цифры, буквы, спецсимволы).")
        return

    try:
        password = generate_password(length, use_digits, use_letters, use_symbols)
        # Отображаем пароль
        label_password.config(text=password)
        # Копирование в буфер обмена
        root.clipboard_clear()
        root.clipboard_append(password)
        # Сохраняем в историю
        new_history = add_to_history(password, length, use_digits, use_letters, use_symbols)
        update_history_table(new_history)
    except Exception as e:
        messagebox.showerror("Ошибка генерации", str(e))

# ---------- Создание GUI ----------
root = tk.Tk()
root.title("Random Password Generator")
root.geometry("700x550")
root.resizable(False, True)

# Фрейм настроек
frame_settings = ttk.LabelFrame(root, text="Настройки пароля", padding=10)
frame_settings.pack(fill="x", padx=10, pady=5)

# Ползунок длины
ttk.Label(frame_settings, text="Длина пароля:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
slider_length = tk.Scale(frame_settings, from_=4, to=50, orient=tk.HORIZONTAL, length=200)
slider_length.set(12)
slider_length.grid(row=0, column=1, padx=5, pady=5)
label_length_value = ttk.Label(frame_settings, text="12")
label_length_value.grid(row=0, column=2, padx=5)

def update_length_label(val):
    label_length_value.config(text=str(int(float(val))))
slider_length.config(command=update_length_label)

# Чекбоксы
var_digits = tk.BooleanVar(value=True)
var_letters = tk.BooleanVar(value=True)
var_symbols = tk.BooleanVar(value=False)

chk_digits = ttk.Checkbutton(frame_settings, text="Цифры (0-9)", variable=var_digits)
chk_digits.grid(row=1, column=0, sticky="w", padx=5, pady=5)
chk_letters = ttk.Checkbutton(frame_settings, text="Буквы (A-Z, a-z)", variable=var_letters)
chk_letters.grid(row=1, column=1, sticky="w", padx=5, pady=5)
chk_symbols = ttk.Checkbutton(frame_settings, text="Спецсимволы (!@#$%...)", variable=var_symbols)
chk_symbols.grid(row=1, column=2, sticky="w", padx=5, pady=5)

# Кнопка генерации
btn_generate = ttk.Button(frame_settings, text="Сгенерировать пароль", command=generate_and_display)
btn_generate.grid(row=2, column=0, columnspan=3, pady=10)

# Отображение сгенерированного пароля
frame_password = ttk.LabelFrame(root, text="Сгенерированный пароль (скопирован в буфер)", padding=10)
frame_password.pack(fill="x", padx=10, pady=5)
label_password = ttk.Label(frame_password, text="", font=("Courier", 12, "bold"), foreground="blue")
label_password.pack()

# История
frame_history = ttk.LabelFrame(root, text="История паролей", padding=10)
frame_history.pack(fill="both", expand=True, padx=10, pady=5)

columns = ("Дата/время", "Пароль", "Длина", "Цифры", "Буквы", "Символы")
history_table = ttk.Treeview(frame_history, columns=columns, show="headings", height=8)
history_table.heading("Дата/время", text="Дата/время")
history_table.heading("Пароль", text="Пароль (частично)")
history_table.heading("Длина", text="Длина")
history_table.heading("Цифры", text="Цифры")
history_table.heading("Буквы", text="Буквы")
history_table.heading("Символы", text="Спецсимволы")
history_table.column("Дата/время", width=140)
history_table.column("Пароль", width=150)
history_table.column("Длина", width=50)
history_table.column("Цифры", width=60)
history_table.column("Буквы", width=60)
history_table.column("Символы", width=80)
history_table.pack(fill="both", expand=True)

# Кнопка загрузки истории
btn_load = ttk.Button(frame_history, text="Загрузить сохранённую историю", command=load_history_into_table)
btn_load.pack(pady=5)

# Загрузка существующей истории при старте
load_history_into_table()

root.mainloop()