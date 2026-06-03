from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Book, Genre, BorrowRequest


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'first_name', 'last_name', 'email', 'role', 'student_id']
    list_filter = ['role', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Library Info', {'fields': ('role', 'student_id', 'phone')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Library Info', {'fields': ('role', 'student_id', 'phone')}),
    )


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'genre', 'isbn', 'total_copies', 'available_copies']
    list_filter = ['genre']
    search_fields = ['title', 'author', 'isbn']


@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ['student', 'book', 'status', 'requested_on', 'due_date', 'returned_on', 'fine_amount']
    list_filter = ['status']
    search_fields = ['student__username', 'book__title']
    readonly_fields = ['requested_on']
