from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from decimal import Decimal


class User(AbstractUser):
    ROLE_STUDENT = 'student'
    ROLE_LIBRARIAN = 'librarian'
    ROLE_CHOICES = [
        (ROLE_STUDENT, 'Student'),
        (ROLE_LIBRARIAN, 'Librarian'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)
    student_id = models.CharField(max_length=20, blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)

    def is_student(self):
        return self.role == self.ROLE_STUDENT

    def is_librarian(self):
        return self.role == self.ROLE_LIBRARIAN

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    genre = models.ForeignKey(Genre, on_delete=models.SET_NULL, null=True, related_name='books')
    isbn = models.CharField(max_length=13, unique=True)
    publisher = models.CharField(max_length=200, blank=True)
    publication_year = models.IntegerField(null=True, blank=True)
    description = models.TextField(blank=True)
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} by {self.author}"

    @property
    def is_available(self):
        return self.available_copies > 0

    class Meta:
        ordering = ['title']


class BorrowRequest(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_RETURNED = 'returned'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved / Borrowed'),
        (STATUS_RETURNED, 'Returned'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    FINE_PER_DAY = Decimal('100.00')

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrow_requests')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrow_requests')
    requested_on = models.DateTimeField(auto_now_add=True)
    approved_on = models.DateTimeField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    returned_on = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    librarian_note = models.TextField(blank=True)
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    fine_paid = models.BooleanField(default=False)

    def calculate_fine(self):
        if self.status == self.STATUS_APPROVED and self.due_date:
            today = timezone.now().date()
            if today > self.due_date:
                overdue_days = (today - self.due_date).days
                return overdue_days * self.FINE_PER_DAY
        return Decimal('0.00')

    @property
    def is_overdue(self):
        if self.status == self.STATUS_APPROVED and self.due_date:
            return timezone.now().date() > self.due_date
        return False

    @property
    def overdue_days(self):
        if self.is_overdue and self.due_date:
            return (timezone.now().date() - self.due_date).days
        return 0

    @property
    def current_fine(self):
        return self.calculate_fine()

    def __str__(self):
        return f"{self.student.username} - {self.book.title} [{self.status}]"

    class Meta:
        ordering = ['-requested_on']
