
from django.urls import path
from . import views

urlpatterns = [
    path('', views.financial_dashboard, name='financial_dashboard'),


    # Budget CRUD
    path('budget/add/', views.budget_add, name='budget_add'),
    path('budget/<int:pk>/', views.budget_detail, name='budget_detail'),
    path('budget/<int:pk>/edit/', views.budget_update, name='budget_update'),
    path('budget/<int:pk>/delete/', views.budget_delete, name='budget_delete'),

    # Expense CRUD
    path('expense/add/', views.expense_add, name='expense_add'),
    path('expense/<int:pk>/edit/', views.expense_update, name='expense_update'),
    path('expense/<int:pk>/delete/', views.expense_delete, name='expense_delete'),
]
