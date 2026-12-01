import tkinter as tk

from calculator import ExpressionError, evaluate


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
        root.geometry("420x400")
        root.minsize(350, 340)

        self.result = tk.StringVar(value="Результат: —")
        self.angle_mode = tk.StringVar(value="DEG")
        self.build_interface()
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


def main():
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

