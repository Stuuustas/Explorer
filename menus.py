import tkinter as tk

class TopMenu:
    def __init__(self, root, view_vars, refresh_cb):
        self.menubar = tk.Menu(root)
        
        view_menu = tk.Menu(self.menubar, tearoff=0)
        view_menu.add_checkbutton(label="Pokazuj Rozszerzenie", variable=view_vars['ext'], command=refresh_cb)
        view_menu.add_checkbutton(label="Pokazuj Rozmiar", variable=view_vars['size'], command=refresh_cb)
        view_menu.add_checkbutton(label="Pokazuj Datę", variable=view_vars['date'], command=refresh_cb)
        view_menu.add_separator()
        view_menu.add_checkbutton(label="Pokaż pliki ukryte", variable=view_vars['hidden'], command=refresh_cb)
        view_menu.add_checkbutton(label="Pokaż pliki systemowe", variable=view_vars['system'], command=refresh_cb)
        
        self.menubar.add_cascade(label="Widok", menu=view_menu)
        
        # Wykorzystujemy oryginalną metodę config okna głównego
        root.config(menu=self.menubar)

class BottomBar(tk.Frame):
    def __init__(self, master, cmds):
        super().__init__(master)
        self.pack(fill=tk.X, side=tk.BOTTOM)
        
        ops = [
            ("F5 Kopiuj", cmds['copy']), 
            ("F6 Przenieś", cmds['move']),
            ("F7 Nowy Folder", cmds['mkdir']), 
            ("F8 Usuń", cmds['delete'])
        ]
        
        for txt, cmd in ops:
            tk.Button(self, text=txt, command=cmd, relief="groove", padx=10, pady=5).pack(side=tk.LEFT, fill=tk.X, expand=True)