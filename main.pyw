import sys
import os
import ctypes

def is_admin():
    try: return ctypes.windll.shell32.IsUserAnAdmin()
    except: return False

if not is_admin():
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{__file__}"', None, 1)
    sys.exit()

import tkinter as tk
from tkinter import ttk
import logic
from gui_components import FilePane
from menus import TopMenu, BottomBar # NOWOŚĆ: Import z nowego pliku

class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python Total Commander - Administrator")
        self.geometry("1100x650")
        
        # POPRAWKA BŁĘDU: Zmieniono nazwę zmiennej na app_config
        self.app_config = logic.load_config()
        
        style = ttk.Style()
        style.theme_use("clam")

        self.view_vars = {
            'ext': tk.BooleanVar(value=True),
            'size': tk.BooleanVar(value=True),
            'date': tk.BooleanVar(value=True),
            'hidden': tk.BooleanVar(value=False),
            'system': tk.BooleanVar(value=False)
        }

        # Inicjalizacja górnego paska (kod siedzi w menus.py)
        TopMenu(self, self.view_vars, self.refresh_all_views)

        self.main_container = tk.Frame(self)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.main_container.columnconfigure(0, weight=1, uniform="half")
        self.main_container.columnconfigure(1, weight=1, uniform="half")
        self.main_container.rowconfigure(0, weight=1)

        self.left = FilePane(self.main_container, self.app_config['left'], self.trigger_save, self.view_vars)
        self.left.grid(row=0, column=0, sticky="nsew", padx=(0, 2))

        self.right = FilePane(self.main_container, self.app_config['right'], self.trigger_save, self.view_vars)
        self.right.grid(row=0, column=1, sticky="nsew", padx=(2, 0))

        # Inicjalizacja dolnego paska (kod siedzi w menus.py)
        cmds = {
            'copy': self.op_copy,
            'move': self.op_move,
            'mkdir': self.op_mkdir,
            'delete': self.op_delete
        }
        BottomBar(self, cmds)
        
        self.bind_keys()
        self.protocol("WM_DELETE_WINDOW", self.on_exit)

    def refresh_all_views(self):
        if hasattr(self, 'left') and hasattr(self, 'right'):
            self.left.update_columns()
            self.left.apply_filters()
            self.right.update_columns()
            self.right.apply_filters()

    def bind_keys(self):
        self.bind('<F5>', lambda e: self.op_copy())
        self.bind('<F6>', lambda e: self.op_move())
        self.bind('<F7>', lambda e: self.op_mkdir())
        self.bind('<F8>', lambda e: self.op_delete())

    def get_active_panes(self):
        f = self.focus_get()
        if f and str(self.right) in str(f): return self.right, self.left
        return self.left, self.right

    def op_copy(self):
        src, dst = self.get_active_panes()
        src.ctx_menu.copy_item()
        dst.ctx_menu.paste_item()

    def op_move(self):
        src, dst = self.get_active_panes()
        src.ctx_menu.cut_item()
        dst.ctx_menu.paste_item()

    def op_mkdir(self):
        src, _ = self.get_active_panes()
        src.ctx_menu.new_folder()

    def op_delete(self):
        src, _ = self.get_active_panes()
        src.ctx_menu.delete_item()

    def trigger_save(self):
        if hasattr(self, 'left') and hasattr(self, 'right'):
            self.app_config['left'] = str(self.left.current_path)
            self.app_config['right'] = str(self.right.current_path)
            logic.save_config(self.app_config)

    def on_exit(self):
        self.trigger_save()
        self.destroy()

if __name__ == "__main__":
    app = MainApp()
    app.mainloop()