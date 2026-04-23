import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

DATA_FILE = "expenses.json"

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.expenses = []
        self.load_data()

        # Поля ввода
        input_frame = ttk.LabelFrame(root, text="Добавить расход", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame, width=15)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var,
                                           values=["Еда", "Транспорт", "Развлечения", "Здоровье", "Другое"],
                                           width=15)
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=4, padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=12)
        self.date_entry.grid(row=0, column=5, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        add_btn = ttk.Button(input_frame, text="Добавить расход", command=self.add_expense)
        add_btn.grid(row=0, column=6, padx=10, pady=5)

        # Фильтры
        filter_frame = ttk.LabelFrame(root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Категория:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_category_var = tk.StringVar(value="Все")
        self.filter_category_combo = ttk.Combobox(filter_frame, textvariable=self.filter_category_var,
                                                  values=["Все", "Еда", "Транспорт", "Развлечения", "Здоровье", "Другое"],
                                                  width=15)
        self.filter_category_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(filter_frame, text="Дата от (ГГГГ-ММ-ДД):").grid(row=0, column=2, padx=5, pady=5)
        self.start_date_entry = ttk.Entry(filter_frame, width=12)
        self.start_date_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="Дата до (ГГГГ-ММ-ДД):").grid(row=0, column=4, padx=5, pady=5)
        self.end_date_entry = ttk.Entry(filter_frame, width=12)
        self.end_date_entry.grid(row=0, column=5, padx=5, pady=5)

        filter_btn = ttk.Button(filter_frame, text="Применить фильтр", command=self.filter_expenses)
        filter_btn.grid(row=0, column=6, padx=10, pady=5)

        clear_filter_btn = ttk.Button(filter_frame, text="Сбросить фильтр", command=self.clear_filter)
        clear_filter_btn.grid(row=0, column=7, padx=5, pady=5)

        # Таблица расходов
        columns = ("id", "date", "category", "amount")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
        self.tree.heading("id", text="№")
        self.tree.heading("date", text="Дата")
        self.tree.heading("category", text="Категория")
        self.tree.heading("amount", text="Сумма (руб)")
        self.tree.column("id", width=40)
        self.tree.column("date", width=100)
        self.tree.column("category", width=120)
        self.tree.column("amount", width=100)
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        # Итоговая сумма
        self.total_label = ttk.Label(root, text="Общая сумма за период: 0.00 руб", font=("Arial", 12, "bold"))
        self.total_label.pack(pady=10)

        # Кнопки управления
        btn_frame = ttk.Frame(root)
        btn_frame.pack(pady=5)

        delete_btn = ttk.Button(btn_frame, text="Удалить выбранный расход", command=self.delete_expense)
        delete_btn.pack(side="left", padx=5)

        save_btn = ttk.Button(btn_frame, text="Сохранить в JSON", command=self.save_data)
        save_btn.pack(side="left", padx=5)

        load_btn = ttk.Button(btn_frame, text="Загрузить из JSON", command=self.load_data)
        load_btn.pack(side="left", padx=5)

        self.update_table()

    def add_expense(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму (число)!")
            return

        category = self.category_var.get()
        if not category:
            messagebox.showerror("Ошибка", "Выберите категорию!")
            return

        date_str = self.date_entry.get()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД (например, 2025-04-23)!")
            return

        new_id = max([e["id"] for e in self.expenses], default=0) + 1
        self.expenses.append({
            "id": new_id,
            "amount": amount,
            "category": category,
            "date": date_str
        })
        self.save_data()
        self.clear_filter()
        self.update_table()
        self.amount_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления!")
            return
        for item in selected:
            item_id = int(self.tree.item(item, "values")[0])
            self.expenses = [e for e in self.expenses if e["id"] != item_id]
        self.save_data()
        self.filter_expenses()

    def filter_expenses(self):
        category_filter = self.filter_category_var.get()
        start_date = self.start_date_entry.get()
        end_date = self.end_date_entry.get()

        filtered = self.expenses.copy()

        if category_filter != "Все":
            filtered = [e for e in filtered if e["category"] == category_filter]

        if start_date:
            try:
                start = datetime.strptime(start_date, "%Y-%m-%d")
                filtered = [e for e in filtered if datetime.strptime(e["date"], "%Y-%m-%d") >= start]
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты 'от'!")
                return

        if end_date:
            try:
                end = datetime.strptime(end_date, "%Y-%m-%d")
                filtered = [e for e in filtered if datetime.strptime(e["date"], "%Y-%m-%d") <= end]
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты 'до'!")
                return

        total = sum(e["amount"] for e in filtered)
        self.total_label.config(text=f"Общая сумма за период: {total:.2f} руб")

        self.tree.delete(*self.tree.get_children())
        for exp in sorted(filtered, key=lambda x: x["date"]):
            self.tree.insert("", tk.END, values=(exp["id"], exp["date"], exp["category"], f"{exp['amount']:.2f}"))

    def clear_filter(self):
        self.filter_category_var.set("Все")
        self.start_date_entry.delete(0, tk.END)
        self.end_date_entry.delete(0, tk.END)
        self.filter_expenses()

    def update_table(self):
        self.filter_expenses()

    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.expenses, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.expenses = json.load(f)
            except Exception:
                self.expenses = []
        else:
            self.expenses = []

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
