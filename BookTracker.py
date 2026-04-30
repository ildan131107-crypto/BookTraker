import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os

class BookTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker")
        self.root.geometry("1000x600")
        self.root.resizable(False, False)

        # Список для хранения книг (в памяти)
        self.books = []
        # Список для хранения отображаемых книг (с учетом фильтров)
        self.displayed_books = []

        # --- Создание виджетов ---
        self.create_widgets()

    def create_widgets(self):
        # --- Фрейм для ввода данных ---
        input_frame = ttk.LabelFrame(self.root, text="Добавить книгу", padding=(10, 5))
        input_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        # Название
        ttk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w", pady=2)
        self.title_entry = ttk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, columnspan=2, pady=2)

        # Автор
        ttk.Label(input_frame, text="Автор:").grid(row=1, column=0, sticky="w", pady=2)
        self.author_entry = ttk.Entry(input_frame, width=30)
        self.author_entry.grid(row=1, column=1, columnspan=2, pady=2)

        # Жанр
        ttk.Label(input_frame, text="Жанр:").grid(row=2, column=0, sticky="w", pady=2)
        self.genre_var = tk.StringVar()
        self.genre_combobox = ttk.Combobox(input_frame, textvariable=self.genre_var, 
                                           values=["Роман", "Фэнтези", "Детектив", "Фантастика", "Наука", "Другое"], 
                                           state="readonly", width=27)
        self.genre_combobox.grid(row=2, column=1, columnspan=2, pady=2)

        # Страницы
        ttk.Label(input_frame, text="Страниц:").grid(row=3, column=0, sticky="w", pady=2)
        self.pages_entry = ttk.Entry(input_frame, width=10)
        self.pages_entry.grid(row=3, column=1, sticky="w", pady=2)

        # Кнопка добавления
        ttk.Button(input_frame, text="Добавить книгу", command=self.add_book).grid(row=3, column=2, padx=5)

        # --- Фрейм для фильтров ---
        filter_frame = ttk.LabelFrame(self.root, text="Фильтры", padding=(10, 5))
        filter_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")

        # Фильтр по жанру
        ttk.Label(filter_frame, text="Жанр:").grid(row=0, column=0, sticky="w")
        self.filter_genre_var = tk.StringVar()
        self.filter_genre_combobox = ttk.Combobox(filter_frame, textvariable=self.filter_genre_var,
                                                  values=["Все"] + ["Роман", "Фэнтези", "Детектив", "Фантастика", "Наука", "Другое"],
                                                  state="readonly", width=15)
        self.filter_genre_combobox.current(0)  # Выбрать "Все" по умолчанию
        self.filter_genre_combobox.grid(row=0, column=1, padx=5)

        # Фильтр по страницам
        ttk.Label(filter_frame, text="Страниц >").grid(row=0, column=2, sticky="w")
        self.filter_pages_var = tk.StringVar()
        self.filter_pages_combobox = ttk.Combobox(filter_frame, textvariable=self.filter_pages_var,
                                                  values=["Все", "200", "300", "500"], state="readonly", width=8)
        self.filter_pages_combobox.current(0)  # Выбрать "Все" по умолчанию
        self.filter_pages_combobox.grid(row=0, column=3, padx=5)

        # Кнопки применения и сброса фильтра
        ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(row=0, column=4, padx=5)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filter).grid(row=0, column=5)

        # --- Фрейм для списка книг и управления ---
        list_frame = ttk.Frame(self.root)
        list_frame.grid(row=1, column=1, rowspan=2, padx=10, sticky="nsew")

        # Список книг (Listbox)
        self.books_listbox = tk.Listbox(list_frame, height=18, width=55, selectmode="single")
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.books_listbox.yview)
        
        self.books_listbox.config(yscrollcommand=scrollbar.set)
        
        self.books_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопки управления списком
        btn_frame = ttk.Frame(self.root)
        btn_frame.grid(row=2, column=0, padx=(10), pady=(5), sticky="ew")

        ttk.Button(btn_frame, text="Удалить выбранную", command=self.delete_selected_book).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Очистить всё", command=self.clear_all_books).pack(side="left", padx=5)

        # --- Меню (Файл) ---
        menubar = tk.Menu(self.root)
        
        filemenu = tk.Menu(menubar, tearoff=0)
        
        filemenu.add_command(label="Сохранить в JSON...", command=self.save_to_json)
        filemenu.add_command(label="Загрузить из JSON...", command=self.load_from_json)
        
        menubar.add_cascade(label="Файл", menu=filemenu)
        
        self.root.config(menu=menubar)

    def add_book(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        genre = self.genre_var.get()
        
        try:
            pages = int(self.pages_entry.get().strip())
            if pages <= 0:
                raise ValueError("Страниц должно быть больше 0")
            if not title or not author or not genre:
                raise ValueError("Все поля должны быть заполнены")
                
            book = {"title": title, "author": author, "genre": genre, "pages": pages}
            self.books.append(book)
            self.update_displayed_books()
            
            # Очистка полей после добавления
            self.title_entry.delete(0, 'end')
            self.author_entry.delete(0, 'end')
            self.genre_combobox.set('')
            self.pages_entry.delete(0, 'end')
            
            messagebox.showinfo("Успех!", "Книга добавлена.")
            
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e))
    
    def update_displayed_books(self):
         """Обновляет Listbox на основе текущих фильтров и полного списка книг."""
         self.books_listbox.delete(0, 'end')
         filtered_books = []
         
         for book in self.books:
             add_book = True

             # Фильтр по жанру
             filter_genre = self.filter_genre_var.get()
             if filter_genre != "Все" and book['genre'] != filter_genre:
                 add_book = False

             # Фильтр по страницам
             filter_pages_str = self.filter_pages_var.get()
             if filter_pages_str != "Все":
                 try:
                     filter_pages = int(filter_pages_str)
                     if book['pages'] <= filter_pages:
                         add_book = False
                 except ValueError:
                     pass

             if add_book:
                 filtered_books.append(book)
                 display_text = f"{book['title']} | {book['author']} | {book['genre']} | {book['pages']} стр."
                 self.books_listbox.insert('end', display_text)
         
         self.displayed_books = filtered_books

    def apply_filter(self):
         """Применяет текущие настройки фильтров."""
         self.update_displayed_books()
    
    def reset_filter(self):
         """Сбрасывает фильтры к значениям по умолчанию и обновляет список."""
         self.filter_genre_combobox.current(0)  # Все жанры
         self.filter_pages_combobox.current(0)  # Все страницы
         self.update_displayed_books()
    
    def delete_selected_book(self):
         """Удаляет выбранную книгу из основного списка."""
         selected_index = self.books_listbox.curselection()
         
         if not selected_index:
             messagebox.showwarning("Нет выбора", "Пожалуйста, выберите книгу для удаления.")
             return

         selected_displayed_index = selected_index[0]
         
         if selected_displayed_index < len(self.displayed_books):
             book_to_delete_title = self.displayed_books[selected_displayed_index]['title']
             
             for i in range(len(self.books)-1, -1, -1):
                 if (self.books[i]['title'] == book_to_delete_title and 
                     self.books[i]['author'] == self.displayed_books[selected_displayed_index]['author'] and 
                     self.books[i]['genre'] == self.displayed_books[selected_displayed_index]['genre'] and 
                     self.books[i]['pages'] == self.displayed_books[selected_displayed_index]['pages']):
                     del self.books[i]
                     break

             messagebox.showinfo("Успех!", "Книга удалена.")
             self.update_displayed_books()
    
    def clear_all_books(self):
         """Очищает весь список книг после подтверждения."""
         if messagebox.askyesno("Подтвердите действие", "Вы уверены? Весь список будет очищен!"):
             self.books.clear()
             self.update_displayed_books()
    
    def save_to_json(self):
         """Сохраняет список книг в файл JSON."""
         if not self.books:
             messagebox.showinfo("Пустой список", "Нет книг для сохранения.")
             return

         file_path = filedialog.asksaveasfilename(defaultextension=".json",
                                                 filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                                                 title="Сохранить список книг как...")
         
         if file_path:
             try:
                 with open(file_path, 'w', encoding='utf-8') as f:
                     json.dump(self.books, f, ensure_ascii=False, indent=4)
                 messagebox.showinfo("Успех!", f"Данные сохранены в {os.path.basename(file_path)}")
             except Exception as e:
                 messagebox.showerror("Ошибка сохранения", str(e))
    
    def load_from_json(self):
         """Загружает список книг из файла JSON."""
         file_path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                                               title="Загрузить список книг из...")
         
         if file_path:
             try:
                 with open(file_path, 'r', encoding='utf-8') as f:
                     loaded_data = json.load(f)
                 
                 # Проверка структуры данных (простая валидация)
                 if isinstance(loaded_data, list) and all(isinstance(bk, dict) for bk in loaded_data):
                     self.books.clear()
                     for bk in loaded_data:
                         if ('title' in bk and 'author' in bk and 'genre' in bk and 'pages' in bk and 
                             isinstance(bk['pages'], int) and bk['pages'] > 0):
                             self.books.append(bk)
                     
                     messagebox.showinfo("Успех!", f"Данные загружены из {os.path.basename(file_path)}")
                     self.reset_filter()  # Сброс фильтров и обновление списка после загрузки
                 else:
                     raise ValueError("Неверный формат данных в файле.")
                     
             except json.JSONDecodeError:
                 messagebox.showerror("Ошибка загрузки", "Файл не является корректным JSON.")
             except Exception as e:
                 messagebox.showerror("Ошибка загрузки", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = BookTrackerApp(root)
    root.mainloop()
