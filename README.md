# Online Quiz System

A simple **Online Quiz System** built with **Python Flask**, **SQLite**, **HTML**, **CSS**, and **Bootstrap 5**.  
Suitable for MCA students, academic projects, and placement interview demonstrations.

## Features

- User Registration and Login
- Start Quiz (MCQ - Multiple Choice Questions)
- Submit Quiz
- Automatic Score Calculation
- Result Page with Pass/Fail status
- View Previous Scores (Score History)

## Technology Stack

| Layer      | Technology        |
|-----------|-------------------|
| Backend   | Python Flask      |
| Database  | SQLite            |
| Frontend  | HTML, CSS         |
| UI Framework | Bootstrap 5    |

## Project Structure

```
online-quiz-system/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── quiz.db                # SQLite database (auto-created)
├── README.md
├── static/
│   └── css/
│       └── style.css      # Custom styles
└── templates/
    ├── base.html          # Base layout with navbar
    ├── home.html          # Home page
    ├── register.html      # Registration page
    ├── login.html         # Login page
    ├── quiz.html          # Quiz page (MCQ)
    ├── result.html        # Result page
    └── scores.html        # Score history page
```

## Database Tables

### Users
| Column     | Type    | Description          |
|-----------|---------|----------------------|
| id        | INTEGER | Primary key          |
| username  | TEXT    | Unique username      |
| email     | TEXT    | Unique email         |
| password  | TEXT    | Hashed password      |
| created_at| TEXT    | Registration date    |

### Questions
| Column         | Type | Description              |
|---------------|------|--------------------------|
| id            | INT  | Primary key              |
| question_text | TEXT | Question                 |
| option_a-d    | TEXT | Four options             |
| correct_option| TEXT | Correct answer (A/B/C/D) |

### Results
| Column          | Type    | Description           |
|----------------|---------|-----------------------|
| id             | INTEGER | Primary key           |
| user_id        | INTEGER | Foreign key to users  |
| score          | INTEGER | Correct answers       |
| total_questions| INTEGER | Total questions       |
| percentage     | REAL    | Score percentage      |
| submitted_at   | TEXT    | Submission timestamp  |

## Installation & Setup

### 1. Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### 2. Clone or download the project

```bash
cd "online quize system"
```

### 3. Create virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

Open your browser and visit: **http://127.0.0.1:5000**

## How to Use

1. **Register** a new account from the Register page.
2. **Login** with your username and password.
3. Click **Start Quiz** to begin the MCQ quiz.
4. Select answers for all questions and click **Submit Quiz**.
5. View your **Result** with score and percentage.
6. Check **My Scores** to see all previous attempts.

## Sample Questions

The app automatically loads **10 sample MCQ questions** on first run covering:
- HTML, CSS, HTTP
- Python, Flask, SQLite
- Basic computer science concepts

## Screenshots (Pages)

| Page          | Route      |
|--------------|------------|
| Home         | `/`        |
| Register     | `/register`|
| Login        | `/login`   |
| Quiz         | `/quiz`    |
| Result       | `/submit`  |
| Score History| `/scores`  |

## Interview Talking Points

- **Flask routing** – RESTful-style routes for each page
- **SQLite integration** – Lightweight relational database
- **Session management** – User login state with Flask sessions
- **Password hashing** – Secure storage using Werkzeug
- **CRUD operations** – Create users, read questions, store results
- **Bootstrap UI** – Responsive, mobile-friendly design

## Future Enhancements (Optional)

- Admin panel to add/edit questions
- Quiz timer
- Category-wise quizzes
- Leaderboard
- Export results to PDF

## Author

MCA Student Project – Online Quiz System

## License

This project is free to use for educational purposes.
