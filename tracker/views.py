from datetime import date

from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CategoryForm, TransactionForm
from .models import Category, Transaction

DEFAULT_CATEGORIES = ['Food', 'Rent', 'Travel', 'Utilities', 'Salary', 'Other']


def _ensure_default_categories() -> None:
    if not Category.objects.exists():
        Category.objects.bulk_create([Category(name=name) for name in DEFAULT_CATEGORIES])


def dashboard(request):
    """Display monthly summary, category breakdown, and transaction list."""
    _ensure_default_categories()

    today = date.today()
    month_param = request.GET.get('month')
    if month_param:
        try:
            year_str, month_str = month_param.split('-')
            selected_year, selected_month = int(year_str), int(month_str)
        except ValueError:
            selected_year, selected_month = today.year, today.month
    else:
        selected_year, selected_month = today.year, today.month

    month_transactions = Transaction.objects.filter(
        date__year=selected_year,
        date__month=selected_month,
    ).select_related('category')

    total_income = (
        month_transactions.filter(type=Transaction.INCOME).aggregate(total=Sum('amount'))['total'] or 0
    )
    total_expense = (
        month_transactions.filter(type=Transaction.EXPENSE).aggregate(total=Sum('amount'))['total'] or 0
    )
    net_balance = total_income - total_expense

    category_breakdown = (
        month_transactions.filter(type=Transaction.EXPENSE)
        .values('category__name')
        .annotate(total=Sum('amount'), count=Count('id'))
        .order_by('-total')
    )

    if request.method == 'POST':
        if 'add_category' in request.POST:
            cat_form = CategoryForm(request.POST)
            tx_form = TransactionForm()
            if cat_form.is_valid():
                cat_form.save()
                return redirect(f"/?month={selected_year:04d}-{selected_month:02d}")
        else:
            tx_form = TransactionForm(request.POST)
            cat_form = CategoryForm()
            if tx_form.is_valid():
                tx_form.save()
                return redirect(f"/?month={selected_year:04d}-{selected_month:02d}")
    else:
        tx_form = TransactionForm()
        cat_form = CategoryForm()

    context = {
        'selected_month_str': f"{selected_year:04d}-{selected_month:02d}",
        'total_income': total_income,
        'total_expense': total_expense,
        'net_balance': net_balance,
        'category_breakdown': category_breakdown,
        'transactions': month_transactions,
        'tx_form': tx_form,
        'cat_form': cat_form,
    }
    return render(request, 'tracker/dashboard.html', context)


@require_POST
def delete_transaction(request, pk: int):
    """Delete a transaction and return to the dashboard."""
    transaction = get_object_or_404(Transaction, pk=pk)
    month_str = transaction.date.strftime('%Y-%m')
    transaction.delete()
    return redirect(f"/?month={month_str}")
