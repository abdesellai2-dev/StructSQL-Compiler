"""StructSQL Compiler GUI

Single-file Tkinter interface inspired by the supplied reference image.
The existing compiler modules are imported and called directly; their files
and compilation logic are not modified here.
"""

from __future__ import annotations

import io
import re
import time
import tkinter as tk
from contextlib import redirect_stdout
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from compiler.lexer.lexer import Lexer
from compiler.parser.parser import Parser
from compiler.semantic.analyzer import SemanticAnalyzer
from compiler.codegen.codegen import CodeGenerator


# ---------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------

COLORS = {
    "deep": "#073F49",
    "deep_2": "#0A5360",
    "deep_3": "#116776",
    "teal": "#13BDB7",
    "teal_dark": "#079B98",
    "mint": "#DDF7F5",
    "mint_2": "#C6F0ED",
    "panel": "#FFFFFF",
    "canvas": "#EAF4F4",
    "line": "#B9E5E2",
    "text": "#174A54",
    "muted": "#6B8B90",
    "success": "#159B65",
    "success_bg": "#E4F7EE",
    "error": "#D84C55",
    "error_bg": "#FFF0F0",
    "warning": "#C18128",
    "editor": "#FBFEFE",
    "gutter": "#E2F7F5",
}

FONT = "Segoe UI"
MONO = "Consolas"

DEFAULT_SOURCE = """PROGRAMME TEST;

CREATE TABLE STUDENT (
    NAME String[20],
    AGE INTEGER
);

INSERT INTO STUDENT VALUES ('ALI', 20);
INSERT INTO STUDENT VALUES ('AHMED', 22);

SELECT * FROM STUDENT;

FIN
"""


class StructSQLGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("StructSQL Compiler")
        self.root.geometry("1280x800")
        self.root.minsize(1180, 720)
        self.root.configure(bg=COLORS["canvas"])

        self.current_file: Path | None = None
        self.is_dirty = False
        self.tokens = []
        self.phase_state = {
            "L": "pending",
            "P": "pending",
            "S": "pending",
            "C": "pending",
            "E": "pending",
        }
        self.phase_buttons: dict[str, tk.Button] = {}
        self.step_labels: dict[str, tk.Label] = {}
        self.output_texts: dict[str, tk.Text] = {}
        self.output_tabs: dict[str, tk.Frame] = {}
        self.active_output = "Lexical"

        self._configure_styles()
        self._build_header()
        self._build_workspace()
        self._build_output_panel()
        self._build_status_bar()

        self.editor.insert("1.0", DEFAULT_SOURCE)
        self._refresh_line_numbers()
        self._highlight_source()
        self._update_cursor_status()
        self._set_output("Lexical", "Ready. Open or write a StructSQL program, then press COMPILE.\n")
        self._set_output("Execution", "Execution output will appear here after Codegen.\n")
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Struct.Treeview",
            background=COLORS["panel"],
            fieldbackground=COLORS["panel"],
            foreground=COLORS["text"],
            rowheight=27,
            borderwidth=0,
            font=(FONT, 9),
        )
        style.configure(
            "Struct.Treeview.Heading",
            background=COLORS["mint_2"],
            foreground=COLORS["deep"],
            relief="flat",
            font=(FONT, 9, "bold"),
            padding=(7, 7),
        )
        style.map(
            "Struct.Treeview",
            background=[("selected", COLORS["mint_2"])],
            foreground=[("selected", COLORS["deep"])],
        )
        style.configure(
            "Struct.Vertical.TScrollbar",
            background=COLORS["mint_2"],
            troughcolor=COLORS["editor"],
            bordercolor=COLORS["editor"],
            arrowcolor=COLORS["deep_2"],
        )

    def _build_header(self):
        header = tk.Frame(self.root, bg=COLORS["deep"], height=72)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=2)
        header.grid_columnconfigure(1, weight=3)
        header.grid_columnconfigure(2, weight=4)

        title_box = tk.Frame(header, bg=COLORS["deep"])
        title_box.grid(row=0, column=0, sticky="w", padx=(22, 10))
        tk.Label(
            title_box,
            text="StructSQL Compiler",
            bg=COLORS["deep"],
            fg="white",
            font=(FONT, 19, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_box,
            text="A simple compiler workspace",
            bg=COLORS["deep"],
            fg="#A8D8D9",
            font=(FONT, 8),
        ).pack(anchor="w", pady=(0, 1))

        actions = tk.Frame(header, bg=COLORS["deep"])
        actions.grid(row=0, column=1, sticky="w", padx=12)
        self._header_button(actions, "New", self.new_file).pack(side="left", padx=5)
        self._header_button(actions, "Open", self.open_file).pack(side="left", padx=5)
        self._header_button(actions, "Save", self.save_file).pack(side="left", padx=5)

        pipeline = tk.Frame(header, bg=COLORS["deep"])
        pipeline.grid(row=0, column=2, sticky="e", padx=(8, 22))
        stages = [("L", "Lexer"), ("P", "Parser"), ("S", "Semantic"), ("C", "Codegen"), ("E", "Execute")]
        for index, (letter, name) in enumerate(stages):
            cell = tk.Frame(pipeline, bg=COLORS["deep"])
            cell.pack(side="left")
            label = tk.Label(
                cell,
                text=letter,
                width=2,
                height=1,
                bg=COLORS["deep_2"],
                fg="#C7E5E5",
                relief="solid",
                bd=1,
                highlightthickness=1,
                highlightbackground="#4D8188",
                font=(FONT, 12, "bold"),
                padx=3,
                pady=3,
            )
            label.pack()
            self.step_labels[letter] = label
            tk.Label(
                cell,
                text=name,
                bg=COLORS["deep"],
                fg="#9FC7C9",
                font=(FONT, 7),
            ).pack(pady=(3, 0))
            if index < len(stages) - 1:
                tk.Label(
                    pipeline,
                    text="•",
                    bg=COLORS["deep"],
                    fg="#B6DCDD",
                    font=(FONT, 15, "bold"),
                ).pack(side="left", padx=5, pady=(0, 12))

    def _header_button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=COLORS["teal"],
            fg="white",
            activebackground=COLORS["teal_dark"],
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=(FONT, 10, "bold"),
            padx=19,
            pady=8,
        )

    def _build_workspace(self):
        workspace = tk.Frame(self.root, bg=COLORS["canvas"])
        workspace.grid(row=1, column=0, sticky="nsew", padx=14, pady=(10, 8))
        workspace.grid_columnconfigure(0, weight=0, minsize=155)
        workspace.grid_columnconfigure(1, weight=6, minsize=450)
        workspace.grid_columnconfigure(2, weight=5, minsize=390)
        workspace.grid_rowconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=5)
        self.root.grid_rowconfigure(2, weight=3, minsize=220)
        self.root.grid_columnconfigure(0, weight=1)

        self._build_sidebar(workspace)
        self._build_editor_panel(workspace)
        self._build_tokens_panel(workspace)

    def _build_sidebar(self, parent):
        side = tk.Frame(parent, bg=COLORS["deep_2"], highlightthickness=1, highlightbackground=COLORS["teal"])
        side.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        side.grid_columnconfigure(0, weight=1)

        tk.Label(
            side,
            text="COMPILATION",
            bg=COLORS["deep_2"],
            fg="white",
            font=(FONT, 10, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(16, 12))

        stages = [
            ("L", "LEXER", "Lexical"),
            ("P", "PARSER", "Syntax"),
            ("S", "SEMANTIC", "Semantic"),
            ("C", "CODEGEN", "Execution"),
            ("E", "EXECUTE", "Execution"),
        ]
        for row, (letter, label, tab_name) in enumerate(stages, start=1):
            button = tk.Button(
                side,
                text=f"{letter}     {label}",
                command=lambda key=letter, tab=tab_name: self._select_phase(key, tab),
                anchor="w",
                bg=COLORS["deep_2"],
                fg="#E8FAFA",
                activebackground=COLORS["teal"],
                activeforeground="white",
                relief="flat",
                bd=0,
                cursor="hand2",
                font=(FONT, 9, "bold"),
                padx=16,
                pady=13,
                highlightthickness=1,
                highlightbackground="#4E8990",
            )
            button.grid(row=row, column=0, sticky="ew", padx=9, pady=2)
            self.phase_buttons[letter] = button


    def _build_editor_panel(self, parent):
        panel = tk.Frame(parent, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"])
        panel.grid(row=0, column=1, sticky="nsew", padx=(0, 8))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        top = tk.Frame(panel, bg=COLORS["panel"], height=44)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_columnconfigure(0, weight=1)
        tk.Label(
            top,
            text="LE CODE",
            bg=COLORS["panel"],
            fg=COLORS["deep_2"],
            font=(FONT, 10, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=12)
        tk.Label(
            top,
            text="STRUCTSQL SOURCE",
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            font=(FONT, 8, "bold"),
        ).grid(row=0, column=1, sticky="e", padx=12)
        tk.Button(
            top,
            text="▶ COMPILE",
            command=self.compile_source,
            bg=COLORS["teal"],
            fg="white",
            activebackground=COLORS["teal_dark"],
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=(FONT, 8, "bold"),
            padx=13,
            pady=6,
        ).grid(row=0, column=2, sticky="e", padx=(0, 12), pady=5)

        editor_area = tk.Frame(panel, bg=COLORS["editor"])
        editor_area.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 9))
        editor_area.grid_rowconfigure(0, weight=1)
        editor_area.grid_columnconfigure(1, weight=1)

        self.line_numbers = tk.Text(
            editor_area,
            width=4,
            padx=8,
            pady=10,
            takefocus=0,
            bg=COLORS["gutter"],
            fg="#4C9A9A",
            relief="flat",
            bd=0,
            font=(MONO, 10),
            state="disabled",
            wrap="none",
        )
        self.line_numbers.grid(row=0, column=0, sticky="ns")

        self.editor = tk.Text(
            editor_area,
            undo=True,
            wrap="none",
            padx=13,
            pady=10,
            bg=COLORS["editor"],
            fg=COLORS["text"],
            insertbackground=COLORS["teal_dark"],
            selectbackground=COLORS["mint_2"],
            selectforeground=COLORS["deep"],
            relief="flat",
            bd=0,
            font=(MONO, 10),
            spacing1=2,
            spacing3=2,
        )
        self.editor.grid(row=0, column=1, sticky="nsew")

        scrollbar = ttk.Scrollbar(editor_area, orient="vertical", command=self._scroll_editor, style="Struct.Vertical.TScrollbar")
        scrollbar.grid(row=0, column=2, sticky="ns")
        self.editor.configure(yscrollcommand=scrollbar.set)

        self.editor.tag_configure("keyword", foreground="#087E83", font=(MONO, 10, "bold"))
        self.editor.tag_configure("string", foreground="#B36B24")
        self.editor.tag_configure("number", foreground="#8255B8")
        self.editor.tag_configure("operator", foreground="#0D8990", font=(MONO, 10, "bold"))

        self.editor.bind("<KeyRelease>", self._on_editor_change)
        self.editor.bind("<ButtonRelease-1>", lambda _event: self._update_cursor_status())
        self.editor.bind("<MouseWheel>", self._on_mousewheel)
        self.editor.bind("<Control-s>", lambda _event: self.save_file())
        self.editor.bind("<Control-o>", lambda _event: self.open_file())
        self.editor.bind("<Control-Return>", lambda _event: self.compile_source())

        editor_footer = tk.Frame(panel, bg=COLORS["mint_2"], height=29)
        editor_footer.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 9))
        editor_footer.grid_columnconfigure(0, weight=1)
        self.editor_info = tk.Label(
            editor_footer,
            text="Ln 1    Col 1",
            bg=COLORS["mint_2"],
            fg=COLORS["deep_2"],
            font=(FONT, 8, "bold"),
        )
        self.editor_info.grid(row=0, column=0, sticky="w", padx=10, pady=5)
        tk.Label(
            editor_footer,
            text="UTF-8     StructSQL",
            bg=COLORS["mint_2"],
            fg=COLORS["deep_2"],
            font=(FONT, 8),
        ).grid(row=0, column=1, sticky="e", padx=10)

    def _build_tokens_panel(self, parent):
        panel = tk.Frame(parent, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"])
        panel.grid(row=0, column=2, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        tk.Label(
            panel,
            text="TOKENS RECONNUES",
            bg=COLORS["panel"],
            fg=COLORS["deep_2"],
            font=(FONT, 10, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=15, pady=12)

        table_frame = tk.Frame(panel, bg=COLORS["panel"])
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        columns = ("type", "value", "line", "column")
        self.token_tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Struct.Treeview")
        headings = {"type": "Type", "value": "Value", "line": "Line", "column": "Column"}
        widths = {"type": 125, "value": 100, "line": 50, "column": 55}
        for key in columns:
            self.token_tree.heading(key, text=headings[key])
            self.token_tree.column(key, width=widths[key], minwidth=45, anchor="w" if key in ("type", "value") else "center", stretch=True)
        self.token_tree.grid(row=0, column=0, sticky="nsew")

        token_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.token_tree.yview, style="Struct.Vertical.TScrollbar")
        token_scroll.grid(row=0, column=1, sticky="ns")
        self.token_tree.configure(yscrollcommand=token_scroll.set)
        self.token_tree.tag_configure("odd", background="#F4FBFB")
        self.token_tree.tag_configure("even", background="#FFFFFF")

    def _build_output_panel(self):
        panel = tk.Frame(self.root, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"])
        panel.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 8))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        tk.Label(
            panel,
            text="EXECUTION ET LES ERREURS",
            bg=COLORS["panel"],
            fg=COLORS["deep_2"],
            font=(FONT, 10, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=14, pady=(9, 5))

        tabs_bar = tk.Frame(panel, bg=COLORS["panel"])
        tabs_bar.grid(row=1, column=0, sticky="nsew")
        tabs_bar.grid_columnconfigure(0, weight=1)
        tabs_bar.grid_rowconfigure(1, weight=1)

        tab_names = ["Lexical", "Syntax", "Semantic", "Errors", "Symbol Table", "Execution"]
        buttons = tk.Frame(tabs_bar, bg=COLORS["panel"])
        buttons.grid(row=0, column=0, sticky="ew", padx=10)
        content = tk.Frame(tabs_bar, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"])
        content.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        self.output_buttons = {}
        for tab_name in tab_names:
            button = tk.Button(
                buttons,
                text=tab_name,
                command=lambda name=tab_name: self._show_output_tab(name),
                bg=COLORS["mint"],
                fg=COLORS["deep_2"],
                activebackground=COLORS["teal"],
                activeforeground="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=7,
                cursor="hand2",
                font=(FONT, 9, "bold"),
            )
            button.pack(side="left", padx=(0, 2))
            self.output_buttons[tab_name] = button

            tab_frame = tk.Frame(content, bg=COLORS["panel"])
            tab_frame.grid(row=0, column=0, sticky="nsew")
            tab_frame.grid_rowconfigure(0, weight=1)
            tab_frame.grid_columnconfigure(0, weight=1)

            text_widget = tk.Text(
                tab_frame,
                bg=COLORS["panel"],
                fg=COLORS["text"],
                font=(MONO, 9),
                relief="flat",
                bd=0,
                padx=12,
                pady=8,
                wrap="none",
                state="disabled",
            )
            text_widget.grid(row=0, column=0, sticky="nsew")
            out_scroll = ttk.Scrollbar(tab_frame, orient="vertical", command=text_widget.yview, style="Struct.Vertical.TScrollbar")
            out_scroll.grid(row=0, column=1, sticky="ns")
            text_widget.configure(yscrollcommand=out_scroll.set)
            text_widget.tag_configure("success", foreground=COLORS["success"], font=(MONO, 9, "bold"))
            text_widget.tag_configure("error", foreground=COLORS["error"], font=(MONO, 9, "bold"))
            text_widget.tag_configure("heading", foreground=COLORS["deep_2"], font=(MONO, 9, "bold"))
            self.output_texts[tab_name] = text_widget
            self.output_tabs[tab_name] = tab_frame

        self._show_output_tab("Lexical")

    def _build_status_bar(self):
        bar = tk.Frame(self.root, bg=COLORS["deep"], height=30)
        bar.grid(row=3, column=0, sticky="ew")
        bar.grid_propagate(False)
        bar.grid_columnconfigure(0, weight=1)
        self.status_message = tk.Label(
            bar,
            text="Ready",
            bg=COLORS["deep"],
            fg="#D8F2F1",
            font=(FONT, 8),
            anchor="w",
        )
        self.status_message.grid(row=0, column=0, sticky="w", padx=14)
        self.status_result = tk.Label(
            bar,
            text="NOT COMPILED",
            bg=COLORS["deep"],
            fg="#A8D8D9",
            font=(FONT, 8, "bold"),
        )
        self.status_result.grid(row=0, column=1, sticky="e", padx=14)

    # ------------------------------------------------------------------
    # Editor behavior
    # ------------------------------------------------------------------

    def _scroll_editor(self, *args):
        self.editor.yview(*args)
        self.line_numbers.yview(*args)

    def _on_mousewheel(self, event):
        self.editor.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.line_numbers.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    def _on_editor_change(self, _event=None):
        self.is_dirty = True
        if any(state != "pending" for state in self.phase_state.values()):
            self._clear_results()
        self._refresh_line_numbers()
        self._highlight_source()
        self._update_cursor_status()
        self.status_message.configure(text="Source modified")

    def _refresh_line_numbers(self):
        line_count = int(self.editor.index("end-1c").split(".")[0])
        numbers = "\n".join(str(number) for number in range(1, line_count + 1))
        self.line_numbers.configure(state="normal")
        self.line_numbers.delete("1.0", "end")
        self.line_numbers.insert("1.0", numbers)
        self.line_numbers.configure(state="disabled")
        self.line_numbers.yview_moveto(self.editor.yview()[0])

    def _highlight_source(self):
        source = self.editor.get("1.0", "end-1c")
        for tag in ("keyword", "string", "number", "operator"):
            self.editor.tag_remove(tag, "1.0", "end")

        patterns = {
            "keyword": r"\b(?:PROGRAMME|FIN|CREATE|TABLE|INSERT|INTO|VALUES|SELECT|FROM|WHERE|INTEGER|REAL|String|string)\b",
            "string": r"'(?:[^'\n]*)'|’(?:[^’\n]*)’|‘(?:[^‘\n]*)‘",
            "number": r"\b\d+(?:\.\d+)?\b",
            "operator": r"!=|<=|>=|[=<>*]",
        }
        for tag, pattern in patterns.items():
            for match in re.finditer(pattern, source):
                start = f"1.0+{match.start()}c"
                end = f"1.0+{match.end()}c"
                self.editor.tag_add(tag, start, end)

    def _update_cursor_status(self):
        try:
            line, column = self.editor.index("insert").split(".")
            self.editor_info.configure(text=f"Ln {line}    Col {int(column) + 1}")
        except (tk.TclError, ValueError):
            pass

    # ------------------------------------------------------------------
    # File actions
    # ------------------------------------------------------------------

    def new_file(self):
        if self.is_dirty and not messagebox.askyesno("New file", "Discard the current unsaved changes?"):
            return
        self.editor.delete("1.0", "end")
        self.current_file = None
        self.is_dirty = False
        self._clear_results()
        self._refresh_line_numbers()
        self._highlight_source()
        self.status_message.configure(text="New source file")
        self.root.title("StructSQL Compiler - Untitled")

    def open_file(self):
        path = filedialog.askopenfilename(
            title="Open StructSQL source",
            filetypes=[("StructSQL source", "*.sql *.strsql *.txt"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            content = Path(path).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            content = Path(path).read_text(encoding="utf-8-sig")
        except OSError as error:
            messagebox.showerror("Open failed", str(error))
            return

        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", content)
        self.current_file = Path(path)
        self.is_dirty = False
        self._refresh_line_numbers()
        self._highlight_source()
        self._clear_results()
        self.status_message.configure(text=f"Opened: {self.current_file.name}")
        self.root.title(f"StructSQL Compiler - {self.current_file.name}")

    def save_file(self):
        if self.current_file is None:
            path = filedialog.asksaveasfilename(
                title="Save StructSQL source",
                defaultextension=".sql",
                filetypes=[("StructSQL source", "*.sql"), ("Text file", "*.txt"), ("All files", "*.*")],
            )
            if not path:
                return
            self.current_file = Path(path)
        try:
            self.current_file.write_text(self.editor.get("1.0", "end-1c"), encoding="utf-8")
        except OSError as error:
            messagebox.showerror("Save failed", str(error))
            return
        self.is_dirty = False
        self.status_message.configure(text=f"Saved: {self.current_file.name}")
        self.root.title(f"StructSQL Compiler - {self.current_file.name}")

    def _on_close(self):
        if self.is_dirty and not messagebox.askyesno("Exit", "There are unsaved changes. Exit anyway?"):
            return
        self.root.destroy()

    # ------------------------------------------------------------------
    # Compilation pipeline
    # ------------------------------------------------------------------

    def _clear_results(self):
        self.tokens = []
        for item in self.token_tree.get_children():
            self.token_tree.delete(item)
        for name in self.output_texts:
            self._set_output(name, "")
        for key in self.phase_state:
            self.phase_state[key] = "pending"
        self._refresh_pipeline()
        self.status_result.configure(text="NOT COMPILED", fg="#A8D8D9")
        self.status_message.configure(text="Ready")

    def compile_source(self):
        source = self.editor.get("1.0", "end-1c")
        if not source.strip():
            messagebox.showwarning("Empty source", "Write or open a StructSQL program first.")
            return

        self._clear_results()
        started_at = time.perf_counter()
        self.status_message.configure(text="Compilation in progress...")
        self.root.update_idletasks()
        errors_found = []

        # 1. Lexer
        lexer_start = time.perf_counter()
        try:
            lexer = Lexer(source)
            tokens = lexer.readalltokens()
            lexer_time = time.perf_counter() - lexer_start
            self.tokens = tokens
            self._populate_tokens(tokens)
            if lexer.reporter.has_errors():
                errors_found.extend(lexer.reporter.table_of_errors)
                self.phase_state["L"] = "error"
                self._refresh_pipeline()
                self._set_output("Lexical", self._format_errors(lexer.reporter.table_of_errors), "error")
                self._set_output("Errors", self._format_errors(lexer.reporter.table_of_errors), "error")
                self._finish_failed("LEXER", started_at)
                self._select_phase("L", "Lexical")
                return
            self.phase_state["L"] = "success"
            self._refresh_pipeline()
            self._set_output("Lexical", f"LEXER: SUCCESS\nRecognized tokens: {max(0, len(tokens) - 1)}\nExecution time: {lexer_time:.4f} s\n", "success")
        except Exception as error:
            self.phase_state["L"] = "error"
            self._refresh_pipeline()
            self._show_exception("Lexical", "LEXER", error)
            self._finish_failed("LEXER", started_at)
            self._select_phase("L", "Lexical")
            return

        # 2. Parser
        parser_start = time.perf_counter()
        try:
            parser = Parser(tokens)
            parser.parse()
            parser_time = time.perf_counter() - parser_start
            if parser.reporter.has_errors():
                errors_found.extend(parser.reporter.table_of_errors)
                self.phase_state["P"] = "error"
                self._refresh_pipeline()
                self._set_output("Syntax", self._format_errors(parser.reporter.table_of_errors), "error")
                self._set_output("Errors", self._format_errors(errors_found), "error")
                self._finish_failed("PARSER", started_at)
                self._select_phase("P", "Syntax")
                return
            self.phase_state["P"] = "success"
            self._refresh_pipeline()
            self._set_output("Syntax", f"PARSER: SUCCESS\nSyntax analysis completed.\nExecution time: {parser_time:.4f} s\n", "success")
        except Exception as error:
            self.phase_state["P"] = "error"
            self._refresh_pipeline()
            self._show_exception("Syntax", "PARSER", error)
            self._finish_failed("PARSER", started_at)
            self._select_phase("P", "Syntax")
            return

        # 3. Semantic analyzer
        semantic_start = time.perf_counter()
        try:
            semantic = SemanticAnalyzer(tokens)
            semantic.semantic_analysis()
            semantic_time = time.perf_counter() - semantic_start
            if semantic.reporter.has_errors():
                errors_found.extend(semantic.reporter.table_of_errors)
                self.phase_state["S"] = "error"
                self._refresh_pipeline()
                self._set_output("Semantic", self._format_errors(semantic.reporter.table_of_errors), "error")
                self._set_output("Errors", self._format_errors(errors_found), "error")
                self._fill_symbol_table(getattr(semantic, "symbol_table", {}))
                self._finish_failed("SEMANTIC", started_at)
                self._select_phase("S", "Semantic")
                return
            self.phase_state["S"] = "success"
            self._refresh_pipeline()
            self._set_output("Semantic", f"SEMANTIC: SUCCESS\nSemantic analysis completed.\nExecution time: {semantic_time:.4f} s\n", "success")
            self._fill_symbol_table(getattr(semantic, "symbol_table", {}))
        except Exception as error:
            self.phase_state["S"] = "error"
            self._refresh_pipeline()
            self._show_exception("Semantic", "SEMANTIC", error)
            self._finish_failed("SEMANTIC", started_at)
            self._select_phase("S", "Semantic")
            return

        # 4. Code generation. Capture its printed SELECT results so they appear in the GUI.
        codegen_start = time.perf_counter()
        try:
            codegen = CodeGenerator(tokens)
            captured_output = io.StringIO()
            with redirect_stdout(captured_output):
                codegen.execute()
            codegen_time = time.perf_counter() - codegen_start
            generated_text = captured_output.getvalue().strip()
            self.phase_state["C"] = "success"
            self._refresh_pipeline()
            codegen_report = "CODEGEN: SUCCESS\nCode generation and execution completed.\n"
            codegen_report += f"Execution time: {codegen_time:.4f} s\n"
            if generated_text:
                codegen_report += "\nProgram output:\n" + generated_text + "\n"
            else:
                codegen_report += "\nNo rows were printed by SELECT.\n"
            self._set_output("Execution", codegen_report, "success")
            self._set_output("Errors", "No errors found.\n", "success")
        except Exception as error:
            self.phase_state["C"] = "error"
            self._refresh_pipeline()
            self._show_exception("Execution", "CODEGEN", error)
            self._set_output("Errors", f"[CODEGEN] {type(error).__name__}: {error}\n", "error")
            self._finish_failed("CODEGEN", started_at)
            self._select_phase("C", "Execution")
            return

        # 5. End state
        total_time = time.perf_counter() - started_at
        self.phase_state["E"] = "success"
        self._refresh_pipeline()
        self.status_result.configure(text="COMPILATION SUCCESSFUL", fg="#61E0AB")
        self.status_message.configure(text=f"Compilation finished successfully in {total_time:.4f} s")
        self._set_output(
            "Execution",
            self.output_texts["Execution"].get("1.0", "end-1c")
            + f"\nTOTAL TIME: {total_time:.4f} s\nCOMPILATION SUCCESSFUL\n",
            "success",
        )
        self._show_output_tab("Execution")

    def _finish_failed(self, phase_name: str, started_at: float):
        total_time = time.perf_counter() - started_at
        self.status_result.configure(text=f"{phase_name} FAILED", fg="#FF9CA1")
        self.status_message.configure(text=f"Compilation stopped at {phase_name} • {total_time:.4f} s")

    def _show_exception(self, tab_name: str, phase_name: str, error: Exception):
        message = f"[{phase_name}] {type(error).__name__}: {error}\n"
        self._set_output(tab_name, message, "error")
        self._set_output("Errors", message, "error")

    def _format_errors(self, errors):
        if not errors:
            return "No errors found.\n"
        lines = ["COMPILATION ERRORS", "-" * 72]
        for error in errors:
            lines.append(str(error))
        return "\n".join(lines) + "\n"

    # ------------------------------------------------------------------
    # Results and stage display
    # ------------------------------------------------------------------

    def _populate_tokens(self, tokens):
        for item in self.token_tree.get_children():
            self.token_tree.delete(item)
        visible_tokens = [token for token in tokens if getattr(token, "type", "") != "EOF"]
        for index, token in enumerate(visible_tokens):
            value = getattr(token, "value", "")
            self.token_tree.insert(
                "",
                "end",
                values=(
                    getattr(token, "type", ""),
                    repr(value) if getattr(token, "type", "") == "STRING_LITERAL" else value,
                    getattr(token, "line", ""),
                    getattr(token, "column", ""),
                ),
                tags=("even" if index % 2 == 0 else "odd",),
            )

    def _fill_symbol_table(self, symbol_table):
        lines = ["SYMBOL TABLE", "=" * 72]
        if not symbol_table:
            lines.append("No tables declared.")
        else:
            for table_name, columns in symbol_table.items():
                lines.append(f"TABLE: {table_name}")
                lines.append(f"{'COLUMN':<22} {'TYPE':<16} {'SIZE':<10}")
                lines.append("-" * 52)
                for column in columns:
                    size = column.get("size")
                    lines.append(
                        f"{column.get('name', ''):<22} "
                        f"{column.get('type', ''):<16} "
                        f"{str(size) if size is not None else '-':<10}"
                    )
                lines.append("")
        self._set_output("Symbol Table", "\n".join(lines) + "\n")

    def _set_output(self, name: str, content: str, tag: str | None = None):
        widget = self.output_texts.get(name)
        if widget is None:
            return
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        if tag and content:
            widget.tag_add(tag, "1.0", "end")
        widget.configure(state="disabled")

    def _show_output_tab(self, name: str):
        self.active_output = name
        for tab_name, button in self.output_buttons.items():
            if tab_name == name:
                button.configure(bg=COLORS["teal"], fg="white")
            else:
                button.configure(bg=COLORS["mint"], fg=COLORS["deep_2"])
        # Tab frames all occupy the same cell; lift the selected one.
        self.output_tabs[name].tkraise()

    def _select_phase(self, key: str, tab_name: str):
        for phase, button in self.phase_buttons.items():
            active = phase == key
            state = self.phase_state.get(phase, "pending")
            if state == "error":
                bg = "#8E3941"
                fg = "white"
            elif active:
                bg = COLORS["teal"]
                fg = "white"
            elif state == "success":
                bg = COLORS["deep_3"]
                fg = "#D9FAE8"
            else:
                bg = COLORS["deep_2"]
                fg = "#E8FAFA"
            button.configure(bg=bg, fg=fg)
        self._show_output_tab(tab_name)

    def _refresh_pipeline(self):
        for key, label in self.step_labels.items():
            state = self.phase_state[key]
            if state == "success":
                label.configure(bg=COLORS["teal"], fg="white", highlightbackground=COLORS["teal"])
            elif state == "error":
                label.configure(bg=COLORS["error"], fg="white", highlightbackground=COLORS["error"])
            else:
                label.configure(bg=COLORS["deep_2"], fg="#C7E5E5", highlightbackground="#4D8188")
        # Refresh sidebar colors without changing the selected phase.
        for key, button in self.phase_buttons.items():
            state = self.phase_state[key]
            if state == "success":
                button.configure(bg=COLORS["deep_3"], fg="#D9FAE8")
            elif state == "error":
                button.configure(bg="#8E3941", fg="white")
            else:
                button.configure(bg=COLORS["deep_2"], fg="#E8FAFA")


if __name__ == "__main__":
    root = tk.Tk()
    app = StructSQLGUI(root)
    root.mainloop()
