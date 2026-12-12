import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from compiler.lexer.lexer import Lexer
from compiler.parser.parser import Parser
from compiler.semantic.analyzer import SemanticAnalyzer
from compiler.codegen.codegen import CodeGenerator
from runtime.executor import run_program


# Main interface palette
CREAM = "#FFF8EA"
ROSE = "#9E7676"
BROWN = "#815B5B"
DARK_BROWN = "#594545"

# Status colors
SUCCESS_GREEN = "#238636"
ERROR_RED = "#C62828"


class StructSQLGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("StructSQL Compiler")
        self.root.geometry("1250x820")
        self.root.minsize(950, 650)
        self.root.configure(bg=CREAM)

        self.tokens = None
        self.generated_code = None
        self.generated_path = None
        self.lexer = None
        self.parser = None
        self.semantic = None
        self.current_file = None

        self.configure_styles()
        self.create_menu()
        self.create_interface()

    # ------------------------------------------------------------------
    # Interface setup
    # ------------------------------------------------------------------
    def configure_styles(self):
        style = ttk.Style(self.root)

        # The clam theme allows the colors to be customized consistently.
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Struct.Treeview",
            background=CREAM,
            fieldbackground=CREAM,
            foreground=DARK_BROWN,
            rowheight=27,
            font=("Consolas", 10),
            borderwidth=0,
        )
        style.configure(
            "Struct.Treeview.Heading",
            background=BROWN,
            foreground=CREAM,
            font=("Arial", 10, "bold"),
            relief="flat",
            padding=(7, 7),
        )
        style.map(
            "Struct.Treeview",
            background=[("selected", ROSE)],
            foreground=[("selected", CREAM)],
        )
        style.map(
            "Struct.Treeview.Heading",
            background=[("active", DARK_BROWN)],
            foreground=[("active", CREAM)],
        )

        style.configure(
            "Struct.Vertical.TScrollbar",
            background=ROSE,
            troughcolor=CREAM,
            arrowcolor=CREAM,
            bordercolor=CREAM,
        )
        style.configure(
            "Struct.Horizontal.TScrollbar",
            background=ROSE,
            troughcolor=CREAM,
            arrowcolor=CREAM,
            bordercolor=CREAM,
        )

    def create_menu(self):
        menu_bar = tk.Menu(
            self.root,
            bg=DARK_BROWN,
            fg=CREAM,
            activebackground=ROSE,
            activeforeground=CREAM,
            tearoff=False,
            bd=0,
        )

        # File is intentionally the only menu in the menu bar.
        file_menu = tk.Menu(
            menu_bar,
            tearoff=False,
            bg=CREAM,
            fg=DARK_BROWN,
            activebackground=ROSE,
            activeforeground=CREAM,
        )
        file_menu.add_command(label="New", command=self.new_file)
        file_menu.add_command(label="Open...", command=self.load_file)
        file_menu.add_separator()
        file_menu.add_command(label="Save", command=self.save_file)
        file_menu.add_command(label="Save As...", command=self.save_file_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.destroy)

        menu_bar.add_cascade(label="File", menu=file_menu)
        self.root.config(menu=menu_bar)

    def create_interface(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(2, weight=3)
        self.root.grid_rowconfigure(3, weight=1)

        # Header
        header = tk.Frame(self.root, bg=CREAM)
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(13, 5))
        header.grid_columnconfigure(0, weight=1)

        tk.Label(
            header,
            text="STRUCTSQL COMPILER",
            bg=CREAM,
            fg=DARK_BROWN,
            font=("Arial", 21, "bold"),
        ).grid(row=0, column=0, sticky="w")

        tk.Label(
            header,
            text="Lexical  |  Syntax  |  Semantic  |  Code Generation  |  Execution",
            bg=CREAM,
            fg=ROSE,
            font=("Arial", 9),
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        # Main action buttons
        toolbar = tk.Frame(self.root, bg=CREAM)
        toolbar.grid(row=1, column=0, sticky="ew", padx=14, pady=(8, 10))

        buttons = [
            ("Load File", self.load_file),
            ("Run Lexer", self.lexical),
            ("Run Parser", self.syntax),
            ("Run Semantic", self.semantic_analysis),
            ("Generate", self.generate),
            ("Execute", self.execute),
        ]

        for index, (label, command) in enumerate(buttons):
            button_color = ROSE if index % 2 == 0 else BROWN
            button = tk.Button(
                toolbar,
                text=label,
                command=command,
                bg=button_color,
                fg=CREAM,
                activebackground=DARK_BROWN,
                activeforeground=CREAM,
                disabledforeground=CREAM,
                relief="flat",
                bd=0,
                cursor="hand2",
                font=("Arial", 10, "bold"),
                padx=12,
                pady=10,
            )
            button.pack(side="left", fill="x", expand=True, padx=4)

        # Source editor and generated-token table
        workspace = tk.PanedWindow(
            self.root,
            orient="horizontal",
            bg=CREAM,
            bd=0,
            sashwidth=7,
            sashrelief="flat",
            showhandle=False,
        )
        workspace.grid(row=2, column=0, sticky="nsew", padx=18, pady=(0, 10))

        source_panel = self.create_panel(workspace, "Source Code")
        tokens_panel = self.create_panel(workspace, "Generated Tokens")

        workspace.add(source_panel, minsize=420, stretch="always")
        workspace.add(tokens_panel, minsize=380, stretch="always")

        self.create_source_editor(source_panel)
        self.create_tokens_table(tokens_panel)

        # Console
        console_panel = self.create_panel(self.root, "Console Output")
        console_panel.grid(row=3, column=0, sticky="nsew", padx=18, pady=(0, 10))
        console_panel.grid_rowconfigure(0, weight=1)
        console_panel.grid_columnconfigure(0, weight=1)

        self.create_console(console_panel)

        # Status bar
        self.status = tk.Label(
            self.root,
            text="Ready",
            bg=CREAM,
            fg=DARK_BROWN,
            anchor="w",
            font=("Arial", 9, "bold"),
            padx=12,
            pady=7,
            relief="groove",
            bd=1,
        )
        self.status.grid(row=4, column=0, sticky="ew")

    def create_panel(self, parent, title):
        return tk.LabelFrame(
            parent,
            text=title,
            bg=CREAM,
            fg=DARK_BROWN,
            font=("Arial", 11, "bold"),
            bd=1,
            relief="groove",
            labelanchor="nw",
            padx=7,
            pady=7,
        )

    def create_source_editor(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        self.source_text = tk.Text(
            parent,
            font=("Consolas", 11),
            bg=CREAM,
            fg=DARK_BROWN,
            insertbackground=DARK_BROWN,
            selectbackground=ROSE,
            selectforeground=CREAM,
            wrap="none",
            undo=True,
            padx=9,
            pady=8,
            relief="flat",
            bd=0,
        )
        self.source_text.grid(row=0, column=0, sticky="nsew")

        source_y_scroll = ttk.Scrollbar(
            parent,
            orient="vertical",
            command=self.source_text.yview,
            style="Struct.Vertical.TScrollbar",
        )
        source_y_scroll.grid(row=0, column=1, sticky="ns")

        source_x_scroll = ttk.Scrollbar(
            parent,
            orient="horizontal",
            command=self.source_text.xview,
            style="Struct.Horizontal.TScrollbar",
        )
        source_x_scroll.grid(row=1, column=0, sticky="ew")

        self.source_text.configure(
            yscrollcommand=source_y_scroll.set,
            xscrollcommand=source_x_scroll.set,
        )
        self.source_text.bind("<<Modified>>", self.on_source_modified)
        self.source_text.edit_modified(False)

    def create_tokens_table(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        columns = ("type", "value", "line", "column")
        self.tokens_table = ttk.Treeview(
            parent,
            columns=columns,
            show="headings",
            style="Struct.Treeview",
        )

        self.tokens_table.heading("type", text="TOKEN TYPE")
        self.tokens_table.heading("value", text="VALUE")
        self.tokens_table.heading("line", text="LINE")
        self.tokens_table.heading("column", text="COLUMN")

        self.tokens_table.column("type", width=145, minwidth=110, anchor="w")
        self.tokens_table.column("value", width=150, minwidth=100, anchor="w")
        self.tokens_table.column("line", width=55, minwidth=45, anchor="center")
        self.tokens_table.column("column", width=65, minwidth=50, anchor="center")

        self.tokens_table.grid(row=0, column=0, sticky="nsew")

        tokens_y_scroll = ttk.Scrollbar(
            parent,
            orient="vertical",
            command=self.tokens_table.yview,
            style="Struct.Vertical.TScrollbar",
        )
        tokens_y_scroll.grid(row=0, column=1, sticky="ns")

        tokens_x_scroll = ttk.Scrollbar(
            parent,
            orient="horizontal",
            command=self.tokens_table.xview,
            style="Struct.Horizontal.TScrollbar",
        )
        tokens_x_scroll.grid(row=1, column=0, sticky="ew")

        self.tokens_table.configure(
            yscrollcommand=tokens_y_scroll.set,
            xscrollcommand=tokens_x_scroll.set,
        )

    def create_console(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        self.output_text = tk.Text(
            parent,
            height=8,
            font=("Consolas", 10),
            bg=CREAM,
            fg=DARK_BROWN,
            insertbackground=DARK_BROWN,
            selectbackground=ROSE,
            selectforeground=CREAM,
            wrap="word",
            state="disabled",
            padx=9,
            pady=7,
            relief="flat",
            bd=0,
        )
        self.output_text.grid(row=0, column=0, sticky="nsew")

        output_scroll = ttk.Scrollbar(
            parent,
            orient="vertical",
            command=self.output_text.yview,
            style="Struct.Vertical.TScrollbar",
        )
        output_scroll.grid(row=0, column=1, sticky="ns")
        self.output_text.configure(yscrollcommand=output_scroll.set)

        self.output_text.tag_configure("success", foreground=SUCCESS_GREEN)
        self.output_text.tag_configure("error", foreground=ERROR_RED)
        self.output_text.tag_configure("info", foreground=DARK_BROWN)

    # ------------------------------------------------------------------
    # Shared helpers
    # ------------------------------------------------------------------
    def set_status(self, text, kind="info"):
        color = {
            "success": SUCCESS_GREEN,
            "error": ERROR_RED,
            "info": DARK_BROWN,
        }.get(kind, DARK_BROWN)
        self.status.config(text=text, fg=color)

    def show_output(self, text, kind="info"):
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, str(text), kind)
        self.output_text.config(state="disabled")
        self.output_text.see(tk.END)

    def clear_tokens(self):
        for item in self.tokens_table.get_children():
            self.tokens_table.delete(item)

    def display_tokens(self, tokens):
        self.clear_tokens()
        for token in tokens:
            token_type = getattr(token, "type", "")
            value = getattr(token, "value", "")
            line = getattr(token, "line", "")
            column = getattr(token, "column", "")
            self.tokens_table.insert(
                "",
                tk.END,
                values=(token_type, value, line, column),
            )

    def invalidate_pipeline(self):
        self.tokens = None
        self.generated_code = None
        self.generated_path = None
        self.lexer = None
        self.parser = None
        self.semantic = None
        self.clear_tokens()

    def on_source_modified(self, _event=None):
        # Prevent using old tokens or generated code after editing the source.
        if self.source_text.edit_modified():
            self.source_text.edit_modified(False)
            self.invalidate_pipeline()
            self.set_status("Source changed - run Lexer again", "info")

    def get_source(self):
        return self.source_text.get("1.0", "end-1c").strip()

    def show_errors(self, reporter, stage):
        errors = getattr(reporter, "table_of_errors", []) or []
        if errors:
            error_text = f"{stage} FAILED\n\n" + "\n".join(
                str(error) for error in errors
            )
            self.show_output(error_text, "error")
            self.set_status(f"{stage}: FAILED", "error")
            return True
        return False

    def warn(self, title, message):
        self.set_status(message, "error")
        messagebox.showwarning(title, message)

    # ------------------------------------------------------------------
    # File actions
    # ------------------------------------------------------------------
    def new_file(self):
        self.source_text.delete("1.0", tk.END)
        self.source_text.edit_modified(False)
        self.current_file = None
        self.invalidate_pipeline()
        self.show_output("New source file.", "info")
        self.set_status("New file", "info")

    def load_file(self):
        path = filedialog.askopenfilename(
            title="Open StructSQL File",
            filetypes=[
                ("StructSQL files", "*.sql"),
                ("Text files", "*.txt"),
                ("All files", "*.*"),
            ],
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                source = file.read()

            self.source_text.delete("1.0", tk.END)
            self.source_text.insert("1.0", source)
            self.source_text.edit_modified(False)

            self.current_file = path
            self.invalidate_pipeline()
            self.show_output(f"File loaded successfully.\n\n{path}", "success")
            self.set_status("File loaded", "success")

        except Exception as error:
            self.show_output(f"Load Error:\n{error}", "error")
            self.set_status("Load: ERROR", "error")
            messagebox.showerror("Load Error", str(error))

    def save_file(self):
        if not self.current_file:
            self.save_file_as()
            return

        try:
            with open(self.current_file, "w", encoding="utf-8") as file:
                file.write(self.source_text.get("1.0", "end-1c"))
            self.show_output(f"Source saved successfully.\n\n{self.current_file}", "success")
            self.set_status("File saved", "success")
        except Exception as error:
            self.show_output(f"Save Error:\n{error}", "error")
            self.set_status("Save: ERROR", "error")
            messagebox.showerror("Save Error", str(error))

    def save_file_as(self):
        path = filedialog.asksaveasfilename(
            title="Save StructSQL File",
            defaultextension=".sql",
            initialfile="program.sql",
            filetypes=[
                ("StructSQL files", "*.sql"),
                ("Text files", "*.txt"),
                ("All files", "*.*"),
            ],
        )
        if not path:
            return

        self.current_file = path
        self.save_file()

    # ------------------------------------------------------------------
    # Compiler stages
    # ------------------------------------------------------------------
    def lexical(self):
        source = self.get_source()
        if not source:
            self.warn("Warning", "Enter source code first.")
            return

        try:
            self.lexer = Lexer(source)
            self.tokens = self.lexer.readalltokens()

            self.generated_code = None
            self.generated_path = None
            self.semantic = None
            self.parser = None

            if self.show_errors(self.lexer.reporter, "LEXER"):
                self.tokens = None
                self.clear_tokens()
                return

            self.display_tokens(self.tokens)
            self.show_output(
                "LEXER: SUCCESS\n\n"
                f"Lexical analysis completed. {len(self.tokens)} token(s) generated.",
                "success",
            )
            self.set_status("Lexer: SUCCESS", "success")

        except Exception as error:
            self.tokens = None
            self.clear_tokens()
            self.show_output(f"Lexer Error:\n{error}", "error")
            self.set_status("Lexer: ERROR", "error")

    def syntax(self):
        if self.tokens is None:
            self.warn("Warning", "Run Lexical analysis first.")
            return

        try:
            self.parser = Parser(self.tokens)
            self.parser.parse()

            if self.show_errors(self.parser.reporter, "PARSER"):
                return

            self.show_output("PARSER: SUCCESS\n\nSyntax is correct.", "success")
            self.set_status("Parser: SUCCESS", "success")

        except Exception as error:
            self.show_output(f"Parser Error:\n{error}", "error")
            self.set_status("Parser: ERROR", "error")

    def semantic_analysis(self):

        if self.tokens is None:
            self.warn("Warning", "Run Lexical analysis first.")
            return

        if self.parser is None or self.parser.reporter.has_errors():
            self.warn("Warning", "Run Parser first (no syntax errors).")
            return

        try:
            self.semantic = SemanticAnalyzer(self.tokens)
            self.semantic.semantic_analysis()

            if self.show_errors(self.semantic.reporter, "SEMANTIC"):
                return

            self.show_output(
                "SEMANTIC: SUCCESS\n\nNo semantic errors found.",
                "success",
            )
            self.set_status("Semantic: SUCCESS", "success")

        except Exception as error:
            self.show_output(f"Semantic Error:\n{error}", "error")
            self.set_status("Semantic: ERROR", "error")
    def generate(self):
        if self.tokens is None:
            self.warn("Warning", "Run Lexical analysis first.")
            return

        if self.semantic is None:
            self.warn("Warning", "Run Semantic analysis first.")
            return

        if self.semantic.reporter.has_errors():
            self.show_output(
                "Cannot generate code. Fix semantic errors first.",
                "error",
            )
            self.set_status("Codegen: BLOCKED", "error")
            messagebox.showerror(
                "Error",
                "Fix semantic errors before generating code.",
            )
            return

        output_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "output",
            "generated",
        )
        os.makedirs(output_dir, exist_ok=True)

        path = filedialog.asksaveasfilename(
            title="Save Generated Python Code",
            initialdir=output_dir,
            initialfile="program.py",
            defaultextension=".py",
            filetypes=[("Python files", "*.py")],
        )
        if not path:
            return

        try:
            codegen = CodeGenerator(self.tokens)
            self.generated_code = codegen.generate()
            self.generated_path = path

            with open(path, "w", encoding="utf-8") as file:
                file.write(self.generated_code)

            self.show_output(
                "CODEGEN: SUCCESS\n\n"
                f"Generated file:\n{path}\n\n"
                "GENERATED PYTHON CODE:\n\n"
                f"{self.generated_code}",
                "success",
            )
            self.set_status("Codegen: SUCCESS", "success")

        except Exception as error:
            self.generated_code = None
            self.generated_path = None
            self.show_output(f"Codegen Error:\n{error}", "error")
            self.set_status("Codegen: ERROR", "error")

    def execute(self):
        if self.generated_code is None or self.generated_path is None:
            self.warn("Warning", "Generate the code first.")
            return

        try:
            result = run_program(self.generated_code, self.generated_path)
            self.show_output(f"EXECUTION RESULT:\n\n{result}", "info")
            self.set_status("Execution: SUCCESS", "success")

        except Exception as error:
            self.show_output(f"Execution Error:\n{error}", "error")
            self.set_status("Execution: ERROR", "error")


def main():
    root = tk.Tk()
    StructSQLGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
