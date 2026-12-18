import csv
import os
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, filedialog

FIELDS = ["id", "name", "category", "quantity", "price", "location", "created_at"]
LABELS = ["ID", "Назва", "Категорія", "Кількість", "Ціна", "Склад/полиця", "Створено"]
# Файл за замовчуванням лежить поруч зі скриптом, звідки б його не запускали
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "items.csv")

def validate(item):
    item = {k: str(item.get(k) or "").strip() for k in FIELDS}
    errors = {}
    for f in ("name", "category"):
        if not item[f]:
            errors[f] = f"поле «{LABELS[FIELDS.index(f)]}» порожнє"
    if item["quantity"].isdigit():
        item["quantity"] = int(item["quantity"])
    else:
        errors["quantity"] = "кількість — ціле число ≥ 0"
    price = item["price"].replace(",", ".")
    item["price"] = float(price) if price.replace(".", "", 1).isdigit() else -1
    if item["price"] < 0:
        errors["price"] = "ціна — число ≥ 0"
    return item, errors

class CsvStorage:
    """Уся робота з файлом тут — вікно викликає лише load() і save()."""
    filetypes = [("CSV", "*.csv")]

    def load(self, path):
        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not set(FIELDS[:-1]) <= set(reader.fieldnames or []):
                raise ValueError("Неправильні заголовки. Потрібно: " + ",".join(FIELDS))
            return list(reader)

    def save(self, path, items):
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(items)

class App:
    def __init__(self, root, storage):
        self.root, self.storage, self.items, self.path, self.selected = root, storage, {}, None, None
        root.title("Облік товарів")
        ttk.Style().theme_use("clam")  # у цій темі підсвічування працює і на Windows
        ttk.Style().configure("Error.TEntry", fieldbackground="#fbb")
        menu, file_menu = tk.Menu(root), tk.Menu(root, tearoff=0)
        for label, cmd in [("Відкрити...", self.open), ("Зберегти", self.save), ("Зберегти як...", lambda: self.save(True))]:
            file_menu.add_command(label=label, command=cmd)
        menu.add_cascade(label="Файл", menu=file_menu)
        root.config(menu=menu)
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *a: self.refresh())
        ttk.Label(root, text="Пошук:").grid(row=0, column=0, padx=5)
        ttk.Entry(root, textvariable=self.search).grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.tree = ttk.Treeview(root, columns=FIELDS, show="headings")
        for f, label in zip(FIELDS, LABELS):
            self.tree.heading(f, text=label)
            self.tree.column(f, width=100)
        self.tree.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        form = ttk.Frame(root)
        form.grid(row=1, column=2, sticky="n", padx=5)
        self.vars, self.entries = {}, {}
        for i, (f, label) in enumerate(zip(FIELDS[:-1], LABELS)):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w")
            self.vars[f] = tk.StringVar()
            self.entries[f] = ttk.Entry(form, textvariable=self.vars[f])
            self.entries[f].grid(row=i, column=1, pady=2)
        buttons = [("Додати", self.add), ("Оновити", lambda: self.add(update=True)),
                   ("Видалити", self.delete), ("Очистити форму", self.clear)]
        for i, (text, cmd) in enumerate(buttons):
            ttk.Button(form, text=text, command=cmd).grid(row=10 + i, column=0, columnspan=2, sticky="ew")
        self.status = ttk.Label(root, text="Готово", relief="sunken")
        self.status.grid(row=2, column=0, columnspan=3, sticky="ew")
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        # Автозавантаження: при старті читаємо файл за замовчуванням, якщо він є
        self.path = DATA_FILE
        if os.path.exists(DATA_FILE) and not self.load_file(DATA_FILE):
            self.path = None  # файл зіпсований — не перезаписуємо його мовчки при виході
        # Автозбереження: хрестик вікна викликає on_close замість простого закриття
        root.protocol("WM_DELETE_WINDOW", self.on_close)

    def refresh(self, message=None):
        q = self.search.get().lower()
        self.tree.delete(*self.tree.get_children())
        for it in self.items.values():
            if q in it["name"].lower() or q in it["category"].lower():
                self.tree.insert("", "end", iid=it["id"], values=[it[f] for f in FIELDS])
        if message:  # після змін: очищаємо форму і пишемо в рядок стану
            self.clear()
            self.status.config(text=message)

    def add(self, update=False):
        if update and not self.selected:
            return self.status.config(text="Оберіть товар у таблиці")
        old_id = self.selected if update else None
        item, errors = validate({f: v.get() for f, v in self.vars.items()})
        item["id"] = item["id"] or str(max([int(i) for i in self.items if i.isdigit()] + [0]) + 1)
        if item["id"] in self.items and item["id"] != old_id:
            errors["id"] = "такий ID вже існує"
        for f, entry in self.entries.items():  # підсвічуємо некоректні поля
            entry.configure(style="Error.TEntry" if f in errors else "TEntry")
        if errors:
            return self.status.config(text="Помилка: " + "; ".join(errors.values()))
        item["created_at"] = self.items.pop(old_id)["created_at"] if old_id else datetime.now().strftime("%Y-%m-%d %H:%M")
        self.items[item["id"]] = item
        self.refresh(("Оновлено: " if old_id else "Додано: ") + item["name"])

    def delete(self):
        if self.selected and messagebox.askyesno("Видалення", "Видалити вибраний товар?"):
            del self.items[self.selected]
            self.refresh("Товар видалено")

    def clear(self):
        for v in self.vars.values():
            v.set("")
        self.selected = None

    def on_select(self, event):
        if self.tree.selection():
            self.selected = self.tree.selection()[0]
            for f in self.vars:
                self.vars[f].set(self.items[self.selected][f])

    def open(self):
        path = filedialog.askopenfilename(filetypes=self.storage.filetypes)
        if path:
            self.load_file(path)

    def load_file(self, path):
        """Читає файл; повертає True, якщо все добре, і False, якщо була помилка."""
        try:
            loaded = {}
            for n, row in enumerate(self.storage.load(path), start=2):
                item, errors = validate(row)
                item["id"] = item["id"] or f"auto{n}"
                if errors or item["id"] in loaded:
                    raise ValueError(f"Рядок {n}: " + ("; ".join(errors.values()) or "ID повторюється"))
                loaded[item["id"]] = item
        except Exception as e:
            messagebox.showerror("Помилка відкриття", str(e))
            return False
        self.items, self.path = loaded, path  # повна заміна даних
        self.refresh(f"Завантажено {len(loaded)} товарів")
        return True

    def save(self, ask_path=False):
        """Зберігає дані; повертає True, якщо збережено, і False, якщо ні."""
        path = self.path if self.path and not ask_path else \
            filedialog.asksaveasfilename(defaultextension=".csv", filetypes=self.storage.filetypes)
        if not path:
            return False
        try:
            self.storage.save(path, self.items.values())
        except OSError as e:
            messagebox.showerror("Помилка збереження", str(e))
            return False
        self.path = path
        self.status.config(text=f"Збережено у {path}")
        return True

    def on_close(self):
        # Закриваємо, лише якщо збереглося або користувач сам погодився втратити дані
        if self.save() or messagebox.askyesno("Вихід", "Дані не збережено. Закрити без збереження?"):
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    App(root, CsvStorage())
    root.mainloop()