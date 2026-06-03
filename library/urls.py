from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Auth
    path('register/student/', views.register_student, name='register_student'),
    path('register/librarian/', views.register_librarian, name='register_librarian'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Books
    path('books/', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/<int:pk>/request/', views.request_borrow, name='request_borrow'),

    # Student
    path('my-borrows/', views.my_borrows, name='my_borrows'),
    path('dashboard/', views.student_dashboard, name='student_dashboard'),

    # Librarian
    path('librarian/', views.librarian_dashboard, name='librarian_dashboard'),
    path('librarian/requests/', views.manage_requests, name='manage_requests'),
    path('librarian/requests/<int:pk>/approve/', views.approve_request, name='approve_request'),
    path('librarian/requests/<int:pk>/reject/', views.reject_request, name='reject_request'),
    path('librarian/requests/<int:pk>/return/', views.return_book, name='return_book'),
    path('librarian/books/add/', views.add_book, name='add_book'),
    path('librarian/books/<int:pk>/edit/', views.edit_book, name='edit_book'),
    path('librarian/books/<int:pk>/delete/', views.delete_book, name='delete_book'),
    path('librarian/genres/', views.manage_genres, name='manage_genres'),
    path('librarian/genres/<int:pk>/delete/', views.delete_genre, name='delete_genre'),
    path('librarian/overdue/', views.overdue_list, name='overdue_list'),
]
