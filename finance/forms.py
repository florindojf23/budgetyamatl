
from django import forms
from .models import Budget, Expense


class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = [
            'name',
            'budget_type',
            'course',
            'description',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter project or course budget name'
            }),
            'budget_type': forms.Select(attrs={
                'class': 'form-control',
                'id': 'id_budget_type'
            }),
            'course': forms.Select(attrs={
                'class': 'form-control',
                'id': 'id_course'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        budget_type = cleaned_data.get('budget_type')
        course = cleaned_data.get('course')

        if budget_type == 'course' and not course:
            self.add_error('course', 'Please select a course.')

        if budget_type == 'project':
            cleaned_data['course'] = None

        return cleaned_data


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = [
            'budget',
            'item',
            'quantity',
            'unit_price',
            'expense_date',
            'payment_method',
            'document',
            'observations',
        ]

        widgets = {
            'budget': forms.Select(attrs={'class': 'form-control'}),
            'item': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter expense item'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'id': 'id_quantity',
                'step': '0.01',
                'min': '0.01'
            }),
            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'id': 'id_unit_price',
                'step': '0.01',
                'min': '0'
            }),
            'expense_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'payment_method': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'document': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'observations': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }
