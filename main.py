
import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os

FILE = "students.csv"
FIELDS = ["ID", "Name", "Age", "Course"]

# Create CSV only if it does not exist
if not os.path.exists(FILE) or os.path.getsize(FILE) == 0:
    with open(FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()

# Main window
root = tk.Tk()
root.title("Student Management System")
root.geometry("1000x700")
root.minsize(850, 600)
root.configure(bg="#f2f4f8")

# Heading
tk.Label(
    root,
    text="Student Management System",
    font=("Arial", 24, "bold"),
    bg="#f2f4f8",
    fg="#263238"
).pack(pady=12)

# Dashboard
total_label = tk.Label(
    root,
    text="Total Students: 0",
    font=("Arial", 14, "bold"),
    bg="#dbeafe",
    fg="#1e40af",
    padx=20,
    pady=8
)
total_label.pack(pady=5)

# Input fields
form = tk.Frame(root, bg="#f2f4f8")
form.pack(pady=8)

def create_field(label, row):
    tk.Label(
        form,
        text=label,
        font=("Arial", 12),
        bg="#f2f4f8"
    ).grid(row=row, column=0, padx=10, pady=5, sticky="w")

    entry = tk.Entry(form, font=("Arial", 12), width=28)
    entry.grid(row=row, column=1, padx=10, pady=5)
    return entry

id_entry = create_field("Student ID:", 0)
name_entry = create_field("Student Name:", 1)
age_entry = create_field("Age:", 2)
course_entry = create_field("Course:", 3)

# Table
table_frame = tk.Frame(root)
table_frame.pack(padx=20, pady=10, fill="both", expand=True)

columns = ("ID", "Name", "Age", "Course")

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=10
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=200, anchor="center")

tree.pack(fill="both", expand=True)

# Read records
def get_records():
    with open(FILE, "r", newline="") as f:
        return list(csv.DictReader(f))

# Save records
def save_records(records):
    with open(FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)

# Display records
def load_students():
    for item in tree.get_children():
        tree.delete(item)

    try:
        records = get_records()
        for row in records:
            tree.insert(
                "",
                "end",
                values=(row["ID"], row["Name"],
                        row["Age"], row["Course"])
            )

        total_label.config(
            text=f"Total Students: {len(records)}"
        )

    except Exception as e:
        messagebox.showerror("Error", str(e))

# Clear fields
def clear_fields():
    for entry in (id_entry, name_entry, age_entry, course_entry):
        entry.delete(0, tk.END)

    tree.selection_remove(tree.selection())

# Validation
def validate_fields():
    student_id = id_entry.get().strip()
    name = name_entry.get().strip()
    age = age_entry.get().strip()
    course = course_entry.get().strip()

    if not student_id or not name or not age or not course:
        messagebox.showwarning(
            "Validation Error",
            "Please fill all fields."
        )
        return None

    if not age.isdigit() or int(age) <= 0:
        messagebox.showwarning(
            "Invalid Age",
            "Age must be a positive number."
        )
        return None

    return student_id, name, age, course

# Add student
def add_student():
    data = validate_fields()
    if data is None:
        return

    student_id, name, age, course = data
    records = get_records()

    if any(row["ID"] == student_id for row in records):
        messagebox.showerror(
            "Duplicate ID",
            "This Student ID already exists."
        )
        return

    records.append({
        "ID": student_id,
        "Name": name,
        "Age": age,
        "Course": course
    })

    save_records(records)
    load_students()
    clear_fields()
    messagebox.showinfo("Success", "Student added successfully!")

# Select table row
def select_student(event=None):
    selected = tree.selection()
    if not selected:
        return

    values = tree.item(selected[0], "values")

    for entry, value in zip(
        (id_entry, name_entry, age_entry, course_entry), values
    ):
        entry.delete(0, tk.END)
        entry.insert(0, value)

tree.bind("<<TreeviewSelect>>", select_student)

# Search student
def search_student():
    student_id = id_entry.get().strip()

    if not student_id:
        messagebox.showwarning("Input Required", "Enter Student ID.")
        return

    for item in tree.get_children():
        values = tree.item(item, "values")

        if values[0] == student_id:
            tree.selection_set(item)
            tree.focus(item)
            tree.see(item)
            select_student()
            messagebox.showinfo("Found", "Student record found.")
            return

    messagebox.showinfo("Not Found", "Student not found.")

# Edit student
def edit_student():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning(
            "Select Student",
            "Select a student from the table."
        )
        return

    old_id = tree.item(selected[0], "values")[0]

    name = name_entry.get().strip()
    age = age_entry.get().strip()
    course = course_entry.get().strip()

    if not name or not age or not course:
        messagebox.showwarning(
            "Validation Error",
            "Enter Name, Age and Course."
        )
        return

    if not age.isdigit() or int(age) <= 0:
        messagebox.showwarning(
            "Invalid Age",
            "Age must be a positive number."
        )
        return

    records = get_records()

    for row in records:
        if row["ID"] == old_id:
            row["Name"] = name
            row["Age"] = age
            row["Course"] = course
            break

    save_records(records)
    load_students()
    clear_fields()
    messagebox.showinfo("Success", "Student updated successfully!")

# Delete student
def delete_student():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning(
            "Select Student",
            "Select a student to delete."
        )
        return

    student_id = tree.item(selected[0], "values")[0]

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this student?"
    )

    if not confirm:
        return

    records = get_records()
    records = [row for row in records if row["ID"] != student_id]

    save_records(records)
    load_students()
    clear_fields()
    messagebox.showinfo("Success", "Student deleted successfully!")

# Buttons - placed BEFORE the table so they remain visible
button_frame = tk.Frame(root, bg="#f2f4f8")
button_frame.pack(pady=10)

buttons = [
    ("Add Student", add_student),
    ("Search", search_student),
    ("Edit Student", edit_student),
    ("Delete Student", delete_student),
    ("Clear", clear_fields)
]

for text, command in buttons:
    tk.Button(
        button_frame,
        text=text,
        command=command,
        font=("Arial", 10, "bold"),
        bg="#2563eb",
        fg="white",
        width=14,
        padx=5,
        pady=8
    ).pack(side="left", padx=5)

# Start application
load_students()
root.mainloop()
