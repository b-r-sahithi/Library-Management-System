from books import add_book, view_books, search_book, remove_book
from users import add_user, view_users
from transactions import issue_book, return_book, view_transactions


def main_menu():
    while True:
        print("\n======================================")
        print("       LIBRARY MANAGEMENT SYSTEM")
        print("======================================")
        print("1. Add Book")
        print("2. View Books")
        print("3. Search Book")
        print("4. Remove Book")
        print("5. Add User")
        print("6. View Users")
        print("7. Issue Book")
        print("8. Return Book")
        print("9. View Transactions")
        print("10. Exit")
        print("======================================")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_book()

        elif choice == "2":
            view_books()

        elif choice == "3":
            search_book()

        elif choice == "4":
            remove_book()

        elif choice == "5":
            add_user()

        elif choice == "6":
            view_users()

        elif choice == "7":
            issue_book()

        elif choice == "8":
            return_book()

        elif choice == "9":
            view_transactions()

        elif choice == "10":
            print("\nThank you for using the Library Management System!")
            break

        else:
            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main_menu()