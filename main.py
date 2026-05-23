import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import sqlite3
import os
import re

class ContactBookApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Contact Book - Simple CRUD")
        self.root.geometry("600x450")
        
       
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_name = os.path.join(base_dir, "contacts.db")
        self.init_db()

     
        self.id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.country_code_var = tk.StringVar(value="+91")
        self.phone_var = tk.StringVar()

        self.setup_ui()
        self.fetch_data()

    def init_db(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def setup_ui(self):
        # Frame for Input
        input_frame = tk.Frame(self.root, bd=2, relief=tk.RIDGE)
        input_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        # Labels and Entries
        tk.Label(input_frame, text="Name:").grid(row=0, column=0, padx=10, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.name_var).grid(row=0, column=1, padx=10, pady=5)

        tk.Label(input_frame, text="Email (user@mail.com):").grid(row=1, column=0, padx=10, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.email_var).grid(row=1, column=1, padx=10, pady=5)

        tk.Label(input_frame, text="Phone (10 digits):").grid(row=2, column=0, padx=10, pady=5, sticky=tk.W)
        
        phone_frame = tk.Frame(input_frame)
        phone_frame.grid(row=2, column=1, padx=10, pady=5, sticky=tk.W)
        
        country_codes = ["+1", "+44", "+91", "+61", "+81", "+49"]
        cc_dropdown = ttk.Combobox(phone_frame, textvariable=self.country_code_var, values=country_codes, width=5)
        cc_dropdown.pack(side=tk.LEFT, padx=(0, 5))
        
        tk.Entry(phone_frame, textvariable=self.phone_var, width=15).pack(side=tk.LEFT)

       
        btn_frame = tk.Frame(input_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)

        tk.Button(btn_frame, text="Add", command=self.add_record, width=8).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Update", command=self.update_record, width=8).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_record, width=8).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_fields, width=8).grid(row=0, column=3, padx=5)

        list_frame = tk.Frame(self.root, bd=2, relief=tk.RIDGE)
        list_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        scroll_y = tk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.tree = ttk.Treeview(list_frame, columns=("ID", "Name", "Email", "Phone"), show="headings", yscrollcommand=scroll_y.set)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_y.config(command=self.tree.yview)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Email", text="Email")
        self.tree.heading("Phone", text="Phone")

        self.tree.column("ID", width=30)
        self.tree.column("Name", width=150)
        self.tree.column("Email", width=200)
        self.tree.column("Phone", width=100)

        self.tree.bind("<ButtonRelease-1>", self.get_cursor)

    def execute_query(self, query, parameters=()):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(query, parameters)
        conn.commit()
        conn.close()

    def fetch_data(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM contacts")
        rows = cursor.fetchall()
        
        
        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in rows:
            self.tree.insert("", tk.END, values=row)
            
        conn.close()

    def validate_inputs(self, email, phone):
        email_regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        if not re.match(email_regex, email):
            messagebox.showerror("Validation Error", "Invalid Email Format.\nPlease use user@domain.com")
            return False
            
        phone_regex = r"^\d{10}$"
        if not re.match(phone_regex, phone):
            messagebox.showerror("Validation Error", "Invalid Phone Number.\nPlease enter exactly 10 digits.")
            return False
            
        return True

    def add_record(self):
        name = self.name_var.get()
        email = self.email_var.get()
        phone_num = self.phone_var.get()
        country_code = self.country_code_var.get()

        if name == "" or email == "" or phone_num == "":
            messagebox.showerror("Error", "All fields are required!")
            return

        if not self.validate_inputs(email, phone_num):
            return

        full_phone = f"{country_code} {phone_num}"
        self.execute_query("INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)", (name, email, full_phone))
        messagebox.showinfo("Success", "Record Added Successfully")
        self.clear_fields()
        self.fetch_data()

    def update_record(self):
        record_id = self.id_var.get()
        name = self.name_var.get()
        email = self.email_var.get()
        phone_num = self.phone_var.get()
        country_code = self.country_code_var.get()

        if not record_id:
            messagebox.showerror("Error", "Please select a record to update")
            return

        if name == "" or email == "" or phone_num == "":
            messagebox.showerror("Error", "All fields are required!")
            return

        if not self.validate_inputs(email, phone_num):
            return

        full_phone = f"{country_code} {phone_num}"
        self.execute_query("UPDATE contacts SET name=?, email=?, phone=? WHERE id=?", (name, email, full_phone, record_id))
        messagebox.showinfo("Success", "Record Updated Successfully")
        self.clear_fields()
        self.fetch_data()

    def delete_record(self):
        record_id = self.id_var.get()

        if not record_id:
            messagebox.showerror("Error", "Please select a record to delete")
            return

        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this record?")
        if confirm:
            self.execute_query("DELETE FROM contacts WHERE id=?", (record_id,))
            messagebox.showinfo("Success", "Record Deleted Successfully")
            self.clear_fields()
            self.fetch_data()

    def clear_fields(self):
        self.id_var.set("")
        self.name_var.set("")
        self.email_var.set("")
        self.phone_var.set("")

    def get_cursor(self, event):
        cursor_row = self.tree.focus()
        contents = self.tree.item(cursor_row)
        row = contents.get('values')

        if row:
            self.id_var.set(row[0])
            self.name_var.set(row[1])
            self.email_var.set(row[2])
            
            # Extract country code and phone if stored as "+91 9876543210"
            full_phone = str(row[3])
            if " " in full_phone:
                cc, num = full_phone.split(" ", 1)
                self.country_code_var.set(cc)
                self.phone_var.set(num)
            else:
                self.phone_var.set(full_phone)


if __name__ == "__main__":
    root = tk.Tk()
    app = ContactBookApp(root)
    root.mainloop()
