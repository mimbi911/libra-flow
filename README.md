# 📚 LibraFlow – Library Book Management System

A full-featured Django web application for managing a library with role-based access for students and librarians.

## Features
- **Dual role system**: Separate login for Students and Librarians
- **Book catalogue**: Paginated browsing with search by title, author, genre + availability filter
- **Borrow workflow**: Student requests → Librarian approves → System updates stock
- **Fine engine**: Auto-calculates UGX 100/day for overdue books
- **Return system**: Librarians mark returns; fine is recorded permanently
- **Admin panel**: Full Django admin at `/admin/`

## Quick Start

```bash
# 1. Install dependencies
pip install django

# 2. Run migrations
python manage.py migrate

# 3. Seed demo data (books, genres, users)
python seed_data.py

# 4. Start server
python manage.py runserver
```

## Demo Accounts (after running seed_data.py)

| Role       | Username    | Password    |
|------------|-------------|-------------|
| Admin      | admin       | admin123    |
| Librarian  | librarian1  | lib123456   |
| Student    | student1    | stu123456   |
| Student    | student2    | stu123456   |

## URL Map
| URL | Description |
|-----|-------------|
| `/` | Home / Landing page |
| `/login/` | Login |
| `/register/student/` | Student registration |
| `/register/librarian/` | Librarian registration |
| `/books/` | Browse + search books (paginated) |
| `/books/<id>/` | Book detail |
| `/books/<id>/request/` | Request to borrow |
| `/my-borrows/` | Student's active/pending/history |
| `/dashboard/` | Student dashboard |
| `/librarian/` | Librarian dashboard |
| `/librarian/requests/` | Manage all requests |
| `/librarian/books/add/` | Add new book |
| `/librarian/overdue/` | Overdue books & fines |
| `/admin/` | Django admin panel |

## Project Structure
```
library_project/
├── library/
│   ├── models.py      # User, Book, Genre, BorrowRequest
│   ├── views.py       # All view logic
│   ├── forms.py       # Registration, book, search forms
│   ├── urls.py        # URL routing
│   └── admin.py       # Admin config
├── templates/library/ # All HTML templates
├── static/css/        # Custom CSS
├── seed_data.py       # Demo data loader
└── manage.py
```

## Fine Calculation
- Fine rate: **UGX 100 per day**
- Auto-calculated on every page load (no cron needed)
- Final fine saved to DB on book return
- Configurable via `BorrowRequest.FINE_PER_DAY`
