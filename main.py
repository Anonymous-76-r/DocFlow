"""Учебная система регистрации входящих и исходящих документов."""
import sqlite3
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

DB = Path(__file__).with_name('docflow.db')


def init_db(db):
    db.execute('''CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY, number TEXT NOT NULL UNIQUE,
        title TEXT NOT NULL, direction TEXT NOT NULL,
        registered TEXT NOT NULL, status TEXT NOT NULL)''')
    db.commit()


def register(db, number, title, direction):
    if not number.strip() or not title.strip():
        raise ValueError('Укажите номер и название документа.')
    db.execute('INSERT INTO documents(number,title,direction,registered,status) '
               'VALUES (?,?,?,?,?)', (number.strip(), title.strip(), direction,
                                       date.today().isoformat(), 'Новый'))
    db.commit()


def search(db, query=''):
    term = f'%{query.strip()}%'
    return db.execute('SELECT * FROM documents WHERE number LIKE ? OR title LIKE ? '
                      'ORDER BY id DESC', (term, term)).fetchall()


def change_status(db, doc_id, status):
    db.execute('UPDATE documents SET status=? WHERE id=?', (status, doc_id))
    db.commit()


def main():
    db = sqlite3.connect(DB)
    init_db(db)
    root = tk.Tk()
    root.title('DocFlow — регистрация документов')
    root.geometry('950x480')
    root.minsize(720, 400)
    frame = ttk.Frame(root, padding=16)
    frame.pack(fill='both', expand=True)
    ttk.Label(frame, text='Журнал регистрации документов',
              font=('Segoe UI', 17, 'bold')).pack(anchor='w', pady=(0, 12))
    form = ttk.Frame(frame)
    form.pack(fill='x', pady=(0, 10))
    number, title, direction = tk.StringVar(), tk.StringVar(), tk.StringVar(value='Входящий')
    for i, (label, var, width) in enumerate([('Номер', number, 15), ('Название', title, 35)]):
        ttk.Label(form, text=label).grid(row=0, column=i, sticky='w')
        ttk.Entry(form, textvariable=var, width=width).grid(row=1, column=i, padx=(0, 8))
    ttk.Label(form, text='Вид').grid(row=0, column=2, sticky='w')
    ttk.Combobox(form, textvariable=direction, values=['Входящий', 'Исходящий'],
                 state='readonly', width=15).grid(row=1, column=2, padx=(0, 8))
    query = tk.StringVar()
    filters = ttk.Frame(frame)
    filters.pack(fill='x', pady=8)
    ttk.Label(filters, text='Поиск:').pack(side='left')
    ttk.Entry(filters, textvariable=query, width=32).pack(side='left', padx=8)
    cols = ('id', 'number', 'title', 'direction', 'registered', 'status')
    tree = ttk.Treeview(frame, columns=cols, displaycolumns=cols[1:], show='headings')
    for col, label, width in zip(cols[1:], ['Номер', 'Название', 'Вид', 'Дата', 'Статус'],
                                 [110, 320, 120, 110, 120]):
        tree.heading(col, text=label)
        tree.column(col, width=width)
    tree.pack(fill='both', expand=True)
    def refresh(*_):
        tree.delete(*tree.get_children())
        for row in search(db, query.get()):
            tree.insert('', 'end', iid=str(row[0]), values=row)
    def add():
        try:
            register(db, number.get(), title.get(), direction.get())
        except (ValueError, sqlite3.IntegrityError) as exc:
            messagebox.showwarning('Проверка', 'Номер уже существует.' if isinstance(exc, sqlite3.IntegrityError) else str(exc))
        else:
            number.set(''); title.set(''); refresh()
    def update():
        if tree.selection():
            change_status(db, int(tree.selection()[0]), status.get()); refresh()
        else:
            messagebox.showinfo('Документ', 'Выберите строку в журнале.')
    ttk.Button(form, text='Зарегистрировать', command=add).grid(row=1, column=3)
    bottom = ttk.Frame(frame)
    bottom.pack(fill='x', pady=(12, 0))
    status = tk.StringVar(value='В работе')
    ttk.Combobox(bottom, textvariable=status, values=['Новый', 'В работе', 'Исполнен'], state='readonly').pack(side='left')
    ttk.Button(bottom, text='Изменить статус', command=update).pack(side='left', padx=8)
    query.trace_add('write', refresh)
    refresh()
    root.protocol('WM_DELETE_WINDOW', lambda: (db.close(), root.destroy()))
    root.mainloop()


if __name__ == '__main__':
    main()
