import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import mysql.connector
from mysql.connector import Error
from datetime import datetime


class LibrarySystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Информационная система Библиотека")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')

        # Подключение к БД
        self.connection = None
        self.connect_to_db()

        # Создание интерфейса
        self.create_widgets()
        self.load_data()

    def connect_to_db(self):
        """Подключение к базе данных"""
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                database='library_db',
                user='root',
                password='your_password'  # Замените на ваш пароль
            )
            if self.connection.is_connected():
                print("Успешно подключено к базе данных")
        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось подключиться к БД: {e}")

    def create_widgets(self):
        """Создание элементов интерфейса"""

        # Верхняя панель с кнопками
        top_frame = tk.Frame(self.root, bg='#2c3e50', height=50)
        top_frame.pack(fill='x')

        # Заголовок
        title_label = tk.Label(top_frame, text="БИБЛИОТЕКА",
                               font=('Arial', 16, 'bold'),
                               bg='#2c3e50', fg='white')
        title_label.pack(side='left', padx=20, pady=10)

        # Кнопки
        btn_frame = tk.Frame(top_frame, bg='#2c3e50')
        btn_frame.pack(side='right', padx=20)

        tk.Button(btn_frame, text="О программе", command=self.about,
                  bg='#3498db', fg='white', font=('Arial', 10),
                  padx=15).pack(side='left', padx=5)

        tk.Button(btn_frame, text="Выход", command=self.exit_app,
                  bg='#e74c3c', fg='white', font=('Arial', 10),
                  padx=15).pack(side='left', padx=5)

        # Основная панель
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Панель добавления/редактирования
        self.create_input_panel(main_frame)

        # Панель фильтрации
        self.create_filter_panel(main_frame)

        # Таблица с книгами
        self.create_table(main_frame)

        # Панель кнопок управления
        self.create_control_buttons(main_frame)

    def create_input_panel(self, parent):
        """Панель для ввода данных"""
        input_frame = tk.LabelFrame(parent, text="Добавление/Редактирование книги",
                                    font=('Arial', 10, 'bold'),
                                    bg='#f0f0f0', padx=10, pady=10)
        input_frame.pack(fill='x', pady=(0, 10))

        # Поля ввода
        labels = ['Название:', 'Автор:', 'Год:', 'Жанр:', 'ISBN:', 'Страниц:', 'Издательство:']
        self.entries = {}

        for i, label in enumerate(labels):
            tk.Label(input_frame, text=label, bg='#f0f0f0',
                     font=('Arial', 9)).grid(row=i // 4, column=(i % 4) * 2, padx=5, pady=5, sticky='e')

            entry = tk.Entry(input_frame, width=20, font=('Arial', 9))
            entry.grid(row=i // 4, column=(i % 4) * 2 + 1, padx=5, pady=5)
            self.entries[label] = entry

        # Чекбокс "Доступна"
        tk.Label(input_frame, text="Доступна:", bg='#f0f0f0',
                 font=('Arial', 9)).grid(row=1, column=6, padx=5, pady=5, sticky='e')
        self.available_var = tk.BooleanVar(value=True)
        tk.Checkbutton(input_frame, text="Да", variable=self.available_var,
                       bg='#f0f0f0').grid(row=1, column=7, padx=5, pady=5, sticky='w')

    def create_filter_panel(self, parent):
        """Панель фильтрации"""
        filter_frame = tk.LabelFrame(parent, text="Фильтрация",
                                     font=('Arial', 10, 'bold'),
                                     bg='#f0f0f0', padx=10, pady=10)
        filter_frame.pack(fill='x', pady=(0, 10))

        # Поля для фильтрации
        tk.Label(filter_frame, text="Автор:", bg='#f0f0f0').grid(row=0, column=0, padx=5, pady=5)
        self.filter_author = tk.Entry(filter_frame, width=20)
        self.filter_author.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(filter_frame, text="Жанр:", bg='#f0f0f0').grid(row=0, column=2, padx=5, pady=5)
        self.filter_genre = tk.Entry(filter_frame, width=20)
        self.filter_genre.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(filter_frame, text="Год:", bg='#f0f0f0').grid(row=0, column=4, padx=5, pady=5)
        self.filter_year = tk.Entry(filter_frame, width=10)
        self.filter_year.grid(row=0, column=5, padx=5, pady=5)

        tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter,
                  bg='#27ae60', fg='white', padx=15).grid(row=0, column=6, padx=10)

        tk.Button(filter_frame, text="Сбросить", command=self.reset_filter,
                  bg='#95a5a6', fg='white', padx=15).grid(row=0, column=7, padx=5)

    def create_table(self, parent):
        """Создание таблицы для отображения книг"""
        table_frame = tk.Frame(parent, bg='#f0f0f0')
        table_frame.pack(fill='both', expand=True, pady=(0, 10))

        # Скроллы
        scroll_y = tk.Scrollbar(table_frame)
        scroll_y.pack(side='right', fill='y')

        scroll_x = tk.Scrollbar(table_frame, orient='horizontal')
        scroll_x.pack(side='bottom', fill='x')

        # Таблица
        columns = ('ID', 'Название', 'Автор', 'Год', 'Жанр', 'ISBN', 'Доступна', 'Страниц', 'Издательство')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings',
                                 yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        # Настройка колонок
        column_widths = [50, 250, 150, 80, 120, 150, 80, 80, 150]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)

        self.tree.pack(fill='both', expand=True)

        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        # Привязка события выбора строки
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def create_control_buttons(self, parent):
        """Панель кнопок управления"""
        control_frame = tk.Frame(parent, bg='#f0f0f0')
        control_frame.pack(fill='x')

        tk.Button(control_frame, text="Добавить книгу", command=self.add_book,
                  bg='#2ecc71', fg='white', font=('Arial', 10, 'bold'),
                  padx=20, pady=5).pack(side='left', padx=5)

        tk.Button(control_frame, text="Редактировать", command=self.edit_book,
                  bg='#f39c12', fg='white', font=('Arial', 10, 'bold'),
                  padx=20, pady=5).pack(side='left', padx=5)

        tk.Button(control_frame, text="Удалить", command=self.delete_book,
                  bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'),
                  padx=20, pady=5).pack(side='left', padx=5)

        tk.Button(control_frame, text="Очистить форму", command=self.clear_form,
                  bg='#95a5a6', fg='white', font=('Arial', 10),
                  padx=20, pady=5).pack(side='left', padx=5)

    def load_data(self):
        """Загрузка данных из БД"""
        if not self.connection:
            return

        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM books ORDER BY id")

            # Очистка таблицы
            for row in self.tree.get_children():
                self.tree.delete(row)

            # Заполнение данными
            for row in cursor.fetchall():
                available = "Да" if row[5] else "Нет"
                self.tree.insert('', 'end', values=(row[0], row[1], row[2], row[3],
                                                    row[4], row[6], available, row[7], row[8]))

            cursor.close()
        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")

    def add_book(self):
        """Добавление новой книги"""
        try:
            cursor = self.connection.cursor()

            # Получение данных из полей
            query = """INSERT INTO books (title, author, year_published, genre, isbn, 
                      available, pages, publisher) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""

            data = (
                self.entries['Название:'].get(),
                self.entries['Автор:'].get(),
                self.entries['Год:'].get() or None,
                self.entries['Жанр:'].get(),
                self.entries['ISBN:'].get(),
                self.available_var.get(),
                self.entries['Страниц:'].get() or None,
                self.entries['Издательство:'].get()
            )

            cursor.execute(query, data)
            self.connection.commit()

            messagebox.showinfo("Успех", "Книга успешно добавлена")
            self.load_data()
            self.clear_form()

        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить книгу: {e}")

    def edit_book(self):
        """Редактирование выбранной книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите книгу для редактирования")
            return

        try:
            cursor = self.connection.cursor()
            book_id = self.tree.item(selected[0])['values'][0]

            query = """UPDATE books SET title=%s, author=%s, year_published=%s, 
                      genre=%s, isbn=%s, available=%s, pages=%s, publisher=%s WHERE id=%s"""

            data = (
                self.entries['Название:'].get(),
                self.entries['Автор:'].get(),
                self.entries['Год:'].get() or None,
                self.entries['Жанр:'].get(),
                self.entries['ISBN:'].get(),
                self.available_var.get(),
                self.entries['Страниц:'].get() or None,
                self.entries['Издательство:'].get(),
                book_id
            )

            cursor.execute(query, data)
            self.connection.commit()

            messagebox.showinfo("Успех", "Книга успешно обновлена")
            self.load_data()
            self.clear_form()

        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить книгу: {e}")

    def delete_book(self):
        """Удаление выбранной книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите книгу для удаления")
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту книгу?"):
            try:
                cursor = self.connection.cursor()
                book_id = self.tree.item(selected[0])['values'][0]

                cursor.execute("DELETE FROM books WHERE id=%s", (book_id,))
                self.connection.commit()

                messagebox.showinfo("Успех", "Книга успешно удалена")
                self.load_data()
                self.clear_form()

            except Error as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить книгу: {e}")

    def apply_filter(self):
        """Применение фильтрации"""
        try:
            cursor = self.connection.cursor()

            query = "SELECT * FROM books WHERE 1=1"
            params = []

            if self.filter_author.get():
                query += " AND author LIKE %s"
                params.append(f"%{self.filter_author.get()}%")

            if self.filter_genre.get():
                query += " AND genre LIKE %s"
                params.append(f"%{self.filter_genre.get()}%")

            if self.filter_year.get():
                query += " AND year_published = %s"
                params.append(self.filter_year.get())

            query += " ORDER BY id"

            cursor.execute(query, params)

            # Очистка и заполнение таблицы
            for row in self.tree.get_children():
                self.tree.delete(row)

            for row in cursor.fetchall():
                available = "Да" if row[5] else "Нет"
                self.tree.insert('', 'end', values=(row[0], row[1], row[2], row[3],
                                                    row[4], row[6], available, row[7], row[8]))

            cursor.close()

        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось применить фильтр: {e}")

    def reset_filter(self):
        """Сброс фильтров"""
        self.filter_author.delete(0, 'end')
        self.filter_genre.delete(0, 'end')
        self.filter_year.delete(0, 'end')
        self.load_data()

    def on_select(self, event):
        """Обработка выбора строки в таблице"""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']

            self.clear_form()

            # Заполнение полей данными выбранной книги
            self.entries['Название:'].insert(0, values[1])
            self.entries['Автор:'].insert(0, values[2])
            self.entries['Год:'].insert(0, values[3] if values[3] else '')
            self.entries['Жанр:'].insert(0, values[4])
            self.entries['ISBN:'].insert(0, values[5])
            self.available_var.set(values[6] == "Да")
            self.entries['Страниц:'].insert(0, values[7] if values[7] else '')
            self.entries['Издательство:'].insert(0, values[8])

    def clear_form(self):
        """Очистка полей ввода"""
        for entry in self.entries.values():
            entry.delete(0, 'end')
        self.available_var.set(True)

    def about(self):
        """Информация о программе"""
        about_text = """Информационная система "Библиотека"

Версия: 1.0
Разработано для управления библиотечным фондом

Функции:
• Добавление новых книг
• Редактирование информации
• Удаление записей
• Фильтрация по автору, жанру, году

База данных: MySQL
Язык программирования: Python
Библиотеки: tkinter, mysql-connector

© 2024"""

        messagebox.showinfo("О программе", about_text)

    def exit_app(self):
        """Выход из программы"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
        self.root.quit()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = LibrarySystem(root)
    root.protocol("WM_DELETE_WINDOW", app.exit_app)
    root.mainloop()


if __name__ == "__main__":
    main()import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import mysql.connector
from mysql.connector import Error
from datetime import datetime

class LibrarySystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Информационная система Библиотека")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')

        # Подключение к БД
        self.connection = None
        self.connect_to_db()

        # Создание интерфейса
        self.create_widgets()
        self.load_data()

    def connect_to_db(self):
        """Подключение к базе данных"""
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                database='library_db',
                user='root',
                password='your_password'  # Замените на ваш пароль
            )
            if self.connection.is_connected():
                print("Успешно подключено к базе данных")
        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось подключиться к БД: {e}")

    def create_widgets(self):
        """Создание элементов интерфейса"""

        # Верхняя панель с кнопками
        top_frame = tk.Frame(self.root, bg='#2c3e50', height=50)
        top_frame.pack(fill='x')

        # Заголовок
        title_label = tk.Label(top_frame, text="БИБЛИОТЕКА",
                              font=('Arial', 16, 'bold'),
                              bg='#2c3e50', fg='white')
        title_label.pack(side='left', padx=20, pady=10)

        # Кнопки
        btn_frame = tk.Frame(top_frame, bg='#2c3e50')
        btn_frame.pack(side='right', padx=20)

        tk.Button(btn_frame, text="О программе", command=self.about,
                 bg='#3498db', fg='white', font=('Arial', 10),
                 padx=15).pack(side='left', padx=5)

        tk.Button(btn_frame, text="Выход", command=self.exit_app,
                 bg='#e74c3c', fg='white', font=('Arial', 10),
                 padx=15).pack(side='left', padx=5)

        # Основная панель
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Панель добавления/редактирования
        self.create_input_panel(main_frame)

        # Панель фильтрации
        self.create_filter_panel(main_frame)

        # Таблица с книгами
        self.create_table(main_frame)

        # Панель кнопок управления
        self.create_control_buttons(main_frame)

    def create_input_panel(self, parent):
        """Панель для ввода данных"""
        input_frame = tk.LabelFrame(parent, text="Добавление/Редактирование книги",
                                   font=('Arial', 10, 'bold'),
                                   bg='#f0f0f0', padx=10, pady=10)
        input_frame.pack(fill='x', pady=(0, 10))

        # Поля ввода
        labels = ['Название:', 'Автор:', 'Год:', 'Жанр:', 'ISBN:', 'Страниц:', 'Издательство:']
        self.entries = {}

        for i, label in enumerate(labels):
            tk.Label(input_frame, text=label, bg='#f0f0f0',
                    font=('Arial', 9)).grid(row=i//4, column=(i%4)*2, padx=5, pady=5, sticky='e')

            entry = tk.Entry(input_frame, width=20, font=('Arial', 9))
            entry.grid(row=i//4, column=(i%4)*2+1, padx=5, pady=5)
            self.entries[label] = entry

        # Чекбокс "Доступна"
        tk.Label(input_frame, text="Доступна:", bg='#f0f0f0',
                font=('Arial', 9)).grid(row=1, column=6, padx=5, pady=5, sticky='e')
        self.available_var = tk.BooleanVar(value=True)
        tk.Checkbutton(input_frame, text="Да", variable=self.available_var,
                      bg='#f0f0f0').grid(row=1, column=7, padx=5, pady=5, sticky='w')

    def create_filter_panel(self, parent):
        """Панель фильтрации"""
        filter_frame = tk.LabelFrame(parent, text="Фильтрация",
                                    font=('Arial', 10, 'bold'),
                                    bg='#f0f0f0', padx=10, pady=10)
        filter_frame.pack(fill='x', pady=(0, 10))

        # Поля для фильтрации
        tk.Label(filter_frame, text="Автор:", bg='#f0f0f0').grid(row=0, column=0, padx=5, pady=5)
        self.filter_author = tk.Entry(filter_frame, width=20)
        self.filter_author.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(filter_frame, text="Жанр:", bg='#f0f0f0').grid(row=0, column=2, padx=5, pady=5)
        self.filter_genre = tk.Entry(filter_frame, width=20)
        self.filter_genre.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(filter_frame, text="Год:", bg='#f0f0f0').grid(row=0, column=4, padx=5, pady=5)
        self.filter_year = tk.Entry(filter_frame, width=10)
        self.filter_year.grid(row=0, column=5, padx=5, pady=5)

        tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter,
                 bg='#27ae60', fg='white', padx=15).grid(row=0, column=6, padx=10)

        tk.Button(filter_frame, text="Сбросить", command=self.reset_filter,
                 bg='#95a5a6', fg='white', padx=15).grid(row=0, column=7, padx=5)

    def create_table(self, parent):
        """Создание таблицы для отображения книг"""
        table_frame = tk.Frame(parent, bg='#f0f0f0')
        table_frame.pack(fill='both', expand=True, pady=(0, 10))

        # Скроллы
        scroll_y = tk.Scrollbar(table_frame)
        scroll_y.pack(side='right', fill='y')

        scroll_x = tk.Scrollbar(table_frame, orient='horizontal')
        scroll_x.pack(side='bottom', fill='x')

        # Таблица
        columns = ('ID', 'Название', 'Автор', 'Год', 'Жанр', 'ISBN', 'Доступна', 'Страниц', 'Издательство')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings',
                                yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        # Настройка колонок
        column_widths = [50, 250, 150, 80, 120, 150, 80, 80, 150]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)

        self.tree.pack(fill='both', expand=True)

        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        # Привязка события выбора строки
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def create_control_buttons(self, parent):
        """Панель кнопок управления"""
        control_frame = tk.Frame(parent, bg='#f0f0f0')
        control_frame.pack(fill='x')

        tk.Button(control_frame, text="Добавить книгу", command=self.add_book,
                 bg='#2ecc71', fg='white', font=('Arial', 10, 'bold'),
                 padx=20, pady=5).pack(side='left', padx=5)

        tk.Button(control_frame, text="Редактировать", command=self.edit_book,
                 bg='#f39c12', fg='white', font=('Arial', 10, 'bold'),
                 padx=20, pady=5).pack(side='left', padx=5)

        tk.Button(control_frame, text="Удалить", command=self.delete_book,
                 bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'),
                 padx=20, pady=5).pack(side='left', padx=5)

        tk.Button(control_frame, text="Очистить форму", command=self.clear_form,
                 bg='#95a5a6', fg='white', font=('Arial', 10),
                 padx=20, pady=5).pack(side='left', padx=5)

    def load_data(self):
        """Загрузка данных из БД"""
        if not self.connection:
            return

        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM books ORDER BY id")

            # Очистка таблицы
            for row in self.tree.get_children():
                self.tree.delete(row)

            # Заполнение данными
            for row in cursor.fetchall():
                available = "Да" if row[5] else "Нет"
                self.tree.insert('', 'end', values=(row[0], row[1], row[2], row[3],
                                                   row[4], row[6], available, row[7], row[8]))

            cursor.close()
        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")

    def add_book(self):
        """Добавление новой книги"""
        try:
            cursor = self.connection.cursor()

            # Получение данных из полей
            query = """INSERT INTO books (title, author, year_published, genre, isbn, 
                      available, pages, publisher) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""

            data = (
                self.entries['Название:'].get(),
                self.entries['Автор:'].get(),
                self.entries['Год:'].get() or None,
                self.entries['Жанр:'].get(),
                self.entries['ISBN:'].get(),
                self.available_var.get(),
                self.entries['Страниц:'].get() or None,
                self.entries['Издательство:'].get()
            )

            cursor.execute(query, data)
            self.connection.commit()

            messagebox.showinfo("Успех", "Книга успешно добавлена")
            self.load_data()
            self.clear_form()

        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить книгу: {e}")

    def edit_book(self):
        """Редактирование выбранной книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите книгу для редактирования")
            return

        try:
            cursor = self.connection.cursor()
            book_id = self.tree.item(selected[0])['values'][0]

            query = """UPDATE books SET title=%s, author=%s, year_published=%s, 
                      genre=%s, isbn=%s, available=%s, pages=%s, publisher=%s WHERE id=%s"""

            data = (
                self.entries['Название:'].get(),
                self.entries['Автор:'].get(),
                self.entries['Год:'].get() or None,
                self.entries['Жанр:'].get(),
                self.entries['ISBN:'].get(),
                self.available_var.get(),
                self.entries['Страниц:'].get() or None,
                self.entries['Издательство:'].get(),
                book_id
            )

            cursor.execute(query, data)
            self.connection.commit()

            messagebox.showinfo("Успех", "Книга успешно обновлена")
            self.load_data()
            self.clear_form()

        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить книгу: {e}")

    def delete_book(self):
        """Удаление выбранной книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите книгу для удаления")
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту книгу?"):
            try:
                cursor = self.connection.cursor()
                book_id = self.tree.item(selected[0])['values'][0]

                cursor.execute("DELETE FROM books WHERE id=%s", (book_id,))
                self.connection.commit()

                messagebox.showinfo("Успех", "Книга успешно удалена")
                self.load_data()
                self.clear_form()

            except Error as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить книгу: {e}")

    def apply_filter(self):
        """Применение фильтрации"""
        try:
            cursor = self.connection.cursor()

            query = "SELECT * FROM books WHERE 1=1"
            params = []

            if self.filter_author.get():
                query += " AND author LIKE %s"
                params.append(f"%{self.filter_author.get()}%")

            if self.filter_genre.get():
                query += " AND genre LIKE %s"
                params.append(f"%{self.filter_genre.get()}%")

            if self.filter_year.get():
                query += " AND year_published = %s"
                params.append(self.filter_year.get())

            query += " ORDER BY id"

            cursor.execute(query, params)

            # Очистка и заполнение таблицы
            for row in self.tree.get_children():
                self.tree.delete(row)

            for row in cursor.fetchall():
                available = "Да" if row[5] else "Нет"
                self.tree.insert('', 'end', values=(row[0], row[1], row[2], row[3],
                                                   row[4], row[6], available, row[7], row[8]))

            cursor.close()

        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось применить фильтр: {e}")

    def reset_filter(self):
        """Сброс фильтров"""
        self.filter_author.delete(0, 'end')
        self.filter_genre.delete(0, 'end')
        self.filter_year.delete(0, 'end')
        self.load_data()

    def on_select(self, event):
        """Обработка выбора строки в таблице"""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']

            self.clear_form()

            # Заполнение полей данными выбранной книги
            self.entries['Название:'].insert(0, values[1])
            self.entries['Автор:'].insert(0, values[2])
            self.entries['Год:'].insert(0, values[3] if values[3] else '')
            self.entries['Жанр:'].insert(0, values[4])
            self.entries['ISBN:'].insert(0, values[5])
            self.available_var.set(values[6] == "Да")
            self.entries['Страниц:'].insert(0, values[7] if values[7] else '')
            self.entries['Издательство:'].insert(0, values[8])

    def clear_form(self):
        """Очистка полей ввода"""
        for entry in self.entries.values():
            entry.delete(0, 'end')
        self.available_var.set(True)

    def about(self):
        """Информация о программе"""
        about_text = """Информационная система "Библиотека"
        
Версия: 1.0
Разработано для управления библиотечным фондом

Функции:
• Добавление новых книг
• Редактирование информации
• Удаление записей
• Фильтрация по автору, жанру, году

База данных: MySQL
Язык программирования: Python
Библиотеки: tkinter, mysql-connector

© 2024"""

        messagebox.showinfo("О программе", about_text)

    def exit_app(self):
        """Выход из программы"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
        self.root.quit()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = LibrarySystem(root)
    root.protocol("WM_DELETE_WINDOW", app.exit_app)
    root.mainloop()

if __name__ == "__main__":
    main()