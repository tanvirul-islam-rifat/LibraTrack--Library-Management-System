# LibraTrack — Library Management System

A command-line library management system built in Python using Object-Oriented Programming. Supports two book types — Physical Books and EBooks — with full member registration, borrowing and returning workflows, overdue tracking, and persistent data storage across sessions.

Built as a course project for **CSE111 – Programming Language II** at BRAC University.

---

## Features

- **Add Books** — Register Physical Books (with shelf location) or EBooks (with file size and download URL)
- **Search Books** — Find any book by title, author, or ISBN keyword
- **Register Members** — Add library members with auto-generated member IDs
- **Borrow & Return** — Issue books to members and process returns with copy-count tracking
- **Due Date Tracking** — Every borrowed book gets a 14-day due date automatically
- **Overdue Detection** — Instantly list all overdue books with days-late count
- **Borrow History** — Full timestamped log of every borrow and return per member
- **Persistent Storage** — Books, members, and borrow logs all survive across sessions

---

## OOP Design

```
Book  (Base Class)
├── PhysicalBook  — adds shelf_location attribute
└── EBook         — adds file_size_mb and download_url attributes

Member            — encapsulates member data and borrowed ISBN list
Library           — aggregates Books and Members; manages all operations
```

| OOP Concept | Where Applied |
|---|---|
| **Encapsulation** | Private attributes in `Book` and `Member` with controlled getters |
| **Inheritance** | `PhysicalBook` and `EBook` both extend `Book` via `super().__init__()` |
| **Polymorphism** | `get_info()`, `get_book_type()`, and `to_file_string()` are overridden per subclass |
| **Abstraction** | `Library` class hides all file I/O, ID generation, and borrow logic from the CLI |
| **Aggregation** | `Library` owns a dictionary of `Book` objects and a dictionary of `Member` objects |

---

## How to Run

```bash
# Clone the repository
git clone https://github.com/YourGitHubUsername/libratrack-library-management.git
cd libratrack-library-management

# Run the application (Python 3 required, no external libraries needed)
python3 libratrack.py
```

---

## Sample Session

```
Welcome to LibraTrack Central Library

================================================
        LibraTrack — Library Management
================================================
  BOOKS
  1. Add Physical Book
  2. Add EBook
  3. Search Books
  4. View Book Details
  5. List All Books

  MEMBERS
  6. Register New Member
  7. View Member Details
  8. List All Members

  BORROWING
  9.  Borrow a Book
  10. Return a Book
  11. View Overdue Books
  12. View Member Borrow History

  0. Exit
================================================
Enter your choice: 9

-- Borrow a Book --
Member ID : M0001
ISBN      : 978-0-13-468599-1
'Clean Code' borrowed successfully. Due date: 2026-06-28
```

---

## Project Structure

```
libratrack-library-management/
├── libratrack.py        # Main application — all classes and CLI
├── data/
│   ├── books.txt        # Persisted book records (auto-generated)
│   ├── members.txt      # Persisted member records (auto-generated)
│   └── borrows.txt      # Full borrow/return log (auto-generated)
└── README.md
```

---

## Technical Architecture

- **Language:** Python 3.x
- **Paradigm:** Object-Oriented Programming (OOP)
- **Data Storage:** Flat-file text database (`.txt`) with custom serialization via `to_file_string()` per class
- **Interface:** Command Line Interface (CLI)

## Core Engineering Practices Demonstrated

- **Multi-level OOP Hierarchy:** Four-class design (`Book` → `PhysicalBook` / `EBook`, `Member`, `Library`) with clear responsibility boundaries
- **Encapsulation:** All sensitive attributes (balance, borrowed list, copy counts) are private; exposed only through controlled getter and setter methods
- **Polymorphic Method Overriding:** `get_info()`, `get_book_type()`, and `to_file_string()` are overridden in each subclass, enabling the `Library` to treat all book types uniformly through the base class interface
- **State Management with Copy Tracking:** `borrow_copy()` and `return_copy()` enforce availability constraints and update persistent state atomically
- **Overdue Detection Algorithm:** Borrow log is replayed in order — BORROW events open a record, RETURN events close it — to produce the accurate set of currently active, overdue borrows
- **Defensive Programming:** All operations validate member existence, book availability, and duplicate borrow attempts before committing any state change

## Author

**Md. Tanvirul Islam Rifat**

- **GitHub:** [@YourGitHubUsername](https://github.com/YourGitHubUsername)
- **LinkedIn:** [Your LinkedIn Profile](https://linkedin.com/in/YourLinkedInProfile)
