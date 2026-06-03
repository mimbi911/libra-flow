from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from django.http import HttpResponseForbidden
from .models import User, Book, Genre, BorrowRequest
from .forms import (StudentRegistrationForm, LibrarianRegistrationForm, CustomLoginForm,
                    BookForm, GenreForm, BorrowRequestApprovalForm, BookSearchForm)
import datetime


# ─── Auth ───────────────────────────────────────────────────────────────────

def home(request):
    if request.user.is_authenticated:
        if request.user.is_librarian():
            return redirect('librarian_dashboard')
        return redirect('student_dashboard')
    return render(request, 'library/home.html')


def register_student(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your student account has been created.')
            return redirect('student_dashboard')
    else:
        form = StudentRegistrationForm()
    return render(request, 'library/register.html', {'form': form, 'role': 'Student'})


def register_librarian(request):
    if request.method == 'POST':
        form = LibrarianRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your librarian account has been created.')
            return redirect('librarian_dashboard')
    else:
        form = LibrarianRegistrationForm()
    return render(request, 'library/register.html', {'form': form, 'role': 'Librarian'})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            if user.is_librarian():
                return redirect('librarian_dashboard')
            return redirect('student_dashboard')
    else:
        form = CustomLoginForm()
    return render(request, 'library/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


# ─── Student Views ───────────────────────────────────────────────────────────

@login_required
def student_dashboard(request):
    if not request.user.is_student():
        return redirect('librarian_dashboard')
    active_borrows = BorrowRequest.objects.filter(
        student=request.user, status=BorrowRequest.STATUS_APPROVED
    ).select_related('book')
    pending = BorrowRequest.objects.filter(
        student=request.user, status=BorrowRequest.STATUS_PENDING
    ).count()
    total_fines = sum(b.current_fine for b in active_borrows)
    recent_requests = BorrowRequest.objects.filter(student=request.user)[:5]
    return render(request, 'library/student_dashboard.html', {
        'active_borrows': active_borrows,
        'pending_count': pending,
        'total_fines': total_fines,
        'recent_requests': recent_requests,
    })


@login_required
def book_list(request):
    form = BookSearchForm(request.GET)
    books = Book.objects.select_related('genre').all()

    q = request.GET.get('q', '').strip()
    genre = request.GET.get('genre', '')
    availability = request.GET.get('availability', '')

    if q:
        books = books.filter(Q(title__icontains=q) | Q(author__icontains=q) | Q(genre__name__icontains=q))
    if genre:
        books = books.filter(genre_id=genre)
    if availability == 'available':
        books = books.filter(available_copies__gt=0)
    elif availability == 'unavailable':
        books = books.filter(available_copies=0)

    paginator = Paginator(books, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    # Check which books the student already has pending/active requests for
    existing_requests = set()
    if request.user.is_authenticated and request.user.is_student():
        existing_requests = set(BorrowRequest.objects.filter(
            student=request.user,
            status__in=[BorrowRequest.STATUS_PENDING, BorrowRequest.STATUS_APPROVED]
        ).values_list('book_id', flat=True))

    return render(request, 'library/book_list.html', {
        'page_obj': page_obj,
        'form': form,
        'search_query': q,
        'existing_requests': existing_requests,
    })


@login_required
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    existing = None
    if request.user.is_student():
        existing = BorrowRequest.objects.filter(
            student=request.user, book=book,
            status__in=[BorrowRequest.STATUS_PENDING, BorrowRequest.STATUS_APPROVED]
        ).first()
    return render(request, 'library/book_detail.html', {'book': book, 'existing_request': existing})


@login_required
def request_borrow(request, pk):
    if not request.user.is_student():
        return HttpResponseForbidden()
    book = get_object_or_404(Book, pk=pk)
    # Check if already requested
    existing = BorrowRequest.objects.filter(
        student=request.user, book=book,
        status__in=[BorrowRequest.STATUS_PENDING, BorrowRequest.STATUS_APPROVED]
    ).first()
    if existing:
        messages.warning(request, 'You already have an active or pending request for this book.')
        return redirect('book_detail', pk=pk)
    if not book.is_available:
        messages.error(request, 'This book is currently not available.')
        return redirect('book_detail', pk=pk)
    BorrowRequest.objects.create(student=request.user, book=book)
    messages.success(request, f'Borrow request for "{book.title}" submitted! Awaiting librarian approval.')
    return redirect('my_borrows')


@login_required
def my_borrows(request):
    if not request.user.is_student():
        return redirect('librarian_dashboard')
    requests = BorrowRequest.objects.filter(student=request.user).select_related('book')
    active = requests.filter(status=BorrowRequest.STATUS_APPROVED)
    pending = requests.filter(status=BorrowRequest.STATUS_PENDING)
    history = requests.filter(status__in=[BorrowRequest.STATUS_RETURNED, BorrowRequest.STATUS_REJECTED])
    return render(request, 'library/my_borrows.html', {
        'active_borrows': active,
        'pending_requests': pending,
        'history': history,
    })


# ─── Librarian Views ─────────────────────────────────────────────────────────

def librarian_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_librarian():
            messages.error(request, 'Access denied. Librarians only.')
            return redirect('student_dashboard')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


@librarian_required
def librarian_dashboard(request):
    pending = BorrowRequest.objects.filter(status=BorrowRequest.STATUS_PENDING).count()
    active = BorrowRequest.objects.filter(status=BorrowRequest.STATUS_APPROVED).count()
    overdue = [b for b in BorrowRequest.objects.filter(status=BorrowRequest.STATUS_APPROVED) if b.is_overdue]
    total_books = Book.objects.count()
    recent_requests = BorrowRequest.objects.select_related('student', 'book')[:8]
    return render(request, 'library/librarian_dashboard.html', {
        'pending_count': pending,
        'active_count': active,
        'overdue_count': len(overdue),
        'total_books': total_books,
        'recent_requests': recent_requests,
    })


@librarian_required
def manage_requests(request):
    status_filter = request.GET.get('status', 'pending')
    all_requests = BorrowRequest.objects.select_related('student', 'book').all()
    if status_filter and status_filter != 'all':
        all_requests = all_requests.filter(status=status_filter)
    paginator = Paginator(all_requests, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'library/manage_requests.html', {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'status_choices': BorrowRequest.STATUS_CHOICES,
    })


@librarian_required
def approve_request(request, pk):
    borrow = get_object_or_404(BorrowRequest, pk=pk, status=BorrowRequest.STATUS_PENDING)
    if request.method == 'POST':
        form = BorrowRequestApprovalForm(request.POST, instance=borrow)
        if form.is_valid():
            borrow = form.save(commit=False)
            borrow.status = BorrowRequest.STATUS_APPROVED
            borrow.approved_on = timezone.now()
            borrow.book.available_copies = max(0, borrow.book.available_copies - 1)
            borrow.book.save()
            borrow.save()
            messages.success(request, f'Request approved. "{borrow.book.title}" issued to {borrow.student.get_full_name()}.')
            return redirect('manage_requests')
    else:
        initial_due = datetime.date.today() + datetime.timedelta(days=14)
        form = BorrowRequestApprovalForm(instance=borrow, initial={'due_date': initial_due})
    return render(request, 'library/approve_request.html', {'form': form, 'borrow': borrow})


@librarian_required
def reject_request(request, pk):
    borrow = get_object_or_404(BorrowRequest, pk=pk, status=BorrowRequest.STATUS_PENDING)
    if request.method == 'POST':
        note = request.POST.get('librarian_note', '')
        borrow.status = BorrowRequest.STATUS_REJECTED
        borrow.librarian_note = note
        borrow.save()
        messages.info(request, f'Request rejected for "{borrow.book.title}".')
        return redirect('manage_requests')
    return render(request, 'library/reject_request.html', {'borrow': borrow})


@librarian_required
def return_book(request, pk):
    borrow = get_object_or_404(BorrowRequest, pk=pk, status=BorrowRequest.STATUS_APPROVED)
    fine = borrow.current_fine
    if request.method == 'POST':
        borrow.status = BorrowRequest.STATUS_RETURNED
        borrow.returned_on = timezone.now()
        borrow.fine_amount = fine
        borrow.book.available_copies += 1
        borrow.book.save()
        borrow.save()
        messages.success(request, f'"{borrow.book.title}" returned by {borrow.student.get_full_name()}. Fine: UGX {fine}.')
        return redirect('manage_requests')
    return render(request, 'library/return_book.html', {'borrow': borrow, 'fine': fine})


# ─── Book CRUD (Librarian) ───────────────────────────────────────────────────

@librarian_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'"{book.title}" added to catalogue.')
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form, 'action': 'Add'})


@librarian_required
def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{book.title}" updated.')
            return redirect('book_list')
    else:
        form = BookForm(instance=book)
    return render(request, 'library/book_form.html', {'form': form, 'action': 'Edit', 'book': book})


@librarian_required
def delete_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'"{title}" deleted from catalogue.')
        return redirect('book_list')
    return render(request, 'library/delete_book.html', {'book': book})


@librarian_required
def manage_genres(request):
    genres = Genre.objects.all()
    if request.method == 'POST':
        form = GenreForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Genre added.')
            return redirect('manage_genres')
    else:
        form = GenreForm()
    return render(request, 'library/manage_genres.html', {'genres': genres, 'form': form})


@librarian_required
def delete_genre(request, pk):
    genre = get_object_or_404(Genre, pk=pk)
    if request.method == 'POST':
        genre.delete()
        messages.success(request, 'Genre deleted.')
        return redirect('manage_genres')
    return render(request, 'library/delete_genre.html', {'genre': genre})


@librarian_required
def overdue_list(request):
    active_borrows = BorrowRequest.objects.filter(
        status=BorrowRequest.STATUS_APPROVED
    ).select_related('student', 'book')
    overdue = [b for b in active_borrows if b.is_overdue]
    return render(request, 'library/overdue_list.html', {'overdue_borrows': overdue})
