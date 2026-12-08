#Назначение: бизнес-логика системы учёта и бронирования учебных аудиторий
#Автор: Городенская И.С., Ермолина М.А.
#Дата: 08.12.2026

import os
import tkinter as tk
from tkinter import ttk, messagebox

from repository import (
    find_user, login_exists, create_user, get_all_users,
    get_all_bookings, get_booking, update_booking, delete_booking,
    get_all_auditoriums, get_all_repairs,
)
from services import validate_booking, create_booking, check_availability
from utils import is_valid_email, only_digits

DARK = "#1f2a3a"
DARK2 = "#16202e"
WHITE = "#ffffff"
GREEN = "#2e7d32"
RED = "#c62828"
FONT = ("Arial", 10)
FONT_B = ("Arial", 10, "bold")
FONT_T = ("Arial", 14, "bold")


# ===================== ОКНО ВХОДА =====================
class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Система учёта и бронирования учебных аудиторий")
        self.geometry("420x520")
        self.configure(bg=WHITE)
        self._build()

    def _build(self):
        header = tk.Frame(self, bg=DARK, height=70)
        header.pack(fill="x")
        tk.Label(header, text="СИСТЕМА УЧЁТА И БРОНИРОВАНИЯ УЧЕБНЫХ АУДИТОРИЙ",
                 bg=DARK, fg=WHITE, font=("Arial", 11, "bold"),
                 wraplength=380, justify="center").pack(pady=15)

        card = tk.Frame(self, bg=WHITE, bd=1, relief="solid")
        card.pack(padx=30, pady=25, fill="both", expand=True)

        tk.Label(card, text="Вход в систему", bg=WHITE, font=FONT_T).pack(pady=20)

        tk.Label(card, text="Логин", bg=WHITE, font=FONT).pack(anchor="w", padx=25)
        self.login = tk.Entry(card, font=FONT)
        self.login.pack(fill="x", padx=25, pady=(0, 10))

        tk.Label(card, text="Пароль *", bg=WHITE, font=FONT).pack(anchor="w", padx=25)
        self.password = tk.Entry(card, font=FONT, show="*")
        self.password.pack(fill="x", padx=25, pady=(0, 15))

        tk.Button(card, text="Войти", bg=GREEN, fg=WHITE, font=FONT_B,
                  relief="flat", cursor="hand2", command=self.do_login
                  ).pack(fill="x", padx=25, pady=5)

        row = tk.Frame(card, bg=WHITE)
        row.pack(pady=10)
        tk.Button(row, text="Регистрация", font=FONT, command=self.open_register
                  ).pack(side="left", padx=5)
        tk.Button(row, text="Выход", font=FONT, command=self.destroy
                  ).pack(side="left", padx=5)

        self.bind("<Return>", lambda e: self.do_login())
        self.bind("<Escape>", lambda e: self.destroy())

    def do_login(self):
        login = self.login.get().strip()
        pwd = self.password.get().strip()
        if not login or not pwd:
            messagebox.showerror("Ошибка", "Заполните логин и пароль")
            return
        user = find_user(login, pwd)
        if not user:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")
            return
        user_id, fio, role, _ = user
        self.destroy()
        MainWindow(user_id, fio, role).mainloop()

    def open_register(self):
        RegisterWindow(self)


# ===================== ОКНО РЕГИСТРАЦИИ =====================
class RegisterWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Регистрация")
        self.geometry("420x700")
        self.configure(bg=WHITE)
        self.grab_set()

        header = tk.Frame(self, bg=DARK, height=60)
        header.pack(fill="x")
        tk.Label(header, text="РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ", bg=DARK, fg=WHITE,
                 font=("Arial", 12, "bold")).pack(pady=15)

        body = tk.Frame(self, bg=WHITE)
        body.pack(fill="both", expand=True, padx=25, pady=15)

        self.entries = {}
        fields = [
            ("fio", "ФИО *"), ("email", "E-mail *"),
            ("phone", "Телефон * (только цифры)"),
            ("login", "Логин *"), ("password", "Пароль * (не менее 8 символов)"),
            ("password2", "Повтор пароля *"),
        ]
        for key, label in fields:
            tk.Label(body, text=label, bg=WHITE, font=FONT).pack(anchor="w", pady=(6, 0))
            e = tk.Entry(body, font=FONT, show="*" if "password" in key else "")
            e.pack(fill="x")
            self.entries[key] = e

        vcmd = (self.register(lambda p: only_digits(p)), "%P")
        self.entries["phone"].configure(validate="key", validatecommand=vcmd)

        tk.Label(body, text="Роль *", bg=WHITE, font=FONT).pack(anchor="w", pady=(6, 0))
        self.role = ttk.Combobox(body, state="readonly",
                                 values=["Диспетчер", "Завхоз", "Администратор",
                                         "Преподаватель", "Заместитель директора"])
        self.role.pack(fill="x")

        self.agree = tk.BooleanVar()
        tk.Checkbutton(body, text="Согласен с обработкой персональных данных",
                       variable=self.agree, bg=WHITE, font=FONT
                       ).pack(anchor="w", pady=10)

        tk.Button(body, text="Зарегистрироваться", bg=GREEN, fg=WHITE,
                  font=FONT_B, relief="flat", command=self.do_register
                  ).pack(fill="x", pady=5)
        tk.Button(body, text="Назад", font=FONT, command=self.destroy
                  ).pack(fill="x")

    def do_register(self):
        v = {k: e.get().strip() for k, e in self.entries.items()}
        errors = []
        for key in ("fio", "email", "phone", "login", "password", "password2"):
            if not v[key]:
                errors.append(f"Заполните поле: {key}")
        if v["email"] and not is_valid_email(v["email"]):
            errors.append("Некорректный e-mail")
        if v["password"] and len(v["password"]) < 8:
            errors.append("Пароль должен быть не менее 8 символов")
        if v["password"] != v["password2"]:
            errors.append("Пароли не совпадают")
        if not self.role.get():
            errors.append("Выберите роль")
        if not self.agree.get():
            errors.append("Поставьте галочку «Согласен с обработкой...»")
        if not errors and login_exists(v["login"]):
            errors.append("Такой логин уже существует")
        if errors:
            messagebox.showerror("Ошибка", "\n".join(errors))
            return

        create_user(v["fio"], self.role.get(), v["login"], v["password"])
        messagebox.showinfo("Готово", "Пользователь зарегистрирован")
        self.destroy()


# ===================== ГЛАВНОЕ ОКНО =====================
class MainWindow(tk.Tk):
    def __init__(self, user_id: int, fio: str, role: str):
        super().__init__()
        self.user_id = user_id
        self.fio = fio
        self.role = role
        self.title("Система бронирования")
        self.geometry("1100x650")

        self._build_header()
        self._build_menu()
        self._build_workspace()

        self.show_section("Главная")

    def _build_header(self):
        header = tk.Frame(self, bg=DARK, height=40)
        header.pack(fill="x")
        tk.Label(header, text="СИСТЕМА БРОНИРОВАНИЯ", bg=DARK, fg=WHITE,
                 font=("Arial", 11, "bold")).pack(side="left", padx=15, pady=8)
        tk.Label(header, text=f"Пользователь: {self.fio} ({self.role})",
                 bg=DARK, fg=WHITE, font=FONT).pack(side="right", padx=15)

    def _build_menu(self):
        self.menu = tk.Frame(self, bg=DARK2, width=190)
        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)

        items = ["Главная", "Бронирование", "Журнал броней", "Аудитории"]
        if self.role in ("Завхоз", "Администратор", "Диспетчер"):
            items.append("Ремонты")
        items.append("Отчёты")
        if self.role in ("Администратор", "Диспетчер"):
            items.append("Пользователи")

        for name in items:
            tk.Button(self.menu, text=name, bg=DARK2, fg=WHITE, font=FONT,
                      relief="flat", anchor="w", padx=15, cursor="hand2",
                      command=lambda n=name: self.show_section(n)
                      ).pack(fill="x", pady=1)

    def _build_workspace(self):
        self.work = tk.Frame(self, bg=WHITE)
        self.work.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    def clear_work(self):
        for w in self.work.winfo_children():
            w.destroy()

    def show_section(self, name: str):
        self.clear_work()
        tk.Label(self.work, text=name, bg=WHITE, font=FONT_T).pack(anchor="w", pady=(0, 10))
        if name == "Главная":
            self._section_home()
        elif name == "Бронирование":
            self._section_booking()
        elif name == "Журнал броней":
            self._section_journal()
        elif name == "Аудитории":
            self._section_auditoriums()
        elif name == "Ремонты":
            self._section_repairs()
        elif name == "Отчёты":
            self._section_reports()
        elif name == "Пользователи":
            self._section_users()

    # ---------- разделы ----------
    def _section_home(self):
        tk.Label(self.work, text=f"Добро пожаловать, {self.fio}!",
                 bg=WHITE, font=("Arial", 12)).pack(anchor="w")
        tk.Label(self.work, text=f"Ваша роль: {self.role}", bg=WHITE, font=FONT).pack(anchor="w")

    def _section_booking(self):
        form = tk.Frame(self.work, bg=WHITE)
        form.pack(anchor="w")

        def row(parent, label, r):
            tk.Label(parent, text=label, bg=WHITE, font=FONT).grid(row=r, column=0, sticky="w", pady=4)
            e = tk.Entry(parent, font=FONT, width=30)
            e.grid(row=r, column=1, padx=8, pady=4)
            return e

        e_date = row(form, "Дата * (ГГГГ-ММ-ДД)", 0)
        tk.Label(form, text="Пара", bg=WHITE, font=FONT).grid(row=1, column=0, sticky="w", pady=4)
        e_lesson = ttk.Combobox(form, values=[str(i) for i in range(1, 8)],
                                state="readonly", width=28)
        e_lesson.grid(row=1, column=1, padx=8, pady=4)
        e_aud = row(form, "Аудитория (ID) *", 2)

        if self.role == "Преподаватель":
            tk.Label(form, text="Преподаватель", bg=WHITE, font=FONT).grid(row=3, column=0, sticky="w", pady=4)
            tk.Label(form, text=f"{self.fio} (ID {self.user_id})", bg=WHITE,
                     font=FONT_B).grid(row=3, column=1, sticky="w", padx=8, pady=4)
            e_user = None
        else:
            e_user = row(form, "Преподаватель (ID) *", 3)

        e_purpose = row(form, "Цель *", 4)

        status = tk.Label(self.work, text="", bg=WHITE, font=FONT)
        status.pack(anchor="w", pady=8)

        def get_user_id():
            if e_user is not None:
                return int(e_user.get())
            return self.user_id

        def do_check():
            try:
                free, reason = check_availability(
                    int(e_aud.get()), e_date.get().strip(), int(e_lesson.get()))
            except ValueError:
                messagebox.showerror("Ошибка", "Проверьте числовые поля")
                return
            status.configure(text=("✓ " if free else "✗ ") + reason,
                             fg=GREEN if free else RED)

        def do_save():
            try:
                data = {
                    "user_id": get_user_id(),
                    "auditorium_id": int(e_aud.get()),
                    "date": e_date.get().strip(),
                    "lesson": int(e_lesson.get()),
                    "purpose": e_purpose.get().strip(),
                }
            except ValueError:
                messagebox.showerror("Ошибка", "Проверьте числовые поля")
                return
            errors = validate_booking(data)
            if errors:
                messagebox.showerror("Ошибки", "\n".join(errors))
                return
            try:
                new_id = create_booking(data)
                messagebox.showinfo("Готово", f"Бронь создана, ID = {new_id}")
                self.show_section("Журнал броней")
            except Exception as e:
                messagebox.showerror("Ошибка сохранения", str(e))

        btns = tk.Frame(self.work, bg=WHITE)
        btns.pack(anchor="w", pady=10)
        tk.Button(btns, text="Проверить занятость", font=FONT, command=do_check
                  ).pack(side="left", padx=(0, 10))
        tk.Button(btns, text="Сохранить", bg=GREEN, fg=WHITE, font=FONT_B,
                  relief="flat", command=do_save).pack(side="left", padx=5)
        tk.Button(btns, text="Отмена", font=FONT,
                  command=lambda: self.show_section("Бронирование")).pack(side="left", padx=5)

    def _section_journal(self):
        cols = ("ID", "Преподаватель", "Аудитория", "Дата", "Пара", "Цель", "Статус")
        tree = ttk.Treeview(self.work, columns=cols, show="headings", height=18)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=110, anchor="center")
        tree.column("Преподаватель", width=200)
        tree.column("Цель", width=160)
        tree.pack(fill="both", expand=True)

        self.journal_tree = tree
        self._load_journal_data()

        btns = tk.Frame(self.work, bg=WHITE)
        btns.pack(anchor="w", pady=8)

        def do_delete():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Внимание", "Выберите строку")
                return
            bid = tree.item(sel[0])["values"][0]
            if messagebox.askyesno("Удаление", f"Удалить бронь #{bid}?"):
                delete_booking(bid)
                self._load_journal_data()

        tk.Button(btns, text="Обновить", font=FONT, command=self._load_journal_data).pack(side="left", padx=5)
        tk.Button(btns, text="Удалить", bg=RED, fg=WHITE, font=FONT,
                  relief="flat", command=do_delete).pack(side="left", padx=5)

    def _load_journal_data(self):
        """Загружает (или перезагружает) данные в таблицу журнала."""
        if not hasattr(self, 'journal_tree') or not self.journal_tree.winfo_exists():
            return
        tree = self.journal_tree
        # Очищаем
        for i in tree.get_children():
            tree.delete(i)
        # Загружаем заново из БД
        try:
            rows = get_all_bookings()
            for row in rows:
                tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Ошибка чтения", str(e))
        tree.update_idletasks()

    def _section_auditoriums(self):
        cols = ("ID", "Номер", "Корпус", "Этаж", "Тип", "Статус", "Вместимость")
        tree = ttk.Treeview(self.work, columns=cols, show="headings", height=18)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=120, anchor="center")
        tree.pack(fill="both", expand=True)
        for row in get_all_auditoriums():
            tree.insert("", "end", values=row)

    def _section_repairs(self):
        cols = ("ID", "Ауд.ID", "Аудитория", "Неисправность", "Дата", "Статус", "Исполнитель")
        tree = ttk.Treeview(self.work, columns=cols, show="headings", height=18)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=130, anchor="center")
        tree.column("Неисправность", width=200)
        tree.pack(fill="both", expand=True)
        for row in get_all_repairs():
            tree.insert("", "end", values=row)

    def _section_reports(self):
        tk.Label(self.work, text="Отчёт «Загруженность аудиторий»",
                 bg=WHITE, font=FONT_B).pack(anchor="w")
        cols = ("Аудитория", "Кол-во броней")
        tree = ttk.Treeview(self.work, columns=cols, show="headings", height=15)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=180, anchor="center")
        tree.pack(fill="both", expand=True, pady=10)

        counts = {}
        for r in get_all_bookings():
            key = r[2]  # номер аудитории
            counts[key] = counts.get(key, 0) + 1
        for aud, cnt in sorted(counts.items(), key=lambda x: -x[1]):
            tree.insert("", "end", values=(aud, cnt))

    def _section_users(self):
        cols = ("ID", "ФИО", "Логин", "Роль")
        tree = ttk.Treeview(self.work, columns=cols, show="headings", height=18)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=150, anchor="center")
        tree.pack(fill="both", expand=True)
        for row in get_all_users():
            tree.insert("", "end", values=row)


def start_app():
    LoginWindow().mainloop()
