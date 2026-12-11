import calendar
import json
from datetime import datetime

from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from products.models import Product
from purchases.models import Purchase
from sales.models import Sale, SaleItem

from .forms import EmailAuthenticationForm, UserCreateForm, UserUpdateForm
from .permissions import admin_required, seller_or_admin_required

User = get_user_model()


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = EmailAuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        next_url = request.GET.get('next') or 'dashboard'
        return redirect(next_url)
    return render(request, 'loginNU.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@seller_or_admin_required
def dashboard(request):
    # Get filter parameters
    selected_month = request.GET.get('month')
    selected_year = request.GET.get('year')
    
    # Default to current month/year if not provided
    today = timezone.localdate()
    if not selected_month:
        selected_month = today.month
    else:
        selected_month = int(selected_month)
    
    if not selected_year:
        selected_year = today.year
    else:
        selected_year = int(selected_year)
    
    # Filter sales and purchases by selected month/year
    sales = Sale.objects.filter(
        sale_date__year=selected_year,
        sale_date__month=selected_month
    )
    
    purchases = Purchase.objects.filter(
        date__year=selected_year,
        date__month=selected_month
    )
    
    # Calculate statistics
    total_sales_count = sales.count()
    total_purchases_count = purchases.count()
    total_revenue = sales.aggregate(total=Sum('total'))['total'] or 0
    
    # Calculate total purchases amount
    total_purchases_amount = purchases.aggregate(total=Sum('total'))['total'] or 0
    
    # Calculate total profit from sale items
    sale_items = SaleItem.objects.filter(
        sale__sale_date__year=selected_year,
        sale__sale_date__month=selected_month
    )
    total_profit = sale_items.aggregate(total=Sum('profit'))['total'] or 0
    
    # Generate month and year options for filters
    months = [(i, calendar.month_name[i]) for i in range(1, 13)]
    years = range(2020, timezone.localdate().year + 2)
    
    # Get low stock items (stock <= 10)
    low_stock_items = Product.objects.filter(stock_qty__lte=10, stock_qty__gt=0).order_by('stock_qty')
    
    # Get out of stock items (stock == 0)
    out_of_stock_items = Product.objects.filter(stock_qty=0).order_by('name')
    
    # Daily revenue for chart (same month/year as dashboard filter)
    _, days_in_month = calendar.monthrange(selected_year, selected_month)
    daily_totals = {
        row['sale_date']: float(row['amount'])
        for row in Sale.objects.filter(
            sale_date__year=selected_year,
            sale_date__month=selected_month,
        ).values('sale_date').annotate(amount=Sum('total'))
    }
    daily_sales = []
    for day in range(1, days_in_month + 1):
        date = datetime(selected_year, selected_month, day).date()
        daily_sales.append({
            'date': date.strftime('%b %d'),
            'amount': daily_totals.get(date, 0.0),
        })
    
    # Serialize daily_sales as JSON for JavaScript
    daily_sales_json = json.dumps(daily_sales)
    
    context = {
        'selected_month': selected_month,
        'selected_month_name': calendar.month_name[selected_month],
        'selected_year': selected_year,
        'months': months,
        'years': years,
        'total_sales_count': total_sales_count,
        'total_purchases_count': total_purchases_count,
        'total_revenue': total_revenue,
        'total_purchases_amount': total_purchases_amount,
        'total_profit': total_profit,
        'low_stock_items': low_stock_items,
        'out_of_stock_items': out_of_stock_items,
        'daily_sales': daily_sales,
        'daily_sales_json': daily_sales_json,
    }
    
    return render(request, 'dashboard.html', context)


@login_required
def access_denied(request):
    return render(request, 'access_denied.html', status=403)


@admin_required
def user_list(request):
    users = (
        User.objects.select_related('profile')
        .order_by('-date_joined')
    )
    active_count = users.filter(is_active=True).count()
    return render(request, 'user.html', {
        'users': users,
        'total_users': users.count(),
        'active_users': active_count,
    })


@admin_required
def user_create(request):
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User created successfully.')
            return redirect('user')
    else:
        form = UserCreateForm()
    return render(request, 'usercreate.html', {'form': form})


@admin_required
def user_edit(request, pk):
    user = get_object_or_404(User.objects.select_related('profile'), pk=pk)
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'User updated successfully.')
            return redirect('user')
    else:
        form = UserUpdateForm(instance=user)
    return render(request, 'useredit.html', {'form': form, 'edit_user': user})


@admin_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        if user == request.user:
            messages.error(request, 'You cannot delete your own account.')
            return redirect('user')
        user.delete()
        messages.success(request, 'User deleted successfully.')
        return redirect('user')
    return redirect('user')
