from django import forms

from .models import Category, Transaction


class TransactionForm(forms.ModelForm):
    """Form for logging an income or expense transaction."""

    class Meta:
        model = Transaction
        fields = ['type', 'amount', 'category', 'date', 'description']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.TextInput(attrs={'placeholder': 'Optional note (e.g. Lunch, Uber)'}),
        }


class CategoryForm(forms.ModelForm):
    """Form for creating a new category."""

    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Groceries'}),
        }
