"""
LibraTrack — Library Management System
An OOP-based CLI application to manage books, members, borrowing,
returning, and overdue tracking for a library.

"""

import os
import datetime

BOOKS_FILE = "data/books.txt"
MEMBERS_FILE = "data/members.txt"
BORROW_FILE = "data/borrows.txt"

BORROW_DAYS = 14  # Max days allowed before overdue


# ─────────────────────────────────────────────
# BASE CLASS: Book
# ─────────────────────────────────────────────

class Book:
    """Base class representing a generic library book."""

    def __init__(self, isbn, title, author, copies=1):
        self.__isbn = isbn
        self.__title = title
        self.__author = author
        self.__total_copies = int(copies)
        self.__available_copies = int(copies)

    # Getters
    def get_isbn(self):
        return self.__isbn

    def get_title(self):
        return self.__title

    def get_author(self):
        return self.__author

    def get_total_copies(self):
        return self.__total_copies

    def get_available_copies(self):
        return self.__available_copies

    def get_book_type(self):
        return "Physical"

    def is_available(self):
        return self.__available_copies > 0

    def borrow_copy(self):
        if self.__available_copies > 0:
            self.__available_copies -= 1
            return True
        return False

    def return_copy(self):
        if self.__available_copies < self.__total_copies:
            self.__available_copies += 1
            return True
        return False

    def get_info(self):
        status = f"{self.__available_copies}/{self.__total_copies} available"
        return (
            f"ISBN       : {self.__isbn}\n"
            f"Title      : {self.__title}\n"
            f"Author     : {self.__author}\n"
            f"Type       : {self.get_book_type()}\n"
            f"Copies     : {status}"
        )

    def to_file_string(self):
        return (f"{self.get_book_type()},{self.__isbn},{self.__title},"
                f"{self.__author},{self.__total_copies},{self.__available_copies}")


# ─────────────────────────────────────────────
# SUBCLASS 1: PhysicalBook
# ─────────────────────────────────────────────

class PhysicalBook(Book):
    """A physical book stored on a shelf in the library."""

    def __init__(self, isbn, title, author, copies=1, shelf_location=""):
        super().__init__(isbn, title, author, copies)
        self.__shelf_location = shelf_location

    def get_book_type(self):
        return "Physical"

    def get_shelf_location(self):
        return self.__shelf_location

    def get_info(self):
        return super().get_info() + f"\nShelf      : {self.__shelf_location}"

    def to_file_string(self):
        return super().to_file_string() + f",{self.__shelf_location},"


# ─────────────────────────────────────────────
# SUBCLASS 2: EBook
# ─────────────────────────────────────────────

class EBook(Book):
    """A digital book with a download link and file size."""

    def __init__(self, isbn, title, author, copies=1, file_size_mb=0.0, download_url=""):
        super().__init__(isbn, title, author, copies)
        self.__file_size_mb = float(file_size_mb)
        self.__download_url = download_url

    def get_book_type(self):
        return "EBook"

    def get_info(self):
        return (super().get_info() +
                f"\nFile Size  : {self.__file_size_mb} MB\n"
                f"Download   : {self.__download_url}")

    def to_file_string(self):
        return super().to_file_string() + f",{self.__file_size_mb},{self.__download_url}"


# ─────────────────────────────────────────────
# MEMBER CLASS
# ─────────────────────────────────────────────

class Member:
    """Represents a registered library member."""

    def __init__(self, member_id, name, email):
        self.__member_id = member_id
        self.__name = name
        self.__email = email
        self.__borrowed_isbns = []  # List of ISBNs currently borrowed

    def get_member_id(self):
        return self.__member_id

    def get_name(self):
        return self.__name

    def get_email(self):
        return self.__email

    def get_borrowed_isbns(self):
        return list(self.__borrowed_isbns)

    def add_borrowed(self, isbn):
        self.__borrowed_isbns.append(isbn)

    def remove_borrowed(self, isbn):
        if isbn in self.__borrowed_isbns:
            self.__borrowed_isbns.remove(isbn)

    def get_info(self):
        borrowed = ", ".join(self.__borrowed_isbns) if self.__borrowed_isbns else "None"
        return (
            f"Member ID  : {self.__member_id}\n"
            f"Name       : {self.__name}\n"
            f"Email      : {self.__email}\n"
            f"Borrowed   : {borrowed}"
        )

    def to_file_string(self):
        borrowed_str = "|".join(self.__borrowed_isbns)
        return f"{self.__member_id},{self.__name},{self.__email},{borrowed_str}"


# ─────────────────────────────────────────────
# LIBRARY CLASS
# ─────────────────────────────────────────────

class Library:
    """Core library engine managing books, members, and borrowing."""

    def __init__(self, name):
        self.name = name
        self.__books = {}    # isbn -> Book object
        self.__members = {}  # member_id -> Member object
        self.__borrows = []  # list of borrow log strings
        self.__load_all()

    # ── Persistence ──

    def __load_all(self):
        os.makedirs("data", exist_ok=True)
        self.__load_books()
        self.__load_members()
        self.__load_borrows()

    def __load_books(self):
        if not os.path.exists(BOOKS_FILE):
            return
        with open(BOOKS_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(",")
                book_type = parts[0]
                isbn, title, author = parts[1], parts[2], parts[3]
                total, available = int(parts[4]), int(parts[5])
                if book_type == "Physical":
                    shelf = parts[6] if len(parts) > 6 else ""
                    book = PhysicalBook(isbn, title, author, total, shelf)
                else:
                    file_size = float(parts[6]) if len(parts) > 6 else 0.0
                    url = parts[7] if len(parts) > 7 else ""
                    book = EBook(isbn, title, author, total, file_size, url)
                # Restore available copies
                for _ in range(total - available):
                    book.borrow_copy()
                self.__books[isbn] = book

    def __save_books(self):
        with open(BOOKS_FILE, "w") as f:
            for book in self.__books.values():
                f.write(book.to_file_string() + "\n")

    def __load_members(self):
        if not os.path.exists(MEMBERS_FILE):
            return
        with open(MEMBERS_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(",")
                member_id, name, email = parts[0], parts[1], parts[2]
                member = Member(member_id, name, email)
                if len(parts) > 3 and parts[3]:
                    for isbn in parts[3].split("|"):
                        if isbn:
                            member.add_borrowed(isbn)
                self.__members[member_id] = member

    def __save_members(self):
        with open(MEMBERS_FILE, "w") as f:
            for member in self.__members.values():
                f.write(member.to_file_string() + "\n")

    def __load_borrows(self):
        if not os.path.exists(BORROW_FILE):
            return
        with open(BORROW_FILE, "r") as f:
            self.__borrows = [line.strip() for line in f if line.strip()]

    def __save_borrows(self):
        with open(BORROW_FILE, "w") as f:
            for entry in self.__borrows:
                f.write(entry + "\n")

    def __generate_member_id(self):
        existing = [int(k[1:]) for k in self.__members.keys()
                    if k.startswith("M") and k[1:].isdigit()]
        next_num = max(existing, default=0) + 1
        return f"M{str(next_num).zfill(4)}"

    def __log_borrow(self, member_id, isbn, action):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        due_date = (datetime.datetime.now() +
                    datetime.timedelta(days=BORROW_DAYS)).strftime("%Y-%m-%d")
        if action == "BORROW":
            entry = f"{timestamp},{member_id},{isbn},{action},{due_date}"
        else:
            entry = f"{timestamp},{member_id},{isbn},{action},-"
        self.__borrows.append(entry)
        self.__save_borrows()

    # ── Book Operations ──

    def add_book(self, book):
        if book.get_isbn() in self.__books:
            return False, "A book with this ISBN already exists."
        self.__books[book.get_isbn()] = book
        self.__save_books()
        return True, f"'{book.get_title()}' added successfully."

    def search_books(self, keyword):
        keyword = keyword.lower()
        results = []
        for book in self.__books.values():
            if (keyword in book.get_title().lower() or
                    keyword in book.get_author().lower() or
                    keyword in book.get_isbn().lower()):
                results.append(book)
        return results

    def get_book(self, isbn):
        return self.__books.get(isbn, None)

    def list_all_books(self):
        return list(self.__books.values())

    # ── Member Operations ──

    def register_member(self, name, email):
        member_id = self.__generate_member_id()
        member = Member(member_id, name, email)
        self.__members[member_id] = member
        self.__save_members()
        return member_id

    def get_member(self, member_id):
        return self.__members.get(member_id, None)

    def list_all_members(self):
        return list(self.__members.values())

    # ── Borrow / Return ──

    def borrow_book(self, member_id, isbn):
        member = self.get_member(member_id)
        if not member:
            return False, "Member not found."
        book = self.get_book(isbn)
        if not book:
            return False, "Book not found."
        if not book.is_available():
            return False, f"No copies of '{book.get_title()}' are currently available."
        if isbn in member.get_borrowed_isbns():
            return False, "Member has already borrowed this book."
        book.borrow_copy()
        member.add_borrowed(isbn)
        self.__save_books()
        self.__save_members()
        self.__log_borrow(member_id, isbn, "BORROW")
        due = (datetime.datetime.now() +
               datetime.timedelta(days=BORROW_DAYS)).strftime("%Y-%m-%d")
        return True, f"'{book.get_title()}' borrowed successfully. Due date: {due}"

    def return_book(self, member_id, isbn):
        member = self.get_member(member_id)
        if not member:
            return False, "Member not found."
        if isbn not in member.get_borrowed_isbns():
            return False, "This member has not borrowed that book."
        book = self.get_book(isbn)
        if book:
            book.return_copy()
        member.remove_borrowed(isbn)
        self.__save_books()
        self.__save_members()
        self.__log_borrow(member_id, isbn, "RETURN")
        return True, f"'{book.get_title() if book else isbn}' returned successfully."

    def get_overdue_books(self):
        today = datetime.datetime.now().date()
        active_borrows = {}
        for entry in self.__borrows:
            parts = entry.split(",")
            if len(parts) < 5:
                continue
            _, member_id, isbn, action, due = parts
            key = (member_id, isbn)
            if action == "BORROW":
                active_borrows[key] = due
            elif action == "RETURN" and key in active_borrows:
                del active_borrows[key]

        overdue = []
        for (member_id, isbn), due_date in active_borrows.items():
            if due_date == "-":
                continue
            due = datetime.datetime.strptime(due_date, "%Y-%m-%d").date()
            if today > due:
                days_late = (today - due).days
                member = self.get_member(member_id)
                book = self.get_book(isbn)
                overdue.append({
                    "member_id": member_id,
                    "member_name": member.get_name() if member else "Unknown",
                    "isbn": isbn,
                    "title": book.get_title() if book else "Unknown",
                    "due_date": due_date,
                    "days_late": days_late
                })
        return overdue

    def get_borrow_history(self, member_id):
        return [e for e in self.__borrows if e.split(",")[1] == member_id]


# ─────────────────────────────────────────────
# CLI MENU
# ─────────────────────────────────────────────

def print_menu():
    print("\n" + "=" * 48)
    print("        LibraTrack — Library Management")
    print("=" * 48)
    print("  BOOKS")
    print("  1. Add Physical Book")
    print("  2. Add EBook")
    print("  3. Search Books")
    print("  4. View Book Details")
    print("  5. List All Books")
    print()
    print("  MEMBERS")
    print("  6. Register New Member")
    print("  7. View Member Details")
    print("  8. List All Members")
    print()
    print("  BORROWING")
    print("  9.  Borrow a Book")
    print("  10. Return a Book")
    print("  11. View Overdue Books")
    print("  12. View Member Borrow History")
    print()
    print("  0. Exit")
    print("=" * 48)


def get_int_input(prompt, min_val=1):
    while True:
        try:
            val = int(input(prompt).strip())
            if val >= min_val:
                return val
            print(f"Please enter a number >= {min_val}.")
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def main():
    os.makedirs("data", exist_ok=True)
    library = Library("LibraTrack Central Library")
    print(f"\nWelcome to {library.name}")

    while True:
        print_menu()
        choice = input("Enter your choice: ").strip()

        # ── Add Physical Book ──
        if choice == "1":
            print("\n-- Add Physical Book --")
            isbn = input("ISBN          : ").strip()
            title = input("Title         : ").strip()
            author = input("Author        : ").strip()
            copies = get_int_input("No. of copies : ")
            shelf = input("Shelf Location: ").strip()
            book = PhysicalBook(isbn, title, author, copies, shelf)
            success, msg = library.add_book(book)
            print(msg)

        # ── Add EBook ──
        elif choice == "2":
            print("\n-- Add EBook --")
            isbn = input("ISBN          : ").strip()
            title = input("Title         : ").strip()
            author = input("Author        : ").strip()
            copies = get_int_input("No. of copies : ")
            try:
                size = float(input("File size (MB) : ").strip())
            except ValueError:
                size = 0.0
            url = input("Download URL  : ").strip()
            book = EBook(isbn, title, author, copies, size, url)
            success, msg = library.add_book(book)
            print(msg)

        # ── Search Books ──
        elif choice == "3":
            keyword = input("\nSearch (title / author / ISBN): ").strip()
            results = library.search_books(keyword)
            if not results:
                print("No books found.")
            else:
                print(f"\n{len(results)} result(s) found:")
                print(f"{'ISBN':<15}{'Title':<30}{'Author':<20}{'Type':<10}{'Available'}")
                print("-" * 85)
                for b in results:
                    avail = f"{b.get_available_copies()}/{b.get_total_copies()}"
                    print(f"{b.get_isbn():<15}{b.get_title():<30}{b.get_author():<20}"
                          f"{b.get_book_type():<10}{avail}")

        # ── View Book Details ──
        elif choice == "4":
            isbn = input("\nEnter ISBN: ").strip()
            book = library.get_book(isbn)
            if book:
                print("\n" + book.get_info())
            else:
                print("Book not found.")

        # ── List All Books ──
        elif choice == "5":
            books = library.list_all_books()
            if not books:
                print("\nNo books in the library yet.")
            else:
                print(f"\n{'ISBN':<15}{'Title':<30}{'Author':<20}{'Type':<10}{'Available'}")
                print("-" * 85)
                for b in books:
                    avail = f"{b.get_available_copies()}/{b.get_total_copies()}"
                    print(f"{b.get_isbn():<15}{b.get_title():<30}{b.get_author():<20}"
                          f"{b.get_book_type():<10}{avail}")

        # ── Register Member ─-
        elif choice == "6":
            print("\n-- Register New Member --")
            name = input("Full Name : ").strip()
            email = input("Email     : ").strip()
            member_id = library.register_member(name, email)
            print(f"Member registered! Member ID: {member_id}")

        # ── View Member Details ──
        elif choice == "7":
            member_id = input("\nEnter Member ID: ").strip()
            member = library.get_member(member_id)
            if member:
                print("\n" + member.get_info())
            else:
                print("Member not found.")

        # ── List All Members ──
        elif choice == "8":
            members = library.list_all_members()
            if not members:
                print("\nNo members registered yet.")
            else:
                print(f"\n{'ID':<10}{'Name':<25}{'Email':<30}{'Books Borrowed'}")
                print("-" * 75)
                for m in members:
                    print(f"{m.get_member_id():<10}{m.get_name():<25}"
                          f"{m.get_email():<30}{len(m.get_borrowed_isbns())}")

        # ── Borrow Book ──
        elif choice == "9":
            print("\n-- Borrow a Book --")
            member_id = input("Member ID : ").strip()
            isbn = input("ISBN      : ").strip()
            success, msg = library.borrow_book(member_id, isbn)
            print(msg)

        # ── Return Book ──
        elif choice == "10":
            print("\n-- Return a Book --")
            member_id = input("Member ID : ").strip()
            isbn = input("ISBN      : ").strip()
            success, msg = library.return_book(member_id, isbn)
            print(msg)

        # ── Overdue Books ──
        elif choice == "11":
            overdue = library.get_overdue_books()
            if not overdue:
                print("\nNo overdue books. All returns are on time!")
            else:
                print(f"\n{'Member':<10}{'Name':<20}{'ISBN':<15}{'Title':<25}{'Due Date':<12}{'Days Late'}")
                print("-" * 90)
                for o in overdue:
                    print(f"{o['member_id']:<10}{o['member_name']:<20}{o['isbn']:<15}"
                          f"{o['title']:<25}{o['due_date']:<12}{o['days_late']}")

        # ── Borrow History ──
        elif choice == "12":
            member_id = input("\nEnter Member ID: ").strip()
            history = library.get_borrow_history(member_id)
            if not history:
                print("No borrow history found for this member.")
            else:
                print(f"\n{'Timestamp':<22}{'ISBN':<15}{'Action':<10}{'Due Date'}")
                print("-" * 60)
                for entry in history:
                    parts = entry.split(",")
                    print(f"{parts[0]:<22}{parts[2]:<15}{parts[3]:<10}{parts[4]}")

        # ── Exit ──
        elif choice == "0":
            print("\nThank you for using LibraTrack. Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")

 
if __name__ == "__main__":
    main()
