from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Book, Genre, BorrowRequest
import datetime


class StudentRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)
    student_id = forms.CharField(max_length=20, required=True)
    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'student_id', 'phone', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_STUDENT
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.student_id = self.cleaned_data['student_id']
        user.phone = self.cleaned_data.get('phone', '')
        if commit:
            user.save()
        return user


class LibrarianRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_LIBRARIAN
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class CustomLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username', 'autofocus': True}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'genre', 'isbn', 'publisher', 'publication_year',
                  'description', 'total_copies', 'available_copies']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean(self):
        cleaned_data = super().clean()
        total = cleaned_data.get('total_copies')
        available = cleaned_data.get('available_copies')
        if total is not None and available is not None:
            if available > total:
                raise forms.ValidationError("Available copies cannot exceed total copies.")
        return cleaned_data


class GenreForm(forms.ModelForm):
    class Meta:
        model = Genre
        fields = ['name', 'description']


class BorrowRequestApprovalForm(forms.ModelForm):
    due_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        initial=lambda: (datetime.date.today() + datetime.timedelta(days=14)).strftime('%Y-%m-%d')
    )

    class Meta:
        model = BorrowRequest
        fields = ['due_date', 'librarian_note']


class BookSearchForm(forms.Form):
    q = forms.CharField(required=False, label='Search', widget=forms.TextInput(attrs={'placeholder': 'Search books...'}))
    genre = forms.ModelChoiceField(queryset=Genre.objects.all(), required=False, empty_label='All Genres')
    availability = forms.ChoiceField(
        required=False,
        choices=[('', 'All'), ('available', 'Available'), ('unavailable', 'Unavailable')],
    )


# Automatically add CSS classes to all form fields
def _add_widget_classes():
    import django.forms as df
    for form_class in [StudentRegistrationForm, LibrarianRegistrationForm, CustomLoginForm,
                       BookForm, GenreForm, BorrowRequestApprovalForm, BookSearchForm]:
        for field in form_class.base_fields.values():
            if hasattr(field, 'widget'):
                w = field.widget
                existing = w.attrs.get('class', '')
                if isinstance(w, (df.TextInput, df.EmailInput, df.NumberInput, df.PasswordInput, df.DateInput, df.URLInput)):
                    w.attrs['class'] = (existing + ' form-control').strip()
                elif isinstance(w, df.Textarea):
                    w.attrs['class'] = (existing + ' form-control').strip()
                elif isinstance(w, df.Select):
                    w.attrs['class'] = (existing + ' form-control').strip()

_add_widget_classes()
