import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

# -------------------- НАСТРОЙКИ --------------------
API_KEY = "YOUR_API_KEY"          # замените на свой ключ
BASE_URL = "https://v6.exchangerate-api.com/v6"
HISTORY_FILE = "history.json"

# Список валют (ISO-коды) для выпадающих списков
CURRENCIES = [
    "USD", "EUR", "RUB", "GBP", "JPY", "CNY", "KZT", "UAH",
    "CAD", "AUD", "CHF", "INR", "BRL", "ZAR", "TRY"
]

# -------------------- РАБОТА С ИСТОРИЕЙ --------------------
def load_history():
    """Загрузка истории из JSON-файла, если он существует."""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(history_list):
    """Сохранение списка записей в JSON."""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history_list, f, indent=2, ensure_ascii=False)

def add_to_history(from_cur, to_cur, amount, result, rate):
    """Добавление новой конвертации в историю и обновление таблицы."""
    record = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "from": from_cur,
        "to": to_cur,
        "amount": amount,
        "result": result,
        "rate": rate
    }
    history.append(record)
    save_history(history)
    refresh_history_table()

def refresh_history_table():
    """Отображение всей истории в Treeview."""
    for row in table.get_children():
        table.delete(row)
    for entry in history:
        table.insert("", tk.END, values=(
            entry["timestamp"],
            entry["from"],
            entry["to"],
            f"{entry['amount']:.2f}",
            f"{entry['result']:.2f}",
            f"{entry['rate']:.4f}"
        ))

# -------------------- КОНВЕРТАЦИЯ --------------------
def get_exchange_rate(from_currency, to_currency):
    """Получение курса из API. Возвращает rate (1 from_cur = X to_cur)."""
    # ExchangeRate-API бесплатно даёт курсы только с базовой USD.
    # Поэтому используем два запроса, если базовая не USD.
    # Удобнее: запросить все курсы относительно USD, а потом сконвертировать через USD.
    url = f"{BASE_URL}/{API_KEY}/latest/USD"
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if data["result"] != "success":
            raise Exception("API error")
        rates = data["conversion_rates"]
        if from_currency not in rates or to_currency not in rates:
            raise ValueError("Валюта не найдена в ответе API")
        # из валюты в USD: 1 from = X USD? Нет, rates[from] означает 1 USD = X from.
        # Чтобы получить курс from -> to, делаем: rate = rates[to] / rates[from]
        return rates[to_currency] / rates[from_currency]
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Ошибка сети", f"Не удалось подключиться к API:\n{e}")
        return None
    except Exception as e:
        messagebox.showerror("Ошибка", f"Ошибка получения курса:\n{e}")
        return None

def convert():
    """Основная функция конвертации по нажатию кнопки."""
    from_cur = combo_from.get().strip().upper()
    to_cur = combo_to.get().strip().upper()
    amount_str = entry_amount.get().strip()

    # Валидация выбора валют
    if from_cur not in CURRENCIES or to_cur not in CURRENCIES:
        messagebox.showwarning("Некорректный ввод", "Выберите валюту из списка.")
        return
    if from_cur == to_cur:
        messagebox.showwarning("Некорректный ввод", "Валюты должны различаться.")
        return

    # Валидация суммы
    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except ValueError:
        messagebox.showwarning("Некорректный ввод", "Введите положительное число.")
        return

    # Получаем курс и считаем
    rate = get_exchange_rate(from_cur, to_cur)
    if rate is None:
        return  # ошибка уже показана
    result = amount * rate

    # Отображаем результат
    label_result.config(
        text=f"{amount:.2f} {from_cur} = {result:.2f} {to_cur}\nКурс: 1 {from_cur} = {rate:.4f} {to_cur}"
    )

    # Добавляем в историю
    add_to_history(from_cur, to_cur, amount, result, rate)

# -------------------- ИНТЕРФЕЙС --------------------
root = tk.Tk()
root.title("Currency Converter")
root.geometry("600x500")
root.resizable(False, False)

# Фрейм ввода
frame_input = ttk.LabelFrame(root, text="Конвертация валют", padding=10)
frame_input.pack(fill="x", padx=10, pady=5)

# Из валюты
ttk.Label(frame_input, text="Из валюты:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
combo_from = ttk.Combobox(frame_input, values=CURRENCIES, state="readonly", width=5)
combo_from.grid(row=0, column=1, padx=5, pady=5)
combo_from.set("USD")

# В валюту
ttk.Label(frame_input, text="В валюту:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
combo_to = ttk.Combobox(frame_input, values=CURRENCIES, state="readonly", width=5)
combo_to.grid(row=0, column=3, padx=5, pady=5)
combo_to.set("EUR")

# Сумма
ttk.Label(frame_input, text="Сумма:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
entry_amount = ttk.Entry(frame_input, width=15)
entry_amount.grid(row=1, column=1, padx=5, pady=5)

# Кнопка конвертации
btn_convert = ttk.Button(frame_input, text="Конвертировать", command=convert)
btn_convert.grid(row=1, column=2, columnspan=2, padx=5, pady=5)

# Метка результата
label_result = ttk.Label(frame_input, text="", font=("Arial", 11, "bold"))
label_result.grid(row=2, column=0, columnspan=4, pady=10)

# Фрейм таблицы истории
frame_history = ttk.LabelFrame(root, text="История конвертаций", padding=10)
frame_history.pack(fill="both", expand=True, padx=10, pady=5)

columns = ("Время", "Из", "В", "Сумма", "Результат", "Курс")
table = ttk.Treeview(frame_history, columns=columns, show="headings", height=10)
for col in columns:
    table.heading(col, text=col)
    table.column(col, width=90, anchor="center")
table.pack(fill="both", expand=True)

# Полоса прокрутки
scrollbar = ttk.Scrollbar(frame_history, orient="vertical", command=table.yview)
table.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")

# Загрузка сохранённой истории
history = load_history()
refresh_history_table()

root.mainloop()