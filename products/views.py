from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import admin_required

from .forms import CategoryForm, ProductForm
from .models import Category, Product

@admin_required
def category_list(request):
    categories = Category.objects.all()
    context = {
        'categories': categories,
        'total_categories': categories.count(),
    }
    return render(request, 'category.html', context)

@admin_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('category')
    else:
        form = CategoryForm()

    return render(request, 'catcreate.html', {'form': form})

@admin_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('category')
    else:
        form = CategoryForm(instance=category)

    return render(request, 'catedit.html', {'form': form, 'category': category})

@admin_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        return redirect('category')
    return redirect('category')

@admin_required
def inventory_list(request):
    products = Product.objects.select_related('category').all()
    total_value = products.aggregate(total=Sum('sale_price'))['total'] or 0
    context = {
        'products': products,
        'total_products': products.count(),
        'low_stock_count': products.filter(stock_qty__gt=0, stock_qty__lte=10).count(),
        'out_of_stock_count': products.filter(stock_qty=0).count(),
        'total_value': total_value,
    }
    return render(request, 'inventory.html', context)

@admin_required
def inventory_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('inventory')
    else:
        form = ProductForm()

    return render(request, 'invcreate.html', {'form': form})

@admin_required
def inventory_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('inventory')
    else:
        form = ProductForm(instance=product)

    return render(request, 'invedit.html', {'form': form, 'product': product})

@admin_required
def inventory_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        return redirect('inventory')
    return redirect('inventory')
