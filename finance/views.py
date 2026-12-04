from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from decimal import Decimal
from django.shortcuts import redirect

from .models import Budget, Expense
from .forms import *


def get_course_financial_data():

    data = {}

    for course in Course.objects.all():

        registrations = Registration.objects.filter(
            cohort__course=course
        )

        expected = sum(
            (r.total_fee for r in registrations),
            Decimal('0.00')
        )

        collected = sum(
            (r.amount_paid for r in registrations),
            Decimal('0.00')
        )

        data[str(course.pk)] = {
            'expected': str(expected),
            'collected': str(collected),
        }

    return data


@login_required
def financial_dashboard(request):
    budgets = Budget.objects.select_related('course').prefetch_related('allocations', 'expenses').all().order_by('-created_at')

    total_allocations = sum((b.total_allocations for b in budgets), Decimal('0.00'))
    total_course_income = sum((b.course_income for b in budgets), Decimal('0.00'))
    total_funds = total_allocations + total_course_income
    total_expenses = sum((b.total_expenses for b in budgets), Decimal('0.00'))
    total_balance = total_funds - total_expenses

    context = {
        'budgets': budgets,
        'total_allocations': total_allocations,
        'total_course_income': total_course_income,
        'total_funds': total_funds,
        'total_expenses': total_expenses,
        'total_balance': total_balance,
    }
    return render(request, 'finance/dashboard.html', context)

# @login_required
# def financial_dashboard(request):
#     budgets = Budget.objects.all()

#     total_allocations = sum(
#         (budget.total_allocations for budget in budgets),
#         Decimal('0.00')
#     )

#     total_funds = sum(
#         (budget.total_funds for budget in budgets),
#         Decimal('0.00')
#     )

#     total_expenses = sum(
#         (budget.total_expenses for budget in budgets),
#         Decimal('0.00')
#     )

#     total_balance = total_funds - total_expenses

#     context = {
#         'budgets': budgets,
#         'total_allocations': total_allocations,
#         'total_funds': total_funds,
#         'total_expenses': total_expenses,
#         'total_balance': total_balance,
#     }

#     return render(request, 'finance/dashboard.html', context)


@login_required
def budget_detail(request, pk):
    budget = get_object_or_404(
        Budget.objects.select_related('course').prefetch_related(
            'allocations', 'expenses', 'documents'
        ),
        pk=pk
    )

    context = {
        'budget': budget,
        'allocations': budget.allocations.all().order_by('allocation_date'),
        'expenses': budget.expenses.all().order_by('-expense_date'),
        'documents': budget.documents.all().order_by('-upload_date'),
    }
    return render(request, 'finance/budget_detail.html', context)


@login_required
def expense_detail(request, pk):
    expense = get_object_or_404(
        Expense.objects.select_related('budget'),
        pk=pk
    )
    return render(request, 'finance/expense_detail.html', {
        'expense': expense
    })


@login_required
def financial_dashboard(request):
    budgets = Budget.objects.select_related('course').prefetch_related(
        'allocations', 'expenses'
    ).order_by('-created_at')

    total_allocations = sum(b.total_allocations for b in budgets)
    total_course_income = sum(b.course_income for b in budgets)
    total_funds = sum(b.total_funds for b in budgets)
    total_expenses = sum(b.total_expenses for b in budgets)
    total_balance = total_funds - total_expenses

    return render(request, 'finance/dashboard.html', {
        'budgets': budgets,
        'total_allocations': total_allocations,
        'total_course_income': total_course_income,
        'total_funds': total_funds,
        'total_expenses': total_expenses,
        'total_balance': total_balance,
    })


@login_required
def budget_add(request):
    form = BudgetForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Budget created successfully!')
        return redirect('financial_dashboard')

    return render(request, 'finance/budget_form.html', {
        'form': form,
        'title': 'Add New Budget',
    })


@login_required
def budget_update(request, pk):
    budget = get_object_or_404(Budget, pk=pk)
    form = BudgetForm(request.POST or None, instance=budget)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Budget updated successfully!')
        return redirect('financial_dashboard')

    return render(request, 'finance/budget_form.html', {
        'form': form,
        'title': 'Update Budget',
        'budget': budget,
    })


@login_required
def budget_delete(request, pk):
    budget = get_object_or_404(Budget, pk=pk)

    if request.method == 'POST':
        budget.delete()
        messages.success(request, 'Budget deleted successfully!')
        return redirect('financial_dashboard')

    return render(request, 'finance/budget_confirm_delete.html', {
        'budget': budget,
    })


@login_required
def budget_detail(request, pk):
    budget = get_object_or_404(
        Budget.objects.select_related('course').prefetch_related(
            'allocations', 'expenses', 'documents'
        ),
        pk=pk
    )

    return render(request, 'finance/budget_detail.html', {
        'budget': budget,
        'allocations': budget.allocations.all().order_by('allocation_date'),
        'expenses': budget.expenses.all().order_by('-expense_date'),
        'documents': budget.documents.all().order_by('-upload_date'),
    })


@login_required
def expense_add(request):
    form = ExpenseForm(request.POST or None, request.FILES or None)

    if request.method == 'POST' and form.is_valid():
        expense = form.save()
        messages.success(request, 'Expense added successfully!')
        return redirect('budget_detail', pk=expense.budget_id)

    return render(request, 'finance/expense_form.html', {
        'form': form,
        'title': 'Add New Expense',
    })


@login_required
def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    form = ExpenseForm(
        request.POST or None,
        request.FILES or None,
        instance=expense
    )

    if request.method == 'POST' and form.is_valid():
        expense = form.save()
        messages.success(request, 'Expense updated successfully!')
        return redirect('budget_detail', pk=expense.budget_id)

    return render(request, 'finance/expense_form.html', {
        'form': form,
        'title': 'Update Expense',
        'expense': expense,
    })


@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk)

    if request.method == 'POST':
        budget_id = expense.budget_id
        expense.delete()
        messages.success(request, 'Expense deleted successfully!')
        return redirect('budget_detail', pk=budget_id)

    return render(request, 'finance/expense_confirm_delete.html', {
        'expense': expense,
    })
