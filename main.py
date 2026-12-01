import tkinter as tk
from tkinter import messagebox, simpledialog

from calculator import ExpressionError, evaluate
from window_settings import DEFAULT_SIZE, MIN_SIZE, parse_window_size


KEYPAD = (
    ("sin", "cos", "tan", "sqrt", "^2"),
    ("ln", "log", "pi", "e", "abs"),
    ("7", "8", "9", "/", "("),
    ("4", "5", "6", "*", ")"),
    ("1", "2", "3", "-", "^"),
    ("0", ".", "←", "+", "="),
)

FUNCTIONS = ("sin", "cos", "tan", "sqrt", "ln", "log", "abs")


class CalculatorApp:
    def __init__(self, root):
        self.root = root
        root.title("Научный калькулятор")
        self.maximum_size = (
            max(MIN_SIZE[0], root.winfo_screenwidth() - 24),
            max(MIN_SIZE[1], root.winfo_screenheight() - 96),
        )
        root.minsize(*MIN_SIZE)
        root.maxsize(*self.maximum_size)
        self.restore_window_size()

        self.result = tk.StringVar(value="Результат: —")
        self.angle_mode = tk.StringVar(value="DEG")
        self.build_interface()
        self.build_menu()
        root.bind("<Return>", self.calculate)
        root.bind("<Escape>", lambda event: self.clear())

    def build_interface(self):
        tk.Label(self.root, text="Выражение").pack(anchor="w", padx=8)
        self.entry = tk.Entry(self.root)
        self.entry.pack(fill="x", padx=8)
        self.entry.focus_set()

        tk.Label(self.root, textvariable=self.result, wraplength=320).pack(
            anchor="w", padx=8, pady=4,
        )
        controls = tk.Frame(self.root)
        controls.pack(fill="x", padx=8)
        for mode in ("DEG", "RAD"):
            tk.Radiobutton(
                controls, text=mode, variable=self.angle_mode, value=mode,
                command=self.reset_result,
            ).pack(side="left")
        tk.Button(controls, text="Очистить", command=self.clear).pack(side="right")

        keypad = tk.Frame(self.root)
        keypad.pack(fill="both", expand=True, padx=8, pady=8)
        # одинаковый вес масштабирует кнопки вместе с окном
        for column in range(5):
            keypad.columnconfigure(column, weight=1, uniform="columns")
        for row, labels in enumerate(KEYPAD):
            keypad.rowconfigure(row, weight=1, uniform="rows")
            for column, key in enumerate(labels):
                button = tk.Button(keypad, text=key, command=lambda key=key: self.press(key))
                button.grid(row=row, column=column, sticky="nsew", padx=2, pady=2)

    def clear(self):
        self.entry.delete(0, tk.END)
        self.reset_result()
        self.entry.focus_set()

    def reset_result(self):
        self.result.set("Результат: —")

    def press(self, key):
        if key == "=":
            self.calculate()
            return

        if self.entry.selection_present():
            self.entry.delete("sel.first", "sel.last")
        elif key == "←":
            cursor = self.entry.index(tk.INSERT)
            if cursor > 0:
                self.entry.delete(cursor - 1)

        if key != "←":
            text = key + "(" if key in FUNCTIONS else key
            self.entry.insert(tk.INSERT, text)
        self.entry.focus_set()

    def calculate(self, event=None):
        try:
            answer = evaluate(self.entry.get(), self.angle_mode.get())
        except ExpressionError as error:
            self.result.set(f"Ошибка: {error}")
        else:
            self.result.set(f"Результат: {answer:.15g}")
        return "break"

    def build_menu(self):
        menu = tk.Menu(self.root, tearoff=False)
        settings = tk.Menu(menu, tearoff=False)
        settings.add_command(label="Размер окна…", command=self.change_window_size)
        settings.add_command(label="Вернуть исходный размер", command=self.restore_window_size)
        menu.add_cascade(label="Настройки", menu=settings)
        menu.add_command(label="Справка", command=self.show_help)
        self.root.configure(menu=menu)

    def restore_window_size(self):
        width = min(DEFAULT_SIZE[0], self.maximum_size[0])
        height = min(DEFAULT_SIZE[1], self.maximum_size[1])
        self.root.geometry(f"{width}x{height}")

    def change_window_size(self):
        current_size = f"{self.root.winfo_width()} {self.root.winfo_height()}"
        value = simpledialog.askstring(
            "Размер окна", "Ширина и высота через пробел (например, 500 540):",
            initialvalue=current_size, parent=self.root,
        )
        if value is None:
            return
        try:
            dimensions = value.split()
            if len(dimensions) != 2:
                raise ValueError("Введите два числа через пробел")
            width, height = parse_window_size(dimensions[0], dimensions[1], self.maximum_size)
            self.root.geometry(f"{width}x{height}")
        except (ValueError, tk.TclError) as error:
            messagebox.showerror("Размер окна", str(error), parent=self.root)

    def show_help(self):
        messagebox.showinfo(
            "Справка",
            "Введите выражение и нажмите Enter или =.\n"
            "Примеры: 2+3*4, sqrt(81), sin(30).\n"
            "DEG — градусы, RAD — радианы.\n"
            "log — десятичный логарифм, ln — натуральный.\n"
            "Для изменения окна откройте «Настройки».",
            parent=self.root,
        )


def main():
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

