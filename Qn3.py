import os
import json
import tkinter as tk
from tkinter import ttk, messagebox


# =====================================================================
# 1. DATA STORAGE & CRUD LOGIC LAYER
# =====================================================================

class LibraryManager:
    """Manages the JSON data lifecycle and core dictionary/list records."""

    def __init__(self, filename="library_data.json"):
        self.filename = filename
        self.books = []  # List containing book dictionaries
        self.load_from_file()

    def load_from_file(self):
        """Loads book records from a JSON file. Fallback to empty if missing."""
        if not os.path.exists(self.filename):
            self.books = []
            return
        try:
            with open(self.filename, 'r', encoding='utf-8') as file:
                self.books = json.load(file)
        except json.JSONDecodeError:
            messagebox.showerror("File Error", "The data file is corrupted. Starting with an empty database.")
            self.books = []

    def save_to_file(self):
        """Saves current state of the books list to the JSON file."""
        try:
            with open(self.filename, 'w', encoding='utf-8') as file:
                json.dump(self.books, file, indent=4)
        except IOError as e:
            messagebox.showerror("IO Error", f"Failed to preserve database: {e}")

    def add_book(self, book_id, title, author, year):
        """Creates a new record dictionary and adds it to our database."""
        # Check for unique Book ID constraint
        if any(b['id'] == book_id for b in self.books):
            raise KeyError(f"Book ID '{book_id}' already exists.")

        new_book = {
            "id": book_id,
            "title": title,
            "author": author,
            "year": year
        }
        self.books.append(new_book)
        self.save_to_file()

    def delete_book(self, book_id):
        """Finds a book dictionary by its ID and eliminates it from the list."""
        for book in self.books:
            if book['id'] == book_id:
                self.books.remove(book)
                self.save_to_file()
                return True
        return False

    def search_books(self, query):
        """Filters list elements matching titles, authors, or IDs."""
        query = query.lower().strip()
        if not query:
            return self.books

        results = []
        for book in self.books:
            if (query in book['id'].lower() or
                    query in book['title'].lower() or
                    query in book['author'].lower() or
                    query in str(book['year'])):
                results.append(book)
        return results


# =====================================================================
# 2. PRESENTATION LAYER (Tkinter Desktop GUI Architecture)
# =====================================================================

class LibraryApp(tk.Tk):
    def __init__(self, backend):
        super().__init__()
        self.backend = backend

        # Shell Configuration
        self.title("Library Inventory Registry Management System")
        self.geometry("850x550")
        self.resizable(False, False)

        # Applying Modern Styling Themes
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TLabel", font=("Helvetica", 10))
        self.style.configure("Header.TLabel", font=("Helvetica", 15, "bold"), foreground="#2e5a88")
        self.style.configure("TButton", font=("Helvetica", 10, "bold"), background="#2e5a88", foreground="white")
        self.style.map("TButton", background=[("active", "#1c3b5b")])

        # Master Panel Matrix Setup
        self.main_layout = ttk.PanedWindow(self, orient="horizontal")
        self.main_layout.pack(fill="both", expand=True, padx=15, pady=15)

        # Left Column Frame: Operational Inputs Forms
        self.left_panel = ttk.Frame(self.main_layout, padding=10)
        self.main_layout.add(self.left_panel, weight=1)

        # Right Column Frame: Visual Grid Registry Table view
        self.right_panel = ttk.Frame(self.main_layout, padding=10)
        self.main_layout.add(self.right_panel, weight=2)

        self.setup_left_panel()
        self.setup_right_panel()
        self.refresh_grid_display()

    def setup_left_panel(self):
        """Builds all operational creation fields and action buttons."""
        ttk.Label(self.left_panel, text="Manage Registry Books", style="Header.TLabel").pack(anchor="w", pady=10)

        form_frame = ttk.LabelFrame(self.left_panel, text=" Catalog Entry Metadata Fields ", padding=10)
        form_frame.pack(fill="x", expand=False, pady=5)

        # Form Entries
        ttk.Label(form_frame, text="Unique Book ID:").pack(anchor="w", pady=2)
        self.id_entry = ttk.Entry(form_frame)
        self.id_entry.pack(fill="x", pady=2)

        ttk.Label(form_frame, text="Volume Title:").pack(anchor="w", pady=2)
        self.title_entry = ttk.Entry(form_frame)
        self.title_entry.pack(fill="x", pady=2)

        ttk.Label(form_frame, text="Primary Author:").pack(anchor="w", pady=2)
        self.author_entry = ttk.Entry(form_frame)
        self.author_entry.pack(fill="x", pady=2)

        ttk.Label(form_frame, text="Year Published:").pack(anchor="w", pady=2)
        self.year_entry = ttk.Entry(form_frame)
        self.year_entry.pack(fill="x", pady=2)

        # Operational Control Execution Bindings
        ttk.Button(self.left_panel, text="➕ Commit Book into Archive", command=self.execute_add_book).pack(fill="x",
                                                                                                           pady=15)

        # Danger zone utilities
        danger_frame = ttk.LabelFrame(self.left_panel, text=" Administrative Tools ", padding=10)
        danger_frame.pack(fill="x", side="bottom", pady=10)
        ttk.Button(danger_frame, text="🗑️ Delete Selection Record", command=self.execute_delete_book,
                   style="Danger.TButton").pack(fill="x")
        self.style.configure("Danger.TButton", font=("Helvetica", 10, "bold"), background="#b71c1c", foreground="white")
        self.style.map("Danger.TButton", background=[("active", "#7f0000")])

    def setup_right_panel(self):
        """Sets up live interactive search query indexing frames and data spreadsheet structures."""
        # Live Filter Panel
        search_frame = ttk.Frame(self.right_panel)
        search_frame.pack(fill="x", pady=5)
        ttk.Label(search_frame, text="🔍 Query Filter Index: ").pack(side="left")

        self.search_entry = ttk.Entry(search_frame)
        self.search_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.search_entry.bind("<KeyRelease>", lambda event: self.refresh_grid_display())

        # Main Table Registry Spreadsheet Frame Container
        cols = ("Book ID", "Book Title", "Author String", "Year Published")
        self.grid = ttk.Treeview(self.right_panel, columns=cols, show="headings")

        # Formatting Grid columns dimensions
        self.grid.heading("Book ID", text="Book ID")
        self.grid.column("Book ID", width=90, anchor="center")
        self.grid.heading("Book Title", text="Book Title")
        self.grid.column("Book Title", width=220, anchor="w")
        self.grid.heading("Author String", text="Author String")
        self.grid.column("Author String", width=160, anchor="w")
        self.grid.heading("Year Published", text="Year Published")
        self.grid.column("Year Published", width=100, anchor="center")

        # Scrollbars Integration binding
        scroll = ttk.Scrollbar(self.right_panel, orient="vertical", command=self.grid.yview)
        self.grid.configure(yscrollcommand=scroll.set)

        self.grid.pack(side="left", fill="both", expand=True, pady=10)
        scroll.pack(side="right", fill="y", pady=10)

    def refresh_grid_display(self):
        """Wipes the spreadsheet representation and recreates it using filtered or complete data models."""
        self.grid.delete(*self.grid.get_children())
        query = self.search_entry.get()

        for book in self.backend.search_books(query):
            self.grid.insert("", "end", values=(book['id'], book['title'], book['author'], book['year']))

    def execute_add_book(self):
        """Validates entry states, intercepts processing faults, and builds a book resource row."""
        b_id = self.id_entry.get().strip()
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        year_str = self.year_entry.get().strip()

        # Input Sanitization Checks
        if not b_id or not title or not author or not year_str:
            messagebox.showwarning("Input Missing", "All inventory fields are required.")
            return

        try:
            year = int(year_str)
            if year < 0 or year > 2026:  # Dynamic processing domain constraint
                raise ValueError
        except ValueError:
            messagebox.showerror("Validation Error", "Year Published field must be a valid calendar year number.")
            return

        try:
            self.backend.add_book(b_id, title, author, year)
            messagebox.showinfo("Success", f"'{title}' successfully logged into library ledger.")

            # Wiping old input text strings cleanly
            self.id_entry.delete(0, tk.END)
            self.title_entry.delete(0, tk.END)
            self.author_entry.delete(0, tk.END)
            self.year_entry.delete(0, tk.END)
            self.refresh_grid_display()
        except KeyError as err:
            messagebox.showerror("Duplicate Constraint Fault", str(err).replace("'", ""))

    def execute_delete_book(self):
        """Processes targeted structural deletion execution requests."""
        selected_row = self.grid.selection()
        if not selected_row:
            messagebox.showwarning("Selection Missing",
                                   "Please click on a row item inside the sheet to target for elimination.")
            return

        target_id = self.grid.item(selected_row[0])['values'][0]
        confirm = messagebox.askyesno("Confirm Removal",
                                      f"Are you absolutely certain you want to remove item ID: {target_id} from tracking archive?")

        if confirm:
            if self.backend.delete_book(str(target_id)):
                messagebox.showinfo("Purged", "Inventory tracking entry terminated successfully.")
                self.refresh_grid_display()
            else:
                messagebox.showerror("Error", "Target metadata instance not located inside active state arrays.")


# =====================================================================
# 3. CONTEXT BOOTSTRAP INITIALIZATION
# =====================================================================
if __name__ == "__main__":
    engine_logic = LibraryManager()
    app = LibraryApp(engine_logic)
    app.mainloop()