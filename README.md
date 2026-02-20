# Task Manager — Technical Exam

A command-line Task Management application built with Python, demonstrating OOP principles, data structures, and MongoDB integration.

## Features
- Add, list, update, complete, and delete tasks
- Filter tasks by status, priority, or due date
- Sort tasks by due date or priority
- Tasks persisted in MongoDB
- Property-based validation for data integrity
- In-memory caching for performance

## Requirements
- Python 3.11+
- MongoDB (local or Atlas)

## Setup

### 1. Create Virtual Environment & Install Dependencies
```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### 2. Configure MongoDB
Copy `.env.example` to `.env` and update the connection string:
```
MONGO_URI=mongodb://localhost:27017 (yours may vary)
MONGO_DB=taskdb
```

Make sure MongoDB is running (e.g., `net start MongoDB` on Windows).

### 3. Run CLI Commands (Example)

**Add a task:**
```bash
python cli.py add --title "Buy groceries" --priority low --description "Get groceries for dinner"
```

**List all tasks:**
```bash
python cli.py list
```

**Filter tasks by status:**
```bash
python cli.py list --status pending
python cli.py list --status completed
```

**Filter tasks by priority:**
```bash
python cli.py list --priority high
python cli.py list --priority medium
```

**Sort tasks by due date (earliest first):**
```bash
python cli.py list --sort-by due_date
```

**Sort tasks by priority (highest first):**
```bash
python cli.py list --sort-by priority
```

**Update a task:**
```bash
python cli.py update --id <TASK_ID> --title "New title" --priority high
```

**Mark task as completed:**
```bash
python cli.py complete --id <TASK_ID>
```

**Delete a task:**
```bash
python cli.py delete --id <TASK_ID>
```
Notes:
- The app fetches tasks from MongoDB and performs sorting/filtering in-memory using custom algorithms to demonstrate data-structures/algorithms knowledge.
- See inline docstrings for usage details.
