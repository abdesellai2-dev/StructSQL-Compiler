
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from compiler.lexer.lexer import Lexer
from compiler.parser.parser import Parser
from compiler.semantic.analyzer import SemanticAnalyzer
from compiler.codegen.codegen import CodeGenerator
from runtime.executor import run_program


class StructSQLGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("StructSQL Compiler")
        self.root.geometry("1100x750")
        self.root.minsize(850, 600)

        self.tokens = None
        self.generated_code = None
        self.generated_path = None
        self.lexer = None
        self.parser = None
        self.semantic = None

        self.create_interface()

    def create_interface(self):
        title = ttk.Label(
            self.root,
            text="STRUCTSQL COMPILER",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=15)

        source_frame = ttk.LabelFrame(
            self.root,
            text="Source Code"
        )
        source_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.source_text = tk.Text(
            source_frame,
            font=("Consolas", 12),
            wrap="none",
            undo=True
        )
        self.source_text.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        buttons_frame = ttk.Frame(self.root)
        buttons_frame.pack(fill="x", padx=15, pady=10)

        buttons = [
            ("Load", self.load_file),
            ("Lexical", self.lexical),
            ("Syntax", self.syntax),
            ("Semantic", self.semantic_analysis),
            ("Generate", self.generate),
            ("Execute", self.execute)
        ]

        for name, command in buttons:
            ttk.Button(
                buttons_frame,
                text=name,
                command=command
            ).pack(side="left", padx=5, expand=True, fill="x")

        output_frame = ttk.LabelFrame(
            self.root,
            text="Output"
        )
        output_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        self.output_text = tk.Text(
            output_frame,
            height=12,
            font=("Consolas", 11),
            wrap="word",
            state="disabled"
        )
        self.output_text.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        self.status = ttk.Label(
            self.root,
            text="Ready",
            relief="sunken",
            anchor="w"
        )
        self.status.pack(fill="x", side="bottom")

    def show_output(self, text):
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, str(text))
        self.output_text.config(state="disabled")

    def get_source(self):
        return self.source_text.get("1.0", tk.END).strip()

    def show_errors(self, reporter, stage):
        errors = reporter.table_of_errors

        if errors:
            self.show_output(
                f"{stage} FAILED\n\n" +
                "\n".join(str(error) for error in errors)
            )
            self.status.config(text=f"{stage}: FAILED")
            return True

        return False

    def load_file(self):
        path = filedialog.askopenfilename(
            filetypes=[
                ("StructSQL files", "*.sql"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )

        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                source = file.read()

            self.source_text.delete("1.0", tk.END)
            self.source_text.insert("1.0", source)

            self.tokens = None
            self.generated_code = None
            self.generated_path = None
            self.semantic = None
            self.parser = None

            self.show_output("File loaded successfully.")
            self.status.config(text="File loaded")

        except Exception as error:
            messagebox.showerror("Load Error", str(error))

    def lexical(self):
        source = self.get_source()

        if not source:
            messagebox.showwarning("Warning", "Enter source code first.")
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
                return

            result = "LEXER: SUCCESS\n\n"
            result += "TOKENS:\n"
            result += "-" * 55 + "\n"

            for token in self.tokens:
                result += (
                    f"{token.type:<22} "
                    f"{str(token.value):<20} "
                    f"Line: {token.line}\n"
                )

            self.show_output(result)
            self.status.config(text="Lexer: SUCCESS")

        except Exception as error:
            self.show_output(f"Lexer Error:\n{error}")
            self.status.config(text="Lexer: ERROR")

    def syntax(self):
        if self.tokens is None:
            messagebox.showwarning(
                "Warning",
                "Run Lexical analysis first."
            )
            return

        try:
            self.parser = Parser(self.tokens)
            self.parser.parse()

            if self.show_errors(self.parser.reporter, "PARSER"):
                return

            self.show_output("PARSER: SUCCESS\n\nSyntax is correct.")
            self.status.config(text="Parser: SUCCESS")

        except Exception as error:
            self.show_output(f"Parser Error:\n{error}")
            self.status.config(text="Parser: ERROR")

    def semantic_analysis(self):
        if self.tokens is None:
            messagebox.showwarning(
                "Warning",
                "Run Lexical analysis first."
            )
            return

        try:
            self.semantic = SemanticAnalyzer(self.tokens)
            self.semantic.semantic_analysis()

            if self.show_errors(self.semantic.reporter, "SEMANTIC"):
                return

            self.show_output(
                "SEMANTIC: SUCCESS\n\n"
                "No semantic errors found."
            )
            self.status.config(text="Semantic: SUCCESS")

        except Exception as error:
            self.show_output(f"Semantic Error:\n{error}")
            self.status.config(text="Semantic: ERROR")

    def generate(self):
        if self.tokens is None:
            messagebox.showwarning(
                "Warning",
                "Run Lexical analysis first."
            )
            return

        if self.semantic is None:
            messagebox.showwarning(
                "Warning",
                "Run Semantic analysis first."
            )
            return

        if self.semantic.reporter.has_errors():
            messagebox.showerror(
                "Error",
                "Fix semantic errors before generating code."
            )
            return

        output_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "output",
            "generated"
        )

        os.makedirs(output_dir, exist_ok=True)

        path = filedialog.asksaveasfilename(
            title="Save Generated Python Code",
            initialdir=output_dir,
            initialfile="program.py",
            defaultextension=".py",
            filetypes=[("Python files", "*.py")]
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
                + self.generated_code
            )

            self.status.config(text="Codegen: SUCCESS")

        except Exception as error:
            self.generated_code = None
            self.generated_path = None
            self.show_output(f"Codegen Error:\n{error}")
            self.status.config(text="Codegen: ERROR")

    def execute(self):
        if self.generated_code is None or self.generated_path is None:
            messagebox.showwarning(
                "Warning",
                "Generate the code first."
            )
            return

        try:
            result = run_program(
                self.generated_code,
                self.generated_path
            )

            self.show_output(
                "EXECUTION RESULT:\n\n" + result
            )

            self.status.config(text="Execution finished")

        except Exception as error:
            self.show_output(f"Execution Error:\n{error}")
            self.status.config(text="Execution: ERROR")


def main():
    root = tk.Tk()
    app = StructSQLGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
