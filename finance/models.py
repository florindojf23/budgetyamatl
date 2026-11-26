from django.db import models
from django.utils import timezone
from decimal import Decimal


class Budget(models.Model):
    BUDGET_TYPES = [
        ('project', 'Project'),
        ('course', 'Course'),
    ]

    name = models.CharField(max_length=200)
    budget_type = models.CharField(max_length=20, choices=BUDGET_TYPES)
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='financial_budgets'
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    
    @property
    def total_allocations(self):
        return self.allocations.aggregate(
            total=models.Sum('amount')
        )['total'] or Decimal('0.00')


    @property
    def course_income(self):
        if self.budget_type == 'course' and self.course_id:
            from courses.models import Registration

            return Registration.objects.filter(
                cohort__course=self.course
            ).aggregate(
                total=models.Sum('amount_paid')
            )['total'] or Decimal('0.00')

        return Decimal('0.00')


    @property
    def expected_course_income(self):
        if self.budget_type == 'course' and self.course_id:
            from courses.models import Registration

            registrations = Registration.objects.filter(
                cohort__course=self.course
            )

            return sum(
                (r.total_fee for r in registrations),
                Decimal('0.00')
            )

        return Decimal('0.00')


    @property
    def total_funds(self):
        if self.budget_type == 'course':
            return self.course_income

        return self.total_allocations


    @property
    def total_expenses(self):
        return self.expenses.aggregate(
            total=models.Sum('total_amount')
        )['total'] or Decimal('0.00')


    @property
    def balance(self):
        return self.total_funds - self.total_expenses


class BudgetAllocation(models.Model):
    budget = models.ForeignKey(
        Budget,
        on_delete=models.CASCADE,
        related_name='allocations'
    )
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    allocation_date = models.DateField(default=timezone.now)
    document = models.FileField(
        upload_to='finance/allocations/',
        blank=True,
        null=True
    )
    notes = models.TextField(blank=True)

    def __str__(self):
        return f'{self.budget.name} - {self.description}'
        

class Expense(models.Model):
    budget = models.ForeignKey(
        Budget,
        on_delete=models.CASCADE,
        related_name='expenses'
    )
    item = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    expense_date = models.DateField(default=timezone.now)
    payment_method = models.CharField(max_length=100, blank=True)
    document = models.FileField(upload_to='finance/expenses/', blank=True, null=True)
    observations = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.total_amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.item} - ${self.total_amount}'

class BudgetDocument(models.Model):
    budget = models.ForeignKey(
        Budget,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='finance/documents/')
    upload_date = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title

