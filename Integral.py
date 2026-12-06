
import tkinter as tk
from tkinter import ttk, messagebox
import ast
import operator
import numpy as np

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ==============================
# ЦВЕТОВАЯ ПАЛИТРА
# ==============================

BG = "#111827"
PANEL = "#1F2937"
PANEL_LIGHT = "#273449"
ACCENT = "#60A5FA"
ACCENT_HOVER = "#3B82F6"
TEXT = "#F3F4F6"
MUTED = "#9CA3AF"
GREEN = "#34D399"
PINK = "#F472B6"
GRID = "#374151"


# ==============================
# БЕЗОПАСНОЕ ВЫЧИСЛЕНИЕ ФУНКЦИЙ
# ==============================

FUNCTIONS = {
    "sin": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "exp": np.exp,
    "log": np.log,
    "ln": np.log,
    "sqrt": np.sqrt,
    "abs": np.abs
}

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod
}

UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}


def safe_function(expression):
    tree = ast.parse(expression, mode="eval")

    def evaluate(node, x):
        if isinstance(node, ast.Expression):
            return evaluate(node.body, x)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Недопустимая константа")

        if isinstance(node, ast.Name):
            names = {
                "x": x,
                "pi": np.pi,
                "e": np.e
            }
            if node.id in names:
                return names[node.id]
            raise ValueError(f"Неизвестное имя: {node.id}")

        if isinstance(node, ast.BinOp):
            operation = OPERATORS.get(type(node.op))
            if operation is None:
                raise ValueError("Недопустимая операция")
            return operation(
                evaluate(node.left, x),
                evaluate(node.right, x)
            )

        if isinstance(node, ast.UnaryOp):
            operation = UNARY_OPERATORS.get(type(node.op))
            if operation is None:
                raise ValueError("Недопустимая операция")
            return operation(evaluate(node.operand, x))

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Недопустимый вызов функции")

            function = FUNCTIONS.get(node.func.id)
            if function is None:
                raise ValueError("Неизвестная функция")

            if node.keywords:
                raise ValueError("Именованные аргументы не поддерживаются")

            arguments = [
                evaluate(arg, x) for arg in node.args
            ]
            return function(*arguments)

        raise ValueError("Недопустимое выражение")

    return lambda x: evaluate(tree, x)


# ==============================
# МЕТОД ТРАПЕЦИЙ
# ==============================

def trapezoidal_rule(f, a, b, n):
    h = (b - a) / n

    x = np.linspace(a, b, n + 1)
    y = f(x)

    if not np.all(np.isfinite(y)):
        raise ValueError(
            "Функция содержит недопустимые значения на отрезке"
        )

    result = h * (
        0.5 * y[0] +
        np.sum(y[1:-1]) +
        0.5 * y[-1]
    )

    return float(result)


# ==============================
# ГЛАВНОЕ ПРИЛОЖЕНИЕ
# ==============================

class IntegralApp:

    def __init__(self, root):
        self.root = root

        self.root.title("Integral Studio | Метод трапеций")
        self.root.geometry("1100x720")
        self.root.minsize(900, 620)
        self.root.configure(bg=BG)

        self.setup_styles()
        self.create_interface()
        self.calculate()

    # --------------------------
    # СТИЛИ
    # --------------------------

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TEntry",
            fieldbackground=PANEL_LIGHT,
            foreground=TEXT,
            insertcolor=TEXT,
            bordercolor=PANEL_LIGHT,
            padding=9
        )

        style.configure(
            "TLabel",
            background=PANEL,
            foreground=TEXT,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Muted.TLabel",
            background=PANEL,
            foreground=MUTED,
            font=("Segoe UI", 9)
        )

    # --------------------------
    # СОЗДАНИЕ ИНТЕРФЕЙСА
    # --------------------------

    def create_interface(self):

        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=25, pady=(20, 15))

        tk.Label(
            header,
            text="INTEGRAL STUDIO",
            bg=BG,
            fg=ACCENT,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Вычисление интегралов",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            header,
            text="Численное интегрирование методом трапеций",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(3, 0))

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=25, pady=5)

        main.columnconfigure(0, weight=0, minsize=300)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        # Левая панель

        left = tk.Frame(main, bg=PANEL, padx=20, pady=20)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

        tk.Label(
            left,
            text="ПАРАМЕТРЫ",
            bg=PANEL,
            fg=ACCENT,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(0, 18))

        self.func_entry = self.create_field(
            left, "Функция f(x)", "x**2"
        )

        tk.Label(
            left,
            text="Примеры: x**2, sin(x), exp(-x)",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(5, 12))

        self.a_entry = self.create_field(
            left, "Нижний предел a", "0"
        )

        self.b_entry = self.create_field(
            left, "Верхний предел b", "1"
        )

        self.n_entry = self.create_field(
            left, "Количество разбиений n", "20"
        )

        calculate_btn = tk.Button(
            left,
            text="ВЫЧИСЛИТЬ  →",
            command=self.calculate,
            bg=ACCENT,
            fg="#111827",
            activebackground=ACCENT_HOVER,
            activeforeground="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            pady=12
        )
        calculate_btn.pack(fill="x", pady=(22, 15))

        tk.Label(
            left,
            text="РЕЗУЛЬТАТ",
            bg=PANEL,
            fg=ACCENT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(10, 8))

        self.result_label = tk.Label(
            left,
            text="Ожидание вычисления...",
            bg=PANEL_LIGHT,
            fg=GREEN,
            font=("Segoe UI", 13, "bold"),
            justify="left",
            anchor="w",
            padx=12,
            pady=15,
            wraplength=250
        )
        self.result_label.pack(fill="x")

        self.error_label = tk.Label(
            left,
            text="",
            bg=PANEL,
            fg=PINK,
            font=("Segoe UI", 9),
            wraplength=250,
            justify="left"
        )
        self.error_label.pack(anchor="w", pady=8)

        # Правая панель с графиком

        right = tk.Frame(main, bg=PANEL, padx=15, pady=15)
        right.grid(row=0, column=1, sticky="nsew")

        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        tk.Label(
            right,
            text="ГРАФИК ФУНКЦИИ",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 12, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        self.fig = Figure(
            figsize=(6.5, 5),
            dpi=100,
            facecolor=PANEL
        )

        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(
            self.fig, master=right
        )

        self.canvas.get_tk_widget().grid(
            row=1, column=0, sticky="nsew"
        )

        # Нижняя строка

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=25, pady=(10, 15))

        tk.Label(
            footer,
            text="INTEGRAL STUDIO  •  NUMERICAL METHODS",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 8)
        ).pack(side="left")

        tk.Label(
            footer,
            text="Метод трапеций",
            bg=BG,
            fg=ACCENT,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right")

    # --------------------------
    # ПОЛЯ ВВОДА
    # --------------------------

    def create_field(self, parent, label, default):

        tk.Label(
            parent,
            text=label,
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(5, 6))

        entry = ttk.Entry(
            parent,
            font=("Consolas", 12)
        )

        entry.pack(fill="x")
        entry.insert(0, default)

        return entry

    # --------------------------
    # ВЫЧИСЛЕНИЕ И ПОСТРОЕНИЕ
    # --------------------------

    def calculate(self):

        try:
            self.error_label.config(text="")

            expression = self.func_entry.get().strip()

            if not expression:
                raise ValueError("Введите функцию")

            a = float(self.a_entry.get())
            b = float(self.b_entry.get())
            n = int(self.n_entry.get())

            if not np.isfinite(a) or not np.isfinite(b):
                raise ValueError("Пределы должны быть конечными числами")

            if a >= b:
                raise ValueError("Нижний предел должен быть меньше верхнего")

            if n <= 0 or n > 2000:
                raise ValueError("Количество разбиений должно быть от 1 до 2000")

            f = safe_function(expression)

            with np.errstate(all="ignore"):
                result = trapezoidal_rule(f, a, b, n)

                if not np.isfinite(result):
                    raise ValueError("Не удалось получить конечный результат")

                self.draw_graph(f, a, b, n)

            self.result_label.config(
                text=(
                    f"∫ f(x) dx\n\n"
                    f"{result:.10f}\n\n"
                    f"Отрезок: [{a}; {b}]\n"
                    f"Разбиений: {n}"
                ),
                fg=GREEN
            )

        except Exception as error:
            self.error_label.config(text=str(error))
            self.result_label.config(
                text="Ошибка вычисления",
                fg=PINK
            )

    # --------------------------
    # ПОСТРОЕНИЕ ГРАФИКА
    # --------------------------

    def draw_graph(self, f, a, b, n):

        self.ax.clear()
        self.ax.set_facecolor("#172033")

        x_smooth = np.linspace(a, b, 500)
        y_smooth = f(x_smooth)

        if not np.all(np.isfinite(y_smooth)):
            raise ValueError("Невозможно построить график этой функции")

        x_nodes = np.linspace(a, b, n + 1)
        y_nodes = f(x_nodes)

        # Трапеции

        for i in range(n):
            xs = [
                x_nodes[i],
                x_nodes[i],
                x_nodes[i + 1],
                x_nodes[i + 1]
            ]

            ys = [
                0,
                y_nodes[i],
                y_nodes[i + 1],
                0
            ]

            self.ax.fill(
                xs,
                ys,
                color=PINK,
                alpha=0.25,
                edgecolor=PINK,
                linewidth=0.7
            )

        # Линия функции

        self.ax.plot(
            x_smooth,
            y_smooth,
            color=ACCENT,
            linewidth=2.5,
            label="f(x)"
        )

        # Узлы разбиения

        self.ax.plot(
            x_nodes,
            y_nodes,
            "o",
            color="#FBBF24",
            markersize=4,
            label="Узлы"
        )

        self.ax.axhline(
            0,
            color=MUTED,
            linewidth=0.8
        )

        self.ax.set_title(
            "Метод трапеций",
            color=TEXT,
            fontsize=13,
            pad=15
        )

        self.ax.set_xlabel("x", color=MUTED)
        self.ax.set_ylabel("f(x)", color=MUTED)

        self.ax.tick_params(colors=MUTED)

        self.ax.grid(
            True,
            color=GRID,
            linestyle="--",
            alpha=0.6
        )

        self.ax.legend(
            facecolor=PANEL_LIGHT,
            edgecolor=GRID,
            labelcolor=TEXT
        )

        for spine in self.ax.spines.values():
            spine.set_color(GRID)

        self.fig.tight_layout()
        self.canvas.draw()


# ==============================
# ЗАПУСК ПРОГРАММЫ
# ==============================

if __name__ == "__main__":
    root = tk.Tk()
    app = IntegralApp(root)
    root.mainloop()
