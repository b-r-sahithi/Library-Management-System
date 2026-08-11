from database import create_connection


def add_user():
    name = input("Enter user name: ")
    email = input("Enter email: ")
    phone = input("Enter phone number: ")

    connection = create_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO users (name, email, phone)
        VALUES (%s, %s, %s)
    """

    values = (name, email, phone)

    try:
        cursor.execute(query, values)
        connection.commit()
        print("\nUser added successfully!")

    except Exception as e:
        print("\nError:", e)

    finally:
        cursor.close()
        connection.close()


def view_users():
    connection = create_connection()
    cursor = connection.cursor()

    query = "SELECT * FROM users"
    cursor.execute(query)

    users = cursor.fetchall()

    print("\n========== USER LIST ==========")

    if not users:
        print("No users found.")
    else:
        for user in users:
            print(
                f"ID: {user[0]} | "
                f"Name: {user[1]} | "
                f"Email: {user[2]} | "
                f"Phone: {user[3]}"
            )

    cursor.close()
    connection.close()

