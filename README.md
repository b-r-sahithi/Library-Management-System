# Library Management System

A web-based Library Management System developed using Python, Flask, and MySQL.

The application allows an administrator to manage books, library users, and book issue/return transactions through a responsive web interface.

## Features

### Admin Authentication
- Secure admin login
- Session-based authentication
- Protected management routes
- Logout functionality

### Book Management
- Add new books
- View all books
- Search books by title, author, or category
- Edit book details
- Delete books safely
- Track total and available quantities
- Category-based book classification

### User Management
- Register library users
- View users
- Edit user information
- Delete users safely
- Email and phone management

### Issue Management
- Select registered users
- Select available books
- Issue books through the web interface
- Automatically update available quantity

### Return Management
- View currently issued books
- Return books
- Automatically update available quantity
- Record return date

### Transaction Management
- View complete transaction history
- Track issue dates
- Track return dates
- View transaction status

### Dashboard
- Total books
- Registered users
- Currently issued books
- Recent transactions
- Quick navigation

## Technologies Used

- Python
- Flask
- MySQL
- HTML5
- CSS3
- JavaScript
- Jinja2
- mysql-connector-python
- python-dotenv

## Project Structure

```text
Library Management System/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env
│
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── books.html
│   ├── add_book.html
│   ├── edit_book.html
│   ├── users.html
│   ├── add_user.html
│   ├── edit_user.html
│   ├── issue_book.html
│   ├── return_book.html
│   └── transactions.html
│
└── static/
    └── css/
        └── style.css