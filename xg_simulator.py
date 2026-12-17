import tkinter as tk
from tkinter import filedialog, messagebox
import math
import random
import csv


def calc_xg(x, y):
    distance = math.hypot(x, y)
    angle = math.atan2(3.66 - x, y) - math.atan2(-3.66 - x, y)
    z = 0.5 - 0.12 * distance + 1.5 * angle
    return distance, math.degrees(angle), 1 / (1 + math.exp(-z))


def save_csv(path, shots):
    with open(path, 'w', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['shot', 'x', 'y', 'distance', 'angle', 'xg', 'goal'])
        for i, shot in enumerate(shots, 1):
            writer.writerow([i] + [round(v, 4) for v in shot])


def main():
    root = tk.Tk()
    root.title('xG simulator')
    root.configure(bg='#17242b')
    root.resizable(False, False)
    shots = []

    # 8 пикселей = 1 метр
    scale = 8
    left, top = 20, 40
    right, bottom = left + 68 * scale, top + int(52.5 * scale)
    center = (left + right) / 2

    tk.Label(root, text='xG simulator', font=('Arial', 24, 'bold'),
             bg='#17242b', fg='white').pack(anchor='w', padx=20, pady=(16, 0))
    tk.Label(root, text='нажми на любую точку поля, чтобы пробить по воротам',
             bg='#17242b', fg='#b8cbd1', font=('Arial', 11)).pack(anchor='w', padx=20)

    body = tk.Frame(root, bg='#17242b')
    body.pack(padx=16, pady=14)
    field = tk.Canvas(body, width=right + 20, height=bottom + 20,
                      bg='#101d23', highlightthickness=0)
    field.pack(side='left')

    # футбольное поле
    for i in range(7):
        y1 = top + i * (bottom - top) / 7
        y2 = top + (i + 1) * (bottom - top) / 7
        color = '#27764e' if i % 2 == 0 else '#246c47'
        field.create_rectangle(left, y1, right, y2, fill=color, outline='')

    field.create_rectangle(left, top, right, bottom, outline='white', width=2)
    for width, depth in [(40.32, 16.5), (18.32, 5.5)]:
        half = width * scale / 2
        field.create_rectangle(center - half, top, center + half,
                               top + depth * scale, outline='white', width=2)

    # ворота, точка пенальти и центральный круг
    field.create_rectangle(center - 3.66 * scale, top - 15,
                           center + 3.66 * scale, top, outline='white', width=3)
    p = top + 11 * scale
    field.create_oval(center - 3, p - 3, center + 3, p + 3, fill='white', outline='')
    r = 9.15 * scale
    field.create_arc(center - r, bottom - r, center + r, bottom + r,
                     start=0, extent=180, style=tk.ARC, outline='white', width=2)

    panel = tk.Frame(body, bg='#22343d', padx=18, pady=16, width=240)
    panel.pack(side='left', fill='y', padx=(14, 0))
    panel.pack_propagate(False)

    tk.Label(panel, text='статистика', bg='#22343d', fg='white',
             font=('Arial', 17, 'bold')).pack(anchor='w')
    stats = tk.Label(panel, bg='#22343d', fg='white', font=('Arial', 13),
                     justify='left', anchor='w')
    stats.pack(fill='x', pady=(12, 14))
    last = tk.Label(panel, text='пока нет ударов', bg='#304650', fg='white',
                    font=('Arial', 12), justify='left', anchor='w', padx=10, pady=10)
    last.pack(fill='x')
    tk.Label(panel, text='● гол', fg='#69ed91', bg='#22343d').pack(anchor='w', pady=(15, 0))
    tk.Label(panel, text='● нет гола', fg='#ff9292', bg='#22343d').pack(anchor='w')

    def update_stats():
        goals = sum(s[5] for s in shots)
        total_xg = sum(s[4] for s in shots)
        rate = goals / len(shots) * 100 if shots else 0
        stats.config(text=f'удары: {len(shots)}\nголы: {goals}\nxG: {total_xg:.2f}\nреализация: {rate:.0f}%')

    def shoot(event):
        if not (left <= event.x <= right and top < event.y <= bottom):
            return
        x = (event.x - center) / scale
        y = (event.y - top) / scale
        distance, angle, xg = calc_xg(x, y)
        goal = int(random.random() < xg)
        shots.append([x, y, distance, angle, xg, goal])

        color = '#69ed91' if goal else '#ff9292'
        field.create_oval(event.x - 6, event.y - 6, event.x + 6, event.y + 6,
                          fill=color, outline='#101d23', width=1, tags='shot')
        result = 'гол!' if goal else 'нет гола'
        last.config(text=f'{result}\nшанс: {xg:.1%}\nдистанция: {distance:.1f} м\nугол: {angle:.1f}°')
        update_stats()

    def reset():
        shots.clear()
        field.delete('shot')
        last.config(text='пока нет ударов')
        update_stats()

    def save():
        if not shots:
            messagebox.showinfo('экспорт', 'сначала сделай хотя бы один удар')
            return
        path = filedialog.asksaveasfilename(defaultextension='.csv',
                                            filetypes=[('CSV', '*.csv')],
                                            initialfile='shots.csv')
        if path:
            try:
                save_csv(path, shots)
                messagebox.showinfo('экспорт', 'результаты сохранены')
            except OSError:
                messagebox.showerror('ошибка', 'не получилось сохранить файл')

    tk.Button(panel, text='сохранить CSV', command=save, bg='#69ed91', fg='#17242b',
              relief='flat', font=('Arial', 11, 'bold'), pady=7, cursor='hand2').pack(side='bottom', fill='x')
    tk.Button(panel, text='начать заново', command=reset, bg='#3d5662', fg='white',
              relief='flat', font=('Arial', 11), pady=7, cursor='hand2').pack(side='bottom', fill='x', pady=8)
    field.bind('<Button-1>', shoot)
    update_stats()
    root.mainloop()


if __name__ == '__main__':
    main()
