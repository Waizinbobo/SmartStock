from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.permissions import admin_required

from .forms import PurchaseForm, PurchaseItemForm
from .models import Purchase, PurchaseItem

@admin_required
def purchase_list(request):
    purchases = Purchase.objects.select_related('supplier').all()
    purchase_items = PurchaseItem.objects.select_related(
        'purchase',
        'purchase__supplier',
        'product',
    ).all()
    today = timezone.localdate()
    this_month = purchases.filter(date__year=today.year, date__month=today.month)
    context = {
        'purchases': purchases,
        'purchase_items': purchase_items,
        'total_purchases': purchases.count(),
        'month_count': this_month.count(),
        'total_value': purchases.aggregate(total=Sum('total'))['total'] or 0,
    }
    return render(request, 'purchase.html', context)

@admin_required
def purchase_create(request):
    if request.method == 'POST':
        form = PurchaseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('purchase')
    else:
        form = PurchaseForm(initial={'date': timezone.localdate()})

    return render(request, 'purchasecreate.html', {'form': form})

@admin_required
def purchase_edit(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)

    if request.method == 'POST':
        form = PurchaseForm(request.POST, instance=purchase)
        if form.is_valid():
            form.save()
            return redirect('purchase')
    else:
        form = PurchaseForm(instance=purchase)

    return render(request, 'purchaseedit.html', {'form': form, 'purchase': purchase})

@admin_required
def purchase_delete(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)
    if request.method == 'POST':
        purchase.delete()
        return redirect('purchase')
    return redirect('purchase')

@admin_required
def purchase_item_create(request):
    if request.method == 'POST':
        form = PurchaseItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.save()
            # Update product stock and price
            item.update_product_stock_and_price()
            return redirect('purchase')
    else:
        form = PurchaseItemForm()
        purchase_id = request.GET.get('purchase')
        if purchase_id:
            form.fields['purchase'].initial = purchase_id

    return render(request, 'purchaseitemcreate.html', {'form': form})

@admin_required
def purchase_item_edit(request, pk):
    item = get_object_or_404(PurchaseItem, pk=pk)
    old_qty = item.qty
    old_unit_price = item.unit_price

    if request.method == 'POST':
        form = PurchaseItemForm(request.POST, instance=item)
        if form.is_valid():
            item = form.save(commit=False)
            item.save()
            # Update product stock and price with old qty for adjustment
            item.update_product_stock_and_price(old_qty=old_qty)
            return redirect('purchase')
    else:
        form = PurchaseItemForm(instance=item)

    return render(request, 'purchaseitemedit.html', {'form': form, 'item': item})

@admin_required
def purchase_item_delete(request, pk):
    item = get_object_or_404(PurchaseItem, pk=pk)
    purchase = item.purchase
    product = item.product
    qty = item.qty
    
    if request.method == 'POST':
        # Decrease product stock
        product.stock_qty -= qty
        if product.stock_qty < 0:
            product.stock_qty = 0
        product.save()
        
        # Delete the item
        item.delete()
        
        # Recalculate purchase total
        purchase.save()
        
        return redirect('purchase')
    return redirect('purchase')
