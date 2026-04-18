import tkinter as tk
from tkinter import messagebox, simpledialog
import shutil
import os
import sys
from pathlib import Path
import logic

# Schowek obsługuje teraz listy ścieżek
CLIPBOARD = {"paths": [], "action": None}

class ContextMenu:
    def __init__(self, pane):
        self.pane = pane
        self.menu = tk.Menu(pane, tearoff=0)
        
        self.menu.add_command(label="Kopiuj", command=self.copy_item)
        self.menu.add_command(label="Wytnij", command=self.cut_item)
        self.menu.add_command(label="Wklej", command=self.paste_item)
        self.menu.add_separator()
        self.menu.add_command(label="Zmień nazwę", command=self.rename_item)
        self.menu.add_command(label="Usuń", command=self.delete_item)
        self.menu.add_separator()
        self.menu.add_command(label="Nowy folder", command=self.new_folder)
        self.menu.add_command(label="Nowy plik tekstowy", command=self.new_file)
        self.menu.add_separator()
        self.menu.add_command(label="Właściwości", command=self.show_properties)

    def show(self, event):
        iid = self.pane.tree.identify_row(event.y)
        
        if iid:
            self.pane.tree.selection_set(iid)
            self.menu.entryconfig("Kopiuj", state="normal")
            self.menu.entryconfig("Wytnij", state="normal")
            self.menu.entryconfig("Zmień nazwę", state="normal")
            self.menu.entryconfig("Usuń", state="normal")
            self.menu.entryconfig("Właściwości", state="normal")
        else:
            for item in self.pane.tree.selection():
                self.pane.tree.selection_remove(item)
            self.menu.entryconfig("Kopiuj", state="disabled")
            self.menu.entryconfig("Wytnij", state="disabled")
            self.menu.entryconfig("Zmień nazwę", state="disabled")
            self.menu.entryconfig("Usuń", state="disabled")
            self.menu.entryconfig("Właściwości", state="disabled")
            
        if CLIPBOARD["paths"]:
            self.menu.entryconfig("Wklej", state="normal")
        else:
            self.menu.entryconfig("Wklej", state="disabled")
            
        self.menu.tk_popup(event.x_root, event.y_root)

    def get_selected_path(self):
        sel = self.pane.tree.selection()
        if not sel: return None
        val = self.pane.tree.item(sel[0])['values'][1] # Nazwa jest teraz w indeksie 1
        if val == "..": return None
        return self.pane.current_path / str(val)

    def _get_target_paths(self):
        """Zwraca zaznaczone checkboxami LUB podświetlony element"""
        paths = self.pane.get_checked_paths()
        if not paths:
            p = self.get_selected_path()
            if p: paths = [p]
        return paths

    def copy_item(self):
        paths = self._get_target_paths()
        if paths:
            CLIPBOARD["paths"] = paths
            CLIPBOARD["action"] = "copy"

    def cut_item(self):
        paths = self._get_target_paths()
        if paths:
            CLIPBOARD["paths"] = paths
            CLIPBOARD["action"] = "cut"

    def paste_item(self):
        if not CLIPBOARD["paths"]: return
        action = CLIPBOARD["action"]
        
        try:
            for src in CLIPBOARD["paths"]:
                if not src.exists(): continue
                dest = self.pane.current_path / src.name
                if action == "copy":
                    if src.is_dir(): shutil.copytree(src, dest)
                    else: shutil.copy2(src, dest)
                elif action == "cut":
                    shutil.move(str(src), str(dest))
            
            if action == "cut":
                CLIPBOARD["paths"] = [] 
                
            self.pane.refresh()
            
            # Wymuś odświeżenie drugiego panelu
            for pane in [self.pane.master.master.left, self.pane.master.master.right]:
                pane.refresh()
                
        except Exception as e:
            messagebox.showerror("Błąd", f"Operacja nie powiodła się:\n{e}")

    def rename_item(self):
        src = self.get_selected_path()
        if not src: return
        new_name = simpledialog.askstring("Zmień nazwę", "Podaj nową nazwę:", initialvalue=src.name)
        if new_name and new_name != src.name:
            try: src.rename(self.pane.current_path / new_name); self.pane.refresh()
            except Exception as e: messagebox.showerror("Błąd", str(e))

    def delete_item(self):
        paths = self._get_target_paths()
        if not paths: return

        msg = f"Usunąć {len(paths)} element(ów) na stałe?" if len(paths) > 1 else f"Usunąć na stałe:\n{paths[0].name}?"
        if messagebox.askyesno("Usuń", msg):
            try:
                for src in paths:
                    if src.is_dir(): shutil.rmtree(src)
                    else: src.unlink()
                self.pane.refresh()
            except Exception as e: messagebox.showerror("Błąd", str(e))

    def new_folder(self):
        name = simpledialog.askstring("Nowy folder", "Podaj nazwę folderu:")
        if name:
            try: (self.pane.current_path / name).mkdir(); self.pane.refresh()
            except Exception as e: messagebox.showerror("Błąd", str(e))

    def new_file(self):
        name = simpledialog.askstring("Nowy plik", "Nazwa pliku (np. txt):")
        if name:
            try: (self.pane.current_path / name).touch(); self.pane.refresh()
            except Exception as e: messagebox.showerror("Błąd", str(e))

    def show_properties(self):
        src = self.get_selected_path()
        if not src: return
        if sys.platform == "win32":
            try:
                import ctypes; from ctypes import wintypes
                class SHELLEXECUTEINFO(ctypes.Structure):
                    _fields_ = [("cbSize", wintypes.DWORD), ("fMask", wintypes.ULONG), ("hwnd", wintypes.HWND), ("lpVerb", wintypes.LPCWSTR), ("lpFile", wintypes.LPCWSTR), ("lpParameters", wintypes.LPCWSTR), ("lpDirectory", wintypes.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", wintypes.HINSTANCE), ("lpIDList", ctypes.c_void_p), ("lpClass", wintypes.LPCWSTR), ("hkeyClass", wintypes.HKEY), ("dwHotKey", wintypes.DWORD), ("hIcon", wintypes.HANDLE), ("hProcess", wintypes.HANDLE)]
                sei = SHELLEXECUTEINFO(); sei.cbSize = ctypes.sizeof(sei); sei.fMask = 0x0000000C; sei.lpVerb = "properties"; sei.lpFile = str(src); sei.nShow = 1
                ctypes.windll.shell32.ShellExecuteExW(ctypes.byref(sei))
                return
            except: pass