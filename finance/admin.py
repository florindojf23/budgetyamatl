
from django.contrib import admin
from .models import Budget, BudgetAllocation, Expense, BudgetDocument


class BudgetAllocationInline(admin.TabularInline):
    model = BudgetAllocation
    extra = 1


class ExpenseInline(admin.TabularInline):
    model = Expense
    extra = 1


class BudgetDocumentInline(admin.TabularInline):
    model = BudgetDocument
    extra = 1


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('name', 'budget_type', 'course', 'created_at')
    list_filter = ('budget_type',)
    search_fields = ('name',)
    inlines = [
        BudgetAllocationInline,
        ExpenseInline,
        BudgetDocumentInline,
    ]


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('item', 'budget', 'quantity', 'unit_price', 'total_amount', 'expense_date')
    list_filter = ('budget', 'expense_date')
    search_fields = ('item',)


@admin.register(BudgetAllocation)
class BudgetAllocationAdmin(admin.ModelAdmin):
    list_display = ('budget', 'description', 'amount', 'allocation_date')


@admin.register(BudgetDocument)
class BudgetDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'budget', 'upload_date')
