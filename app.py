import os
from functools import wraps
from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)
from werkzeug.security import check_password_hash
from database import create_connection

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

def login_required(view_function):

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):

        if not session.get("logged_in"):
            return redirect(url_for("login"))

        return view_function(*args, **kwargs)

    return wrapped_view

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if (
            username == os.getenv("ADMIN_USERNAME")
            and check_password_hash(os.getenv("ADMIN_PASSWORD_HASH"), password)
        ):
            session["logged_in"] = True

            return redirect(url_for("home"))

        flash("Invalid username or password.", "error")

    return render_template("login.html")

@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("login"))

@app.route("/")
@login_required
def home():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM transactions WHERE status = 'Issued'"
    )
    issued_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT
            b.title,
            u.name,
            t.issue_date,
            t.status
        FROM transactions t
        JOIN books b
            ON t.book_id = b.book_id
        JOIN users u
            ON t.user_id = u.user_id
        ORDER BY t.transaction_id DESC
        LIMIT 5
    """)

    recent_transactions = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template(
        "dashboard.html",
        total_books=total_books,
        total_users=total_users,
        issued_books=issued_books,
        recent_transactions=recent_transactions
    )

@app.route("/books")
@login_required
def books():
    
    connection = create_connection()
    cursor = connection.cursor()

    search = request.args.get("search", "")

    if search:
        query = """
            SELECT *
            FROM books
            WHERE title LIKE %s
               OR author LIKE %s
               OR category LIKE %s
        """

        search_value = "%" + search + "%"

        cursor.execute(
            query,
            (search_value, search_value, search_value)
        )
    else:
        cursor.execute("SELECT * FROM books")

    books = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "books.html",
        books=books,
        search=search
    )

@app.route("/books/add", methods=["GET", "POST"])
@login_required
def add_book():
    
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        quantity_text = request.form.get("quantity", "").strip()

        if not title or not author or not category or not quantity_text:
            flash("Please fill in all fields.", "error")
            return render_template("add_book.html")

        try:
            quantity = int(quantity_text)

            if quantity <= 0:
                flash("Quantity must be greater than 0.", "error")
                return render_template("add_book.html")

        except ValueError:
            flash("Quantity must be a valid number.", "error")
            return render_template("add_book.html")

        connection = create_connection()
        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO books
                (title, author, category, quantity, available_quantity)
                VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(
                query,
                (title, author, category, quantity, quantity)
            )

            connection.commit()

            flash("Book added successfully!", "success")

        except Exception as e:
            connection.rollback()
            flash("Unable to add the book.", "error")
            print("Database error:", e)

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("books"))

    return render_template("add_book.html")

@app.route("/users")
@login_required
def users():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM users ORDER BY user_id")
    users = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("users.html", users=users)

@app.route("/users/add", methods=["GET", "POST"])
@login_required
def add_user():
    
    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()

        if not name or not email or not phone:
            flash("Please fill in all fields.", "error")
            return render_template("add_user.html")

        connection = create_connection()
        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO users (name, email, phone)
                VALUES (%s, %s, %s)
            """

            cursor.execute(
                query,
                (name, email, phone)
            )

            connection.commit()

            flash("User registered successfully!", "success")

        except Exception as e:
            connection.rollback()

            if "Duplicate entry" in str(e):
                flash("This email is already registered.", "error")
            else:
                flash("Unable to register the user.", "error")

            print("Database error:", e)

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("users"))

    return render_template("add_user.html")

@app.route("/issue", methods=["GET", "POST"])
@login_required
def issue_book():

    connection = create_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        book_id = request.form["book_id"]
        user_id = request.form["user_id"]

        # Check book availability
        cursor.execute(
            """
            SELECT available_quantity
            FROM books
            WHERE book_id = %s
            """,
            (book_id,)
        )

        book = cursor.fetchone()

        if book is None:
            message = "Book not found."

        elif book[0] <= 0:
            message = "This book is currently unavailable."

        else:

            # Check user
            cursor.execute(
                "SELECT user_id FROM users WHERE user_id = %s",
                (user_id,)
            )

            user = cursor.fetchone()

            if user is None:
                message = "User not found."

            else:

                cursor.execute(
                    """
                    INSERT INTO transactions
                    (book_id, user_id, issue_date, status)
                    VALUES (%s, %s, CURDATE(), 'Issued')
                    """,
                    (book_id, user_id)
                )

                cursor.execute(
                    """
                    UPDATE books
                    SET available_quantity =
                        available_quantity - 1
                    WHERE book_id = %s
                    """,
                    (book_id,)
                )

                connection.commit()

                cursor.close()
                connection.close()

                return redirect(url_for("transactions"))

    # Load available books
    cursor.execute(
        """
        SELECT book_id, title, author, available_quantity
        FROM books
        WHERE available_quantity > 0
        ORDER BY title
        """
    )

    books = cursor.fetchall()

    # Load users
    cursor.execute(
        """
        SELECT user_id, name, email
        FROM users
        ORDER BY name
        """
    )

    users = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "issue_book.html",
        books=books,
        users=users,
        message=message if request.method == "POST" else None
    )

@app.route("/return", methods=["GET", "POST"])
@login_required
def return_book():

    connection = create_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        transaction_id = request.form["transaction_id"]

        # Find the active transaction
        cursor.execute(
            """
            SELECT book_id
            FROM transactions
            WHERE transaction_id = %s
            AND status = 'Issued'
            """,
            (transaction_id,)
        )

        transaction = cursor.fetchone()

        if transaction is None:
            message = "Active transaction not found."

        else:
            book_id = transaction[0]

            # Mark transaction as returned
            cursor.execute(
                """
                UPDATE transactions
                SET return_date = CURDATE(),
                    status = 'Returned'
                WHERE transaction_id = %s
                """,
                (transaction_id,)
            )

            # Increase available quantity
            cursor.execute(
                """
                UPDATE books
                SET available_quantity =
                    available_quantity + 1
                WHERE book_id = %s
                """,
                (book_id,)
            )

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("return_book"))

    # Get currently issued books
    cursor.execute(
        """
        SELECT
            t.transaction_id,
            b.title,
            u.name,
            t.issue_date
        FROM transactions t
        JOIN books b
            ON t.book_id = b.book_id
        JOIN users u
            ON t.user_id = u.user_id
        WHERE t.status = 'Issued'
        ORDER BY t.issue_date
        """
    )

    issued_books = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "return_book.html",
        issued_books=issued_books,
        message=message if request.method == "POST" else None
    )

@app.route("/transactions")
@login_required
def transactions():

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
        JOIN books b
            ON t.book_id = b.book_id
        JOIN users u
            ON t.user_id = u.user_id
        ORDER BY t.transaction_id DESC
    """

    cursor.execute(query)

    transactions = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "transactions.html",
        transactions=transactions
    )

@app.route("/books/delete/<int:book_id>", methods=["POST"])
@login_required
def delete_book(book_id):

    connection = create_connection()
    cursor = connection.cursor()

    try:
        # Check whether the book exists
        cursor.execute(
            "SELECT title FROM books WHERE book_id = %s",
            (book_id,)
        )

        book = cursor.fetchone()

        if not book:
            flash("Book not found.", "error")
            return redirect(url_for("books"))

        # Check whether the book has transaction history
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM transactions
            WHERE book_id = %s
            """,
            (book_id,)
        )

        transaction_count = cursor.fetchone()[0]

        if transaction_count > 0:
            flash(
                "This book cannot be deleted because it has transaction history.",
                "error"
            )
        else:
            cursor.execute(
                "DELETE FROM books WHERE book_id = %s",
                (book_id,)
            )

            connection.commit()

            flash(
                f"'{book[0]}' was deleted successfully.",
                "success"
            )

    except Exception as e:
        connection.rollback()
        print("Database error:", e)

        flash(
            "Unable to delete the book.",
            "error"
        )

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("books"))

@app.route("/books/edit/<int:book_id>", methods=["GET", "POST"])
@login_required
def edit_book(book_id):

    connection = create_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        quantity_text = request.form.get("quantity", "").strip()

        if not title or not author or not category or not quantity_text:
            flash("Please fill in all fields.", "error")

            cursor.execute(
                "SELECT * FROM books WHERE book_id = %s",
                (book_id,)
            )

            book = cursor.fetchone()

            cursor.close()
            connection.close()

            return render_template(
                "edit_book.html",
                book=book
            )

        try:
            new_quantity = int(quantity_text)

            if new_quantity <= 0:
                flash("Quantity must be greater than 0.", "error")

                cursor.execute(
                    "SELECT * FROM books WHERE book_id = %s",
                    (book_id,)
                )

                book = cursor.fetchone()

                cursor.close()
                connection.close()

                return render_template(
                    "edit_book.html",
                    book=book
                )

            # Get current book information
            cursor.execute(
                """
                SELECT quantity, available_quantity
                FROM books
                WHERE book_id = %s
                """,
                (book_id,)
            )

            current_book = cursor.fetchone()

            if current_book is None:
                flash("Book not found.", "error")

                cursor.close()
                connection.close()

                return redirect(url_for("books"))

            old_quantity = int(current_book[0])
            old_available = int(current_book[1])

            # Calculate how many copies are currently issued
            issued_count = old_quantity - old_available

            # Don't allow total quantity to become less than
            # the number of currently issued copies
            if new_quantity < issued_count:

                flash(
                    f"Quantity cannot be less than {issued_count} "
                    f"because {issued_count} copies are currently issued.",
                    "error"
                )

                cursor.execute(
                    "SELECT * FROM books WHERE book_id = %s",
                    (book_id,)
                )

                book = cursor.fetchone()

                cursor.close()
                connection.close()

                return render_template(
                    "edit_book.html",
                    book=book
                )

            new_available = new_quantity - issued_count

            cursor.execute(
                """
                UPDATE books
                SET title = %s,
                    author = %s,
                    category = %s,
                    quantity = %s,
                    available_quantity = %s
                WHERE book_id = %s
                """,
                (
                    title,
                    author,
                    category,
                    new_quantity,
                    new_available,
                    book_id
                )
            )

            connection.commit()

            flash("Book updated successfully!", "success")

            cursor.close()
            connection.close()

            return redirect(url_for("books"))

        except ValueError:

            flash(
                "Quantity must be a valid number.",
                "error"
            )

    # GET request
    cursor.execute(
        "SELECT * FROM books WHERE book_id = %s",
        (book_id,)
    )

    book = cursor.fetchone()

    cursor.close()
    connection.close()

    if book is None:
        flash("Book not found.", "error")
        return redirect(url_for("books"))

    return render_template(
        "edit_book.html",
        book=book
    )

@app.route("/users/delete/<int:user_id>", methods=["POST"])
@login_required
def delete_user(user_id):

    connection = create_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT name FROM users WHERE user_id = %s",
            (user_id,)
        )

        user = cursor.fetchone()

        if not user:
            flash("User not found.", "error")
            return redirect(url_for("users"))

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM transactions
            WHERE user_id = %s
            """,
            (user_id,)
        )

        transaction_count = cursor.fetchone()[0]

        if transaction_count > 0:
            flash(
                "This user cannot be deleted because they have transaction history.",
                "error"
            )
        else:
            cursor.execute(
                "DELETE FROM users WHERE user_id = %s",
                (user_id,)
            )

            connection.commit()

            flash(
                f"User '{user[0]}' deleted successfully.",
                "success"
            )

    except Exception as e:
        connection.rollback()
        print("Database error:", e)

        flash(
            "Unable to delete the user.",
            "error"
        )

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("users"))

@app.route("/users/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
def edit_user(user_id):

    connection = create_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()

        if not name or not email or not phone:
            flash("Please fill in all fields.", "error")

            cursor.execute(
                "SELECT * FROM users WHERE user_id = %s",
                (user_id,)
            )

            user = cursor.fetchone()

            cursor.close()
            connection.close()

            return render_template(
                "edit_user.html",
                user=user
            )

        try:
            cursor.execute(
                """
                UPDATE users
                SET name = %s,
                    email = %s,
                    phone = %s
                WHERE user_id = %s
                """,
                (name, email, phone, user_id)
            )

            connection.commit()

            flash("User updated successfully!", "success")

        except Exception as e:

            connection.rollback()

            if "Duplicate entry" in str(e):
                flash("This email is already registered.", "error")
            else:
                flash("Unable to update the user.", "error")

            cursor.close()
            connection.close()

            return redirect(url_for("users"))

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("users"))

    cursor.execute(
        "SELECT * FROM users WHERE user_id = %s",
        (user_id,)
    )

    user = cursor.fetchone()

    cursor.close()
    connection.close()

    if user is None:
        flash("User not found.", "error")
        return redirect(url_for("users"))

    return render_template(
        "edit_user.html",
        user=user
    )

if __name__ == "__main__":
    app.run(debug=True)