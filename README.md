# Task Manager Project

A web-based task management system that allows individuals and teams to create, track, and manage their tasks efficiently. Built with a Flask backend and a lightweight HTML/CSS frontend, using MySQL (via XAMPP) for data storage.

## Features

- **User Authentication** — Secure login and registration system to protect user data
- **Task Management (CRUD)** — Create, view, update, and delete tasks
- **Organized Task Tracking** — Manage tasks for individual or organizational use
- **Responsive UI** — Clean, user-friendly interface built with HTML and CSS
- **Persistent Storage** — All task and user data stored in a MySQL database

## Tech Stack

- **Frontend:** HTML, CSS
- **Backend:** Python (Flask)
- **Database:** MySQL (via XAMPP)
- **Server:** XAMPP (Apache + MySQL)

## Getting Started

### Prerequisites
- Python 3.x installed
- XAMPP installed (for Apache and MySQL)
- Flask installed (`pip install flask`)

### Installation

1. Clone the repository
```bash
   git clone https://github.com/mass-mj/Task-Manager-Project.git
   cd Task-Manager-Project
```

2. Start XAMPP and enable **Apache** and **MySQL** modules

3. Create the database
   - Open phpMyAdmin (`http://localhost/phpmyadmin`)
   - Create a new database for the project
   - Import the provided SQL schema (if available) or set up the required tables

4. Configure database connection
   - Update the database credentials (host, username, password, database name) in the Flask app's configuration file

5. Install dependencies
```bash
   pip install -r requirements.txt
```

6. Run the application
```bash
   python app.py
```

7. Open your browser and go to `http://localhost:5000`

## Usage

1. Register a new account or log in with existing credentials
2. Add new tasks with relevant details
3. Edit or update task information as needed
4. Delete completed or unwanted tasks
5. View all tasks in an organized list

## Future Improvements

- Task prioritization and due dates
- Status filtering (pending, in-progress, completed)
- Dashboard with task statistics
- Email notifications/reminders

## Author

**Manoj Akumalla**
[LinkedIn](https://www.linkedin.com/in/akumalla-manoj/) | [GitHub](https://github.com/mass-mj)
