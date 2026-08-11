from database import create_connection


def add_book():
    title = input("Enter book title: ")
    author = input("Enter author name: ")
    category = input("Enter category: ")
    while True:
        try:
            quantity = int(input("Enter quantity: "))

            if quantity <= 0:
                print("Quantity must be greater than 0.")
                continue

            break

        except ValueError:
            print("Please enter a valid number.")

    connection = create_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO books
        (title, author, category, quantity, available_quantity)
        VALUES (%s, %s, %s, %s, %s)
    """

    values = (title, author, category, quantity, quantity)

    cursor.execute(query, values)
    connection.commit()

    print("\nBook added successfully!")

    cursor.close()
    connection.close()


def view_books():
    connection = create_connection()
    cursor = connection.cursor()

    query = "SELECT * FROM books"
    cursor.execute(query)

    books = cursor.fetchall()

    print("\n========== BOOK LIST ==========")

    if not books:
        print("No books found.")
    else:
        for book in books:
            print(
                f"ID: {book[0]} | "
                f"Title: {book[1]} | "
                f"Author: {book[2]} | "
                f"Category: {book[3]} | "
                f"Quantity: {book[4]} | "
                f"Available: {book[5]}"
            )

    cursor.close()
    connection.close()

def search_book():
    title = input("Enter book title to search: ")

    connection = create_connection()
    cursor = connection.cursor()

    query = "SELECT * FROM books WHERE title LIKE %s"
    value = ("%" + title + "%",)

    cursor.execute(query, value)
    books = cursor.fetchall()

    print("\n========== SEARCH RESULTS ==========")

    if not books:
        print("No books found.")
    else:
        for book in books:
            print(
                f"ID: {book[0]} | "
                f"Title: {book[1]} | "
                f"Author: {book[2]} | "
                f"Category: {book[3]} | "
                f"Available: {book[5]}"
            )

    cursor.close()
    connection.close()


def remove_book():
    book_id = int(input("Enter book ID to remove: "))

    connection = create_connection()
    cursor = connection.cursor()

    # Check whether the book exists
    cursor.execute(
        "SELECT title FROM books WHERE book_id = %s",
        (book_id,)
    )

    book = cursor.fetchone()

    if book is None:
        print("\nBook not found.")

    else:
        # Check whether the book has transaction history
        cursor.execute(
            "SELECT COUNT(*) FROM transactions WHERE book_id = %s",
            (book_id,)
        )

        transaction_count = cursor.fetchone()[0]

        if transaction_count > 0:
            print(
                "\nThis book has transaction history "
                "and cannot be deleted."
            )
            print("You can keep the book record for historical tracking.")

        else:
            confirmation = input(
                f"Are you sure you want to remove '{book[0]}'? (y/n): "
            )

            if confirmation.lower() == "y":
                cursor.execute(
                    "DELETE FROM books WHERE book_id = %s",
                    (book_id,)
                )

                connection.commit()

                print("\nBook removed successfully!")

            else:
                print("\nBook removal cancelled.")

    cursor.close()
    connection.close()
