import os
import sys
import string
import json
import stat
from pathlib import Path
from datetime import datetime

CONFIG_FILE = Path(__file__).parent.resolve() / "config.json"

def load_config():
    defaults = {"left": str(Path.home()), "right": str(Path.home())}
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "left" not in data: data.update(defaults)
                return data
        except: return defaults
    return defaults

def save_config(data):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    except Exception as e: print(f"Błąd zapisu: {e}")

def get_drives():
    drives = [str(Path.home())]
    if sys.platform == "win32":
        drives.extend([f"{d}:\\" for d in string.ascii_uppercase if os.path.exists(f"{d}:\\")])
    else:
        drives.append("/")
    return list(set(drives))

def get_file_list(directory):
    items = []
    try:
        for entry in Path(directory).iterdir():
            try:
                stats = entry.stat()
                
                is_hidden = False
                is_system = False
                
                # Rozdzielenie atrybutów Ukrytych i Systemowych
                if sys.platform == "win32" and hasattr(stats, 'st_file_attributes'):
                    if stats.st_file_attributes & stat.FILE_ATTRIBUTE_HIDDEN:
                        is_hidden = True
                    if stats.st_file_attributes & stat.FILE_ATTRIBUTE_SYSTEM:
                        is_system = True
                else:
                    # Dla Linuksa/Maca (pliki zaczynające się od kropki)
                    is_hidden = entry.name.startswith('.')

                items.append({
                    "name": entry.name,
                    "ext": "" if entry.is_dir() else entry.suffix.upper(),
                    "is_dir": entry.is_dir(),
                    "is_hidden": is_hidden,
                    "is_system": is_system,
                    "size_bytes": stats.st_size,
                    "size": f"{stats.st_size // 1024} KB" if entry.is_file() else "<DIR>",
                    "date_raw": stats.st_mtime,
                    "date": datetime.fromtimestamp(stats.st_mtime).strftime('%Y-%m-%d %H:%M')
                })
            except: continue
    except: pass
    return items

def get_properties(path_str):
    p = Path(path_str)
    try:
        stats = p.stat()
        return {
            "Nazwa": p.name,
            "Lokalizacja": str(p.parent),
            "Typ": "Katalog" if p.is_dir() else f"Plik {p.suffix.upper()}",
            "Rozmiar": f"{stats.st_size} bajtów" if p.is_file() else "N/A",
            "Utworzono": datetime.fromtimestamp(stats.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
            "Zmodyfikowano": datetime.fromtimestamp(stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        }
    except Exception as e:
        return {"error": str(e)}

def open_file(path_obj):
    try:
        if sys.platform == "win32": os.startfile(str(path_obj))
        else: subprocess.call(['open' if sys.platform == 'darwin' else 'xdg-open', str(path_obj)])
    except: pass