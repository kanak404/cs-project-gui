import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import sqlite3


def verify_user(username, password):
    conn = sqlite3.connect("student_result_management.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT password FROM users WHERE username = ?",
        (username,)
    )
    result = cursor.fetchone()
    conn.close()

    if result is None:
        return False

    stored_password = result[0]
    return stored_password == password


def get_user_role(username):
    conn = sqlite3.connect("student_result_management.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT role FROM users WHERE username = ?",
        (username,)
    )

    result = cursor.fetchone()
    conn.close()

    if result:
        return result[0]
    return None

def open_dashboard(username):
    role = get_user_role(username)

    dashboard = tk.Tk()
    dashboard.title("Dashboard")
    dashboard.geometry("650x450")
    dashboard.resizable(False, False)
    dashboard.configure(bg="#f4f4f4")


    header = tk.Frame(dashboard, bg="#2c3e50", height=80)
    header.pack(fill="x")

    tk.Label(
        header,
        text="Student Result Management System",
        bg="#2c3e50",
        fg="white",
        font=("Arial", 18, "bold")
    ).pack(pady=15)

    tk.Label(
        header,
        text=f"Logged in as: {username} ({role.capitalize()})",
        bg="#2c3e50",
        fg="#dcdcdc",
        font=("Arial", 10)
    ).pack()

    content = tk.Frame(dashboard, bg="#f4f4f4")
    content.pack(pady=30)

    def create_button(text):
        return tk.Button(
            content,
            text=text,
            width=25,
            height=2,
            font=("Arial", 11),
            bg="white",
            relief="solid",
            bd=1,
            cursor="hand2"
        )


    options = [
        "View Result",
        "View Students",
        "View Subjects"
    ]


    if role == "teacher" or role == "admin":
        options.extend([
            "Add Student",
            "Remove Student",
            "Upload Marks",
            "Update Marks",
        ])

    if role == "admin":
        options.extend([
            "Add User",
            "Remove User"
        ])


    row = 0
    col = 0

    for opt in options:
        btn = tk.Button(content,text=opt,width=25,height=2, command=lambda o=opt: handle_option(o))
        btn.grid(row=row, column=col, padx=15, pady=10)

        col += 1
        if col == 2:
            col = 0
            row += 1

    footer = tk.Frame(dashboard, bg="#dddddd", height=40)
    footer.pack(side="bottom", fill="x")

    tk.Button(
        footer,
        text="Logout",
        command=dashboard.destroy,
        bg="#c0392b",
        fg="white",
        width=12
    ).pack(pady=8)


    btn = tk.Button(
    content,
    text=opt,
    width=25,
    height=2,
    command=lambda o=opt: handle_option(o)
    
)

    dashboard.mainloop()

def login():
    username = username_entry.get()
    password = password_entry.get()

    if not username or not password:
        messagebox.showwarning("Input Error", "All fields are required")
        return

    if verify_user(username, password):
        messagebox.showinfo("Login Successful", "Welcome!")
        open_dashboard(username)
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")

    
def remove_student_window():
    win = tk.Toplevel()
    win.title("Remove Student")
    win.geometry("300x180")

    tk.Label(win, text="Enter Roll Number").pack(pady=10)
    roll_entry = tk.Entry(win)
    roll_entry.pack()

    def remove():
        roll = roll_entry.get()
        conn = sqlite3.connect("student_result_management.db")
        cur = conn.cursor()

        cur.execute("DELETE FROM students WHERE roll_no = ?", (roll,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Done", "Student removed (if existed)")
        win.destroy()

    tk.Button(win, text="Remove", command=remove).pack(pady=20)


def add_student_window():
    win = tk.Toplevel()
    win.title("Add Student")
    win.geometry("350x300")

    labels = [ "Name", "Roll No","Semester"]
    entries = {}

    for i, text in enumerate(labels):
        tk.Label(win, text=text).pack(pady=5)
        entry = tk.Entry(win)
        entry.pack()
        entries[text] = entry

    def save_student():
        name = entries["Name"].get()
        roll = entries["Roll No"].get()
        sem = entries["Semester"].get()

        if not roll or not name:
            messagebox.showerror("Error", "Required fields missing")
            return

        conn = sqlite3.connect("student_result_management.db")
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO students (name, roll_no, class_name) VALUES (?, ?, ?)",
                (name, roll, sem)
            )
            conn.commit()
            messagebox.showinfo("Success", "Student added")
            win.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Roll number already exists")

        conn.close()

    tk.Button(win, text="Save", width=15, command=save_student).pack(pady=20)



def subject_exists(code):
    conn = sqlite3.connect("student_result_management.db")
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM subjects WHERE code = ?", (code,))
    exists = cur.fetchone() is not None
    conn.close()
    return exists
def show_table(title, columns, query):
    win = tk.Toplevel()
    win.title(title)
    win.geometry("600x400")

    frame = tk.Frame(win)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    tree = ttk.Treeview(frame, columns=columns, show="headings")
    tree.pack(fill="both", expand=True)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=120)

    conn = sqlite3.connect("student_result_management.db")
    cur = conn.cursor()
    cur.execute(query)
    rows = cur.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", "end", values=row)
def show_students():
    show_table(
        "Students List",
        ("Roll No", "Name", "Semester"),
        "SELECT roll_no, name, class_name FROM students ORDER BY roll"
    )
def view_subjects():
    show_table(
        "Subjects List",
        ("Subject Code", "Subject Name", "Semester"),
        "SELECT code, name, semester FROM subjects"
    )
def upload_marks_window():
    win = tk.Toplevel()
    win.title("Upload Marks")
    win.geometry("420x420")
    win.resizable(False, False)

    tk.Label(
        win,
        text="Upload Marks",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    # ---------- Subject ----------
    tk.Label(win, text="Subject name").pack()
    subject_entry = tk.Entry(win, width=30)
    subject_entry.pack(pady=5)

    # ---------- Roll ----------
    tk.Label(win, text="Roll Number").pack()
    roll_entry = tk.Entry(win, width=30)
    roll_entry.pack(pady=5)

    # ---------- Internal ----------
    tk.Label(win, text="Internal Marks").pack()
    internal_entry = tk.Entry(win, width=30)
    internal_entry.pack(pady=5)

    # ---------- Practical ----------
    tk.Label(win, text="Practical Marks").pack()
    practical_entry = tk.Entry(win, width=30)
    practical_entry.pack(pady=5)

    # ---------- Theory ----------
    tk.Label(win, text="Theory Marks").pack()
    theory_entry = tk.Entry(win, width=30)
    theory_entry.pack(pady=5)

    def upload():
        subject = subject_entry.get().upper()
        roll = roll_entry.get()
        internal = internal_entry.get()
        practical = practical_entry.get()
        theory = theory_entry.get()

        if not all([subject, roll, internal, practical, theory]):
            messagebox.showerror("Error", "All fields are required")
            return


        try:
            internal = int(internal)
            practical = int(practical)
            theory = int(theory)
        except ValueError:
            messagebox.showerror("Error", "Marks must be numeric")
            return

        # Optional sanity checks
        if not (0 <= internal <= 30 and 0 <= practical <= 20 and 0 <= theory <= 50):
            messagebox.showerror(
                "Invalid Marks",
                "Marks out of allowed range"
            )
            return

        conn = sqlite3.connect("student_result_management.db")
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO results (roll, subject, internal, practical, theory)
        VALUES (?, ?, ?, ?, ?)
        """, (roll, subject, internal, practical, theory))

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Marks uploaded successfully")

        # Clear fields for next entry
        roll_entry.delete(0, tk.END)
        internal_entry.delete(0, tk.END)
        practical_entry.delete(0, tk.END)
        theory_entry.delete(0, tk.END)

    tk.Button(
        win,
        text="Upload Marks",
        width=18,
        command=upload
    ).pack(pady=25)

def view_results_by_subject_window():
    win = tk.Toplevel()
    win.title("View Results by Subject")
    win.geometry("360x220")
    win.resizable(False, False)

    tk.Label(
        win,
        text="View Results",
        font=("Arial", 15, "bold")
    ).pack(pady=15)

    tk.Label(win, text="Enter Subject name").pack()
    subject_entry = tk.Entry(win, width=30)
    subject_entry.pack(pady=5)

    def show_results():
        subject = subject_entry.get().strip().lower()

        if not subject:
            messagebox.showerror("Error", "Subject name required")
            return

        # ---- Check subject existence ----
        conn = sqlite3.connect("student_result_management.db")
        cur = conn.cursor()

        cur.execute(
            "SELECT 1 FROM subjects WHERE name = ?",
            (subject,)
        )

        if not cur.fetchone():
            conn.close()
            messagebox.showerror(
                "Invalid Subject",
                "Subject not found in database"
            )
            return

        # ---- Check if marks exist ----
        cur.execute("""
            SELECT roll, subject, internal, theory
            FROM results
            WHERE name = ?
        """, (subject,))

        rows = cur.fetchall()
        conn.close()

        if not rows:
            messagebox.showinfo(
                "No Data",
                "No marks uploaded for this subject yet"
            )
            return

        # ---- Display table ----
        show_table(
            f"Results – {subject}",
            ("Roll", "Internal", "Practical", "Theory"),
            f"""
            SELECT roll_no, internal, practical, theory
            FROM marks
            WHERE subject = '{subject}'
            """
        )

        win.destroy()

    tk.Button(
        win,
        text="View Results",
        width=18,
        command=show_results
    ).pack(pady=25)
def view_results():
    show_table(
        "Results",
        ("Roll", "Subject", "Internal", "Practical", "Theory"),
        "SELECT roll, subject, internal, practical, theory FROM results"
    )
def update_marks_window():
    win = tk.Toplevel()
    win.title("Update Marks")
    win.geometry("420x420")
    win.resizable(False, False)

    tk.Label(
        win,
        text="Update Marks",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    # -------- Subject --------
    tk.Label(win, text="Subject Code").pack()
    subject_entry = tk.Entry(win, width=30)
    subject_entry.pack(pady=5)

    # -------- Roll --------
    tk.Label(win, text="Roll Number").pack()
    roll_entry = tk.Entry(win, width=30)
    roll_entry.pack(pady=5)

    # -------- Internal --------
    tk.Label(win, text="Internal Marks").pack()
    internal_entry = tk.Entry(win, width=30)
    internal_entry.pack(pady=5)

    # -------- Practical --------
    tk.Label(win, text="Practical Marks").pack()
    practical_entry = tk.Entry(win, width=30)
    practical_entry.pack(pady=5)

    # -------- Theory --------
    tk.Label(win, text="Theory Marks").pack()
    theory_entry = tk.Entry(win, width=30)
    theory_entry.pack(pady=5)

    # ---------- Fetch Existing Marks ----------
    def load_marks():
        subject = subject_entry.get().upper()
        roll = roll_entry.get()

        if not subject or not roll:
            messagebox.showerror("Error", "Enter Subject and Roll first")
            return

        if not subject_exists(subject):
            messagebox.showerror("Error", "Subject not registered")
            return

        conn = sqlite3.connect("users.db")
        cur = conn.cursor()

        cur.execute("""
            SELECT internal, practical, theory
            FROM results
            WHERE roll = ? AND subject = ?
        """, (roll, subject))

        record = cur.fetchone()
        conn.close()

        if not record:
            messagebox.showerror(
                "Not Found",
                "Marks record does not exist.\nUse Upload Marks instead."
            )
            return

        # Populate fields
        internal_entry.delete(0, tk.END)
        practical_entry.delete(0, tk.END)
        theory_entry.delete(0, tk.END)

        internal_entry.insert(0, record[0])
        practical_entry.insert(0, record[1])
        theory_entry.insert(0, record[2])

    # ---------- Update Logic ----------
    def update_marks():
        subject = subject_entry.get().upper()
        roll = roll_entry.get()

        try:
            internal = int(internal_entry.get())
            practical = int(practical_entry.get())
            theory = int(theory_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Marks must be numeric")
            return

        if not (0 <= internal <= 30 and 0 <= practical <= 20 and 0 <= theory <= 50):
            messagebox.showerror(
                "Invalid Marks",
                "Marks out of allowed range"
            )
            return

        conn = sqlite3.connect("users.db")
        cur = conn.cursor()

        cur.execute("""
            UPDATE results
            SET internal = ?, practical = ?, theory = ?
            WHERE roll = ? AND subject = ?
        """, (internal, practical, theory, roll, subject))

        if cur.rowcount == 0:
            messagebox.showerror("Error", "Update failed")
        else:
            messagebox.showinfo("Success", "Marks updated successfully")
            win.destroy()

        conn.commit()
        conn.close()

    # ---------- Buttons ----------
    tk.Button(
        win,
        text="Load Marks",
        width=18,
        command=load_marks
    ).pack(pady=10)

    tk.Button(
        win,
        text="Update Marks",
        width=18,
        command=update_marks
    ).pack(pady=15)

def view_results():
    show_table(
        "Results",
        ("Roll", "Subject", "Internal", "Practical", "Theory"),
        "SELECT roll, subject, internal, practical, theory FROM results"
    )

def add_subject_window():
    win = tk.Toplevel()
    win.title("Add Subject")
    win.geometry("350x300")
    win.resizable(False, False)

    tk.Label(win, text="Add Subject", font=("Arial", 15, "bold")).pack(pady=15)

    tk.Label(win, text="Subject Code").pack()
    code_entry = tk.Entry(win, width=30)
    code_entry.pack(pady=5)

    tk.Label(win, text="Subject Name").pack()
    name_entry = tk.Entry(win, width=30)
    name_entry.pack(pady=5)

    tk.Label(win, text="Semester").pack()
    sem_entry = tk.Entry(win, width=30)
    sem_entry.pack(pady=5)

    def save_subject():
        code = code_entry.get().upper()
        name = name_entry.get()
        sem = sem_entry.get()

        if not code or not name or not sem:
            messagebox.showerror("Error", "All fields are required")
            return

        conn = sqlite3.connect("student_result_management.db")
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO subjects (code, name, semester) VALUES (?, ?, ?)",
                (code, name, sem)
            )
            conn.commit()
            messagebox.showinfo("Success", "Subject added")
            win.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Subject already exists")

        conn.close()

    tk.Button(win, text="Add Subject", width=15, command=save_subject).pack(pady=20)

def remove_subject_window():
    win = tk.Toplevel()
    win.title("Remove Subject")
    win.geometry("300x200")
    win.resizable(False, False)

    tk.Label(win, text="Remove Subject", font=("Arial", 14, "bold")).pack(pady=15)

    tk.Label(win, text="Subject Code").pack()
    code_entry = tk.Entry(win, width=25)
    code_entry.pack(pady=5)

    def remove_subject():
        code = code_entry.get().upper()

        conn = sqlite3.connect("student_result_management.db")
        cur = conn.cursor()

        # Check if subject has marks
        cur.execute("SELECT 1 FROM results WHERE subject = ?", (code,))
        if cur.fetchone():
            messagebox.showerror(
                "Blocked",
                "Cannot delete subject.\nMarks already exist."
            )
            conn.close()
            return

        cur.execute("DELETE FROM subjects WHERE code = ?", (code,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Done", "Subject removed (if existed)")
        win.destroy()

    tk.Button(win, text="Remove", width=14, command=remove_subject).pack(pady=20)

def handle_option(option):
    if option == "View Students":
        show_table("Students", ("Roll", "Name", "Age", "Semester"), "SELECT * FROM students")
        
    elif option == "Add Student":
        add_student_window()
    elif option == "Remove Student":
        remove_student_window()
    elif option == "View Result":
        view_results()
    elif option == "View Subjects":
        view_subjects()
    elif option == "Update Marks":
        update_marks_window()
    elif option == "Add User":
        add_user_window()
    elif option == "Upload Marks":
        upload_marks_window()
    elif option == "Add Subject":
        add_subject_window()
    elif option == "Remove sujbect":
        remove_subject_window
    
    else:
        messagebox.showinfo("Info", f"{option} clicked")


def add_subject_window():
    win = tk.Toplevel()
    win.title("Add Subject")
    win.geometry("360x320")
    win.resizable(False, False)

    tk.Label(
        win,
        text="Add Subject",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    # -------- Subject Code --------
    tk.Label(win, text="Subject Code").pack()
    code_entry = tk.Entry(win, width=30)
    code_entry.pack(pady=5)

    # -------- Subject Name --------
    tk.Label(win, text="Subject Name").pack()
    name_entry = tk.Entry(win, width=30)
    name_entry.pack(pady=5)

    # -------- Semester --------
    tk.Label(win, text="Semester").pack()
    sem_entry = tk.Entry(win, width=30)
    sem_entry.pack(pady=5)

    def save_subject():
        code = code_entry.get().strip().upper()
        name = name_entry.get().strip()
        semester = sem_entry.get().strip()

        if not code or not name or not semester:
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            semester = int(semester)
        except ValueError:
            messagebox.showerror("Error", "Semester must be a number")
            return

        conn = sqlite3.connect("student_result_management.db")
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO subjects (code, name, semester) VALUES (?, ?, ?)",
                (code, name, semester)
            )
            conn.commit()
            messagebox.showinfo("Success", "Subject added successfully")
            win.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Subject",
                "Subject code already exists"
            )
        finally:
            conn.close()

    tk.Button(
        win,
        text="Add Subject",
        width=16,
        command=save_subject
    ).pack(pady=25)
def add_user_window():
    win = tk.Toplevel()
    win.title("Add User")
    win.geometry("350x320")

    fields = ["Username", "Password", "Role (student/teacher/admin)"]
    entries = {}

    for field in fields:
        tk.Label(win, text=field).pack(pady=5)
        e = tk.Entry(win)
        e.pack()
        entries[field] = e

    def save_user():
        username = entries["Username"].get()
        password = entries["Password"].get()
        role = entries["Role (student/teacher/admin)"].get()

        if role not in ("student", "teacher", "admin"):
            messagebox.showerror("Error", "Invalid role")
            return

        conn = sqlite3.connect("student_result_management.db")
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, password, role)
            )
            conn.commit()
            messagebox.showinfo("Success", "User added")
            win.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists")

        conn.close()

    tk.Button(win, text="Add User", width=15, command=save_user).pack(pady=20)

login_window = tk.Tk()
login_window.title("Login")
login_window.geometry("350x260")
login_window.resizable(False, False)

tk.Label(
    login_window,
    text="Login",
    font=("Arial", 18, "bold")
).pack(pady=20)

tk.Label(login_window, text="Username").pack()
username_entry = tk.Entry(login_window, width=30)
username_entry.pack(pady=5)

tk.Label(login_window, text="Password").pack()
password_entry = tk.Entry(login_window, width=30, show="*")
password_entry.pack(pady=5)

tk.Button(
    login_window,
    text="Login",
    width=15,
    command=login
).pack(pady=25)

login_window.mainloop()