import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_project.settings')
django.setup()

from django.utils import timezone
from library.models import User, Genre, Book, BorrowRequest
import datetime

# Genres
genres = ['Fiction', 'Science', 'History', 'Technology', 'Biography', 'Mystery', 'Romance', 'Philosophy']
genre_objs = {g: Genre.objects.get_or_create(name=g)[0] for g in genres}

# Superuser
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@library.ug', 'admin123', role='librarian', first_name='Admin')

# Librarian
if not User.objects.filter(username='librarian1').exists():
    User.objects.create_user('librarian1', 'lib@library.ug', 'lib123456', role='librarian',
                             first_name='Sarah', last_name='Nakamya')

# Students
if not User.objects.filter(username='student1').exists():
    User.objects.create_user('student1', 's1@uni.ac.ug', 'stu123456', role='student',
                             first_name='David', last_name='Opio', student_id='STU001')
if not User.objects.filter(username='student2').exists():
    User.objects.create_user('student2', 's2@uni.ac.ug', 'stu123456', role='student',
                             first_name='Grace', last_name='Atim', student_id='STU002')

# Books
books_data = [
    ('Things Fall Apart', 'Chinua Achebe', 'Fiction', '9780385474542', 'Heinemann', 1958,
     'A classic novel about Igbo society in Nigeria before and during colonization.', 5, 4),
    ('The River Between', 'Ngugi wa Thiongo', 'Fiction', '9780435905491', 'Heinemann', 1965,
     'A story of two communities divided by a river and the fight for identity.', 3, 2),
    ('A Brief History of Time', 'Stephen Hawking', 'Science', '9780553380163', 'Bantam Books', 1988,
     'An exploration of cosmology and the universe by the renowned physicist.', 4, 3),
    ('Clean Code', 'Robert C. Martin', 'Technology', '9780132350884', 'Prentice Hall', 2008,
     'A handbook of agile software craftsmanship and best practices.', 6, 5),
    ('Sapiens', 'Yuval Noah Harari', 'History', '9780062316097', 'Harper', 2011,
     'A brief history of humankind from the Stone Age to the present.', 4, 4),
    ('The Great Gatsby', 'F. Scott Fitzgerald', 'Fiction', '9780743273565', 'Scribner', 1925,
     'A novel about the mysterious millionaire Jay Gatsby and the Jazz Age.', 3, 3),
    ('Deep Learning', 'Ian Goodfellow', 'Technology', '9780262035613', 'MIT Press', 2016,
     'The leading textbook on deep learning and neural networks.', 2, 2),
    ('Long Walk to Freedom', 'Nelson Mandela', 'Biography', '9780316548182', 'Little Brown', 1994,
     "Nelson Mandela's autobiography, spanning his childhood to presidency.", 3, 2),
    ('The Murder of Roger Ackroyd', 'Agatha Christie', 'Mystery', '9780007527526', 'HarperCollins', 1926,
     'One of the most celebrated mystery novels ever written.', 4, 4),
    ('Atomic Habits', 'James Clear', 'Philosophy', '9780735211292', 'Avery', 2018,
     'A proven framework for getting 1% better every day.', 5, 5),
    ('Python Crash Course', 'Eric Matthes', 'Technology', '9781593279288', 'No Starch Press', 2019,
     'A hands-on, project-based introduction to Python programming.', 4, 3),
    ('Pride and Prejudice', 'Jane Austen', 'Romance', '9780141439518', 'Penguin', 1813,
     'The beloved story of Elizabeth Bennet and Mr. Darcy.', 3, 3),
]

for title, author, genre, isbn, pub, year, desc, total, avail in books_data:
    Book.objects.get_or_create(isbn=isbn, defaults={
        'title': title, 'author': author, 'genre': genre_objs[genre],
        'publisher': pub, 'publication_year': year, 'description': desc,
        'total_copies': total, 'available_copies': avail,
    })

# Sample borrow requests
student1 = User.objects.get(username='student1')
student2 = User.objects.get(username='student2')

book1 = Book.objects.get(isbn='9780553380163')
book2 = Book.objects.get(isbn='9780062316097')

# Active borrow (overdue)
if not BorrowRequest.objects.filter(student=student1, book=book1, status='approved').exists():
    br = BorrowRequest.objects.create(
        student=student1, book=book1, status='approved',
        approved_on=timezone.now() - datetime.timedelta(days=18),
        due_date=datetime.date.today() - datetime.timedelta(days=4),
    )
    book1.available_copies -= 1
    book1.save()

# Pending
if not BorrowRequest.objects.filter(student=student2, book=book2, status='pending').exists():
    BorrowRequest.objects.create(student=student2, book=book2, status='pending')

print("✅ Seed data created successfully!")
print("\n📋 Demo Accounts:")
print("  Admin/Librarian: admin / admin123")
print("  Librarian: librarian1 / lib123456")
print("  Student 1: student1 / stu123456")
print("  Student 2: student2 / stu123456")
