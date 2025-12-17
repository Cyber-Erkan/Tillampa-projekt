__author__  = "Erik Ekryd"
__version__ = "1.0.0"
__email__   = "erik.ekryd@elev.ga.dbgy.se"


import tkinter as tk
from tkinter import ttk, messagebox
import csv
from pathlib import Path

CSV_PATH = Path("Characters.csv")

FIELDS = ["owned", "name", "character", "color", "type", "event", "sf", "standard"]
COLUMNS = ("Owned", "Name", "Character", "Color", "Type", "Event", "SF", "Standard")
CSV_HEADERS = ["Owned", "name", "character", "color", "type", "event", "sf", "standard"]

def main():             # Initializing Character Inventory With Buttons And Loading From CSV
    root = tk.Tk()
    root.title("Character Inventory")
    root.state("zoomed")
    
    # Create Treeview
    tree = ttk.Treeview(root, columns=COLUMNS, show="headings", height=20)
    for col in COLUMNS:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="w")
    tree.pack(fill="both", expand=True, padx=32, pady=0)
    
    # Buttons
    btn_frame = tk.Frame(root)
    btn_frame.pack(pady=16)
    
    tk.Button(btn_frame, text="Load CSV", command=lambda: load_from_csv(characters, tree)).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Add", command=lambda: add_character(root, characters, tree)).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Edit", command=lambda: edit_character(root, characters, tree)).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Delete", command=lambda: delete_character(characters, tree), bg="red", fg="white").pack(side="left", padx=5)
    tk.Button(btn_frame, text="Save CSV", command=lambda: save_to_csv(characters)).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Exit", command=root.quit).pack(side="left", padx=5)
    
    characters = []
    load_from_csv(characters, tree)
    root.mainloop()

def load_from_csv(characters, tree):            # Load Data From CSV
    """Load characters from CSV into list and Treeview."""
    characters.clear()
    
    if not CSV_PATH.exists():           # Check If Path Exists
        messagebox.showwarning("File not found", f"CSV file not found:\n{CSV_PATH}")
        return
    
    try:
        with CSV_PATH.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                characters.append({
                    "owned": row.get("owned") or row.get("owned", ""),
                    "name": row.get("name", ""),
                    "character": row.get("character", ""),
                    "color": row.get("color", ""),
                    "type": row.get("type", ""),
                    "event": row.get("event", ""),
                    "sf": row.get("sf", ""),
                    "standard": row.get("standard", "")
                })
        view_inventory(characters, tree)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to read CSV:\n{e}")


def save_to_csv(characters):         # Save Data To CVS
    try:
        with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writeheader()
            for ch in characters:
                writer.writerow({h: ch.get(FIELDS[i], "") for i, h in enumerate(CSV_HEADERS)})
        messagebox.showinfo("Saved", f"Data saved to:\n{CSV_PATH}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save CSV:\n{e}")


def view_inventory(characters, tree):           # View Inventory
    for item in tree.get_children():
        tree.delete(item)
    
    for idx, character in enumerate(characters):
        tree.insert("", "end", iid=str(idx), values=tuple(character.get(f, "") for f in FIELDS))


def create_entry_window(root, title, character=None):         # Edit Window
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry("400x300")
    
    entries = {}
    for idx, field in enumerate(FIELDS):
        tk.Label(win, text=field.capitalize() + ":").grid(row=idx, column=0, padx=5, pady=5, sticky="e")
        entry = tk.Entry(win)
        if character:
            entry.insert(0, character.get(field, ""))
        entry.grid(row=idx, column=1, padx=5, pady=5)
        entries[field] = entry
    
    return win, entries


def add_character(root, characters, tree):         # Add Character Data And Save To CVS
    win, entries = create_entry_window(root, "Add Character")
    
    def save():         # Save To CSV
        characters.append({f: e.get() for f, e in entries.items()})
        view_inventory(characters, tree)
        save_to_csv(characters)
        win.destroy()
    
    tk.Button(win, text="Save", command=save).grid(row=len(FIELDS), column=0, columnspan=2, pady=10)


def edit_character(root, characters, tree):         # Edit Character Data And Save To CVS
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No selection", "Please select a character to edit.")
        return
    
    try:
        index = int(selected[0])
        if index >= len(characters):
            raise ValueError("Invalid index")
    except (ValueError, IndexError):
        messagebox.showerror("Error", "Selected row is invalid.")
        return
    
    win, entries = create_entry_window(root, "Edit Character", characters[index])
    
    def save():         # Save To CSV
        for field, entry in entries.items():
            characters[index][field] = entry.get()
        view_inventory(characters, tree)
        save_to_csv(characters)
        win.destroy()
    
    tk.Button(win, text="Save Changes", command=save).grid(row=len(FIELDS), column=0, columnspan=2, pady=10)


def delete_character(characters, tree):         # Delete Character Data And Save To CVS
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No selection", "Please select a character to delete.")
        return
    
    try:
        index = int(selected[0])
        if index >= len(characters):
            raise ValueError("Invalid index")
        
        character_name = characters[index].get("name", "Unknown")
        if messagebox.askyesno("Confirm Delete", f"Delete '{character_name}'?"):
            del characters[index]
            view_inventory(characters, tree)
            save_to_csv(characters)
    except (ValueError, IndexError):
        messagebox.showerror("Error", "Selected row is invalid.")




if __name__ == "__main__":
    main()
