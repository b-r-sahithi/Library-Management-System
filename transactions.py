from database import create_connection
from datetime import date


def issue_book():
    book_id = int(input("Enter book ID: "))
    user_id = int(input("Enter user ID: "))

    connection = create_connection()
    cursor = connection.cursor()

    # Check whether the book exists and is available
    query = """
        SELECT available_quantity
        FROM books
        WHERE book_id = %s
    """

    cursor.execute(query, (book_id,))
    book = cursor.fetchone()

    if book is None:
        print("\nBook not found.")

    elif book[0] <= 0:
        print("\nBook is currently unavailable.")

    else:
        # Check whether the user exists
        cursor.execute(
            "SELECT user_id FROM users WHERE user_id = %s",
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None:
            print("\nUser not found.")

        else:
            # Add transaction
            query = """
                INSERT INTO transactions
                (book_id, user_id, issue_date, status)
                VALUES (%s, %s, %s, %s)
            """

            values = (book_id, user_id, date.today(), "Issued")

            cursor.execute(query, values)

            # Reduce available book quantity
            cursor.execute(
                """
                UPDATE books
                SET available_quantity = available_quantity - 1
                WHERE book_id = %s
                """,
                (book_id,)
            )

            connection.commit()

            print("\nBook issued successfully!")

    cursor.close()
    connection.close()


def return_book():
    transaction_id = int(input("Enter transaction ID: "))

    connection = create_connection()
    cursor = connection.cursor()

    # Find active transaction
    query = """
        SELECT book_id
        FROM transactions
        WHERE transaction_id = %s
        AND status = 'Issued'
    """

    cursor.execute(query, (transaction_id,))
    transaction = cursor.fetchone()

    if transaction is None:
        print("\nActive transaction not found.")

    else:
        book_id = transaction[0]

        # Update transaction
        cursor.execute(
            """
            UPDATE transactions
            SET return_date = %s,
                status = 'Returned'
            WHERE transaction_id = %s
            """,
            (date.today(), transaction_id)
        )

        # Increase available book quantity
        cursor.execute(
            """
            UPDATE books
            SET available_quantity = available_quantity + 1
            WHERE book_id = %s
            """,
            (book_id,)
        )

        connection.commit()

        print("\nBook returned successfully!")

    cursor.close()
    connection.close()


def view_transactions():
    connection = create_connection()
    cursor = connection.cursor()

    query = """
        SELECT
            t.transaction_id,
            b.title,
            u.name,
            t.issue_date,
            t.return_date,
            t.status
        FROM transactions t
        JOIN books b ON t.book_id = b.book_id
        JOIN users u ON t.user_id = u.user_id
        ORDER BY t.transaction_id
    """

    cursor.execute(query)
    transactions = cursor.fetchall()

    print("\n========== TRANSACTION HISTORY ==========")

    if not transactions:
        print("No transactions found.")

    else:
        for transaction in transactions:
            print(
                f"Transaction ID: {transaction[0]} | "
                f"Book: {transaction[1]} | "
                f"User: {transaction[2]} | "
                f"Issued: {transaction[3]} | "
                f"Returned: {transaction[4]} | "
                f"Status: {transaction[5]}"
            )

    cursor.close()
    connection.close()
