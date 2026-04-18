import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkfont
from pathlib import Path
import shutil
import logic
from context_menu import ContextMenu

class FilePane(ttk.Frame):
    # ZMIANA: Przyjmujemy view_vars jako argument
    def __init__(self, master, initial_path, on_change_cb, view_vars):
        super().__init__(master)
        self.current_path = Path(initial_path) if Path(initial_path).exists() else Path.home()
        self.on_change = on_change_cb
        
        self.current_items = []
        self.sort_col = "is_dir"
        self.sort_reverse = False

        # Pobieranie zmiennych z głównego menu
        self.show_ext_var = view_vars['ext']
        self.show_size_var = view_vars['size']
        self.show_date_var = view_vars['date']
        self.show_hidden_var = view_vars['hidden']
        self.show_system_var = view_vars['system']

        self._drag_data = None 

        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        nav_frame = tk.Frame(self)
        nav_frame.pack(fill=tk.X, padx=2, pady=2)

        ttk.Button(nav_frame, text="⬅", width=3, command=self.go_up).pack(side=tk.LEFT)
        
        self.drives_cb = ttk.Combobox(nav_frame, values=logic.get_drives(), width=6, state="readonly")
        if logic.get_drives(): self.drives_cb.set(logic.get_drives()[0])
        self.drives_cb.pack(side=tk.LEFT, padx=2)
        self.drives_cb.bind("<<ComboboxSelected>>", lambda e: self.navigate_to(self.drives_cb.get()))

        self.path_var = tk.StringVar(value=str(self.current_path))
        self.entry = ttk.Entry(nav_frame, textvariable=self.path_var)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind('<Return>', lambda e: self.navigate_to(self.path_var.get()))

        filter_frame = tk.Frame(self)
        filter_frame.pack(fill=tk.X, padx=2, pady=2)
        
        tk.Label(filter_frame, text="🔍 Szukaj:", fg="gray").pack(side=tk.LEFT)
        self.filter_var = tk.StringVar()
        self.filter_entry = ttk.Entry(filter_frame, textvariable=self.filter_var)
        self.filter_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.filter_var.trace_add("write", lambda *args: self.apply_filters())

        # (Usunięto stare Checkboxy z tego miejsca)

        self.tree = ttk.Treeview(self, columns=("chk", "n", "e", "s", "d"), show="headings")
        self.tree.heading("chk", text="☑")
        self.tree.heading("n", text="Nazwa ↕", command=lambda: self.sort_by("name"))
        self.tree.heading("e", text="Typ ↕", command=lambda: self.sort_by("ext"))
        self.tree.heading("s", text="Rozmiar ↕", command=lambda: self.sort_by("size_bytes"))
        self.tree.heading("d", text="Data ↕", command=lambda: self.sort_by("date_raw"))
        self.tree.column("chk", width=30, stretch=False, anchor="center")
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        self.ctx_menu = ContextMenu(self)
        
        self.tree.bind("<Double-1>", self.on_double_click)
        self.tree.bind("<Button-3>", self.ctx_menu.show)
        self.tree.bind("<ButtonRelease-1>", self.on_click_checkbox)
        
        self.tree.bind("<ButtonPress-1>", self.on_drag_start)
        self.tree.bind("<B1-Motion>", self.on_drag_motion)
        self.tree.bind("<ButtonRelease-1>", self.on_drag_release, add="+")

    def on_click_checkbox(self, event):
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column == "#1": 
                iid = self.tree.identify_row(event.y)
                if iid:
                    val = self.tree.item(iid, "values")
                    if val[1] != "..": 
                        new_val = "☑" if val[0] == "☐" else "☐"
                        self.tree.set(iid, "chk", new_val)

    def get_checked_paths(self):
        checked = []
        for item in self.tree.get_children():
            val = self.tree.item(item, "values")
            if val[0] == "☑":
                checked.append(self.current_path / val[1])
        return checked

    def on_drag_start(self, event):
        iid = self.tree.identify_row(event.y)
        if iid:
            val = self.tree.item(iid)['values'][1]
            if val != "..":
                self._drag_data = val
                return
        self._drag_data = None

    def on_drag_motion(self, event):
        if self._drag_data:
            self.tree.config(cursor="hand2")

    def on_drag_release(self, event):
        self.tree.config(cursor="") 
        if not self._drag_data: return
        
        target_widget = self.winfo_containing(event.x_root, event.y_root)
        if isinstance(target_widget, ttk.Treeview) and target_widget != self.tree:
            dest_pane = target_widget.master 
            if hasattr(dest_pane, 'current_path'):
                paths_to_move = self.get_checked_paths()
                dragged_path = self.current_path / str(self._drag_data)
                if dragged_path not in paths_to_move:
                    paths_to_move = [dragged_path]

                if not paths_to_move: return

                msg = f"Przenieść {len(paths_to_move)} element(ów)?" if len(paths_to_move) > 1 else f"Przenieść: '{paths_to_move[0].name}'?"
                if messagebox.askyesno("Przenoszenie", msg):
                    try:
                        for src_path in paths_to_move:
                            shutil.move(str(src_path), str(dest_pane.current_path))
                        self.refresh()
                        dest_pane.refresh()
                    except Exception as e:
                        messagebox.showerror("Błąd", str(e))
                        
        self._drag_data = None 

    def update_columns(self):
        visible_cols = ["chk", "n"] 
        if self.show_ext_var.get(): visible_cols.append("e")
        if self.show_size_var.get(): visible_cols.append("s")
        if self.show_date_var.get(): visible_cols.append("d")
        self.tree["displaycolumns"] = visible_cols
        self.auto_resize_columns()

    def auto_resize_columns(self):
        font = tkfont.nametofont("TkDefaultFont")
        visible_cols = self.tree.cget("displaycolumns")
        
        if not visible_cols or "#all" in str(visible_cols):
            visible_cols = self.tree["columns"]

        for col in visible_cols:
            if col == "#all" or col == "chk": continue 
            header_text = self.tree.heading(col, "text")
            max_width = font.measure(header_text) + 30 
            for item in self.tree.get_children():
                cell_value = str(self.tree.set(item, col))
                cell_width = font.measure(cell_value) + 30
                if cell_width > max_width: max_width = cell_width
            if max_width > 400: max_width = 400
            if max_width < 70: max_width = 70
            self.tree.column(col, width=max_width)

    def go_up(self):
        self.navigate_to(self.current_path.parent)

    def sort_by(self, col):
        if self.sort_col == col: self.sort_reverse = not self.sort_reverse
        else: self.sort_col = col; self.sort_reverse = False
        self.apply_filters()

    def refresh(self):
        self.current_items = logic.get_file_list(self.current_path)
        self.path_var.set(str(self.current_path))
        self.apply_filters()
        self.on_change()

    def apply_filters(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        
        query = self.filter_var.get().lower()
        show_system = self.show_system_var.get()
        show_hidden = self.show_hidden_var.get()
        
        filtered = []
        for item in self.current_items:
            if item.get('is_system', False):
                if not show_system:
                    continue
            elif item.get('is_hidden', False):
                if not show_hidden:
                    continue
                
            if query in item['name'].lower():
                filtered.append(item)
                
        filtered.sort(key=lambda x: (not x['is_dir'], x[self.sort_col]), reverse=self.sort_reverse)

        self.tree.insert("", "end", values=("", "..", "UP", "Wstecz", ""))
        for item in filtered:
            self.tree.insert("", "end", values=("☐", item['name'], item['ext'], item['size'], item['date']))
        self.auto_resize_columns()

    def navigate_to(self, new_path):
        p = Path(new_path)
        if p.is_dir():
            self.current_path = p
            self.filter_var.set("") 
            self.refresh()

    def on_double_click(self, event):
        sel = self.tree.selection()
        if not sel: return
        val = self.tree.item(sel[0])['values'][1]
        if val == "..": self.go_up()
        else:
            target = self.current_path / str(val)
            if target.is_dir(): self.navigate_to(target)
            else: logic.open_file(target)