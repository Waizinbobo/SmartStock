import json
from decimal import Decimal

from django.db import transaction
from django.db.models import F, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.permissions import seller_or_admin_required
from products.models import Product

from .forms import SaleForm, SaleItemFormSet, SaleSelectForm
from .models import Sale, SaleItem


def _product_catalog_json(sale=None):
    """Build product catalog JSON. If sale is given, add its item qtys back into stock."""
    products = Product.objects.order_by('name').values(
        'id',
        'name',
        'sale_price',
        'unit_price',
        'stock_qty',
    )
    catalog = {
        str(p['id']): {
            'id': p['id'],
            'name': p['name'],
            'sale_price': str(p['sale_price']),
            'cost_price': str(p['unit_price']),
            'stock_qty': p['stock_qty'],
        }
        for p in products
    }
    if sale and sale.pk:
        for item in sale.items.all():
            key = str(item.product_id)
            if key in catalog:
                catalog[key]['stock_qty'] += item.qty
    return json.dumps(catalog)


def _reduce_stock(product_id, qty):
    updated = Product.objects.filter(
        pk=product_id,
        stock_qty__gte=qty,
    ).update(stock_qty=F('stock_qty') - qty)
    if not updated:
        product = Product.objects.get(pk=product_id)
        raise ValueError(
            f'Not enough stock for “{product.name}” '
            f'(available {product.stock_qty}).'
        )


def _restore_stock(product_id, qty):
    Product.objects.filter(pk=product_id).update(
        stock_qty=F('stock_qty') + qty
    )

@seller_or_admin_required
def sale_list(request):
    sales = Sale.objects.select_related('customer').all()
    sale_items = SaleItem.objects.select_related(
        'sale',
        'sale__customer',
        'product',
    ).all()
    today = timezone.localdate()
    this_month = sales.filter(sale_date__year=today.year, sale_date__month=today.month)
    context = {
        'sales': sales,
        'sale_items': sale_items,
        'total_sales': sales.count(),
        'month_count': this_month.count(),
        'total_value': sales.aggregate(total=Sum('total'))['total'] or 0,
    }
    return render(request, 'sale.html', context)

@seller_or_admin_required
def sale_create(request):
    if request.method == 'POST':
        form = SaleForm(request.POST)
        formset = SaleItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    sale = form.save(commit=False)
                    sale.total = Decimal('0.00')
                    sale.save()

                    formset.instance = sale
                    items = formset.save(commit=False)

                    total = Decimal('0.00')
                    for item in items:
                        item.sale = sale
                        if not item.unit_price:
                            item.unit_price = item.product.sale_price
                        item.profit = item.calculate_profit()
                        item.save()
                        _reduce_stock(item.product_id, item.qty)
                        total += item.line_total

                    for obj in formset.deleted_objects:
                        obj.delete()

                    sale.total = total
                    sale.save(update_fields=['total'])
                return redirect('sale')
            except ValueError as exc:
                form.add_error(None, str(exc))
    else:
        form = SaleForm(initial={
            'sale_date': timezone.localdate(),
            'total': Decimal('0.00'),
        })
        formset = SaleItemFormSet()

    form.fields['total'].widget.attrs['readonly'] = True

    return render(request, 'salecreate.html', {
        'form': form,
        'formset': formset,
        'product_catalog_json': _product_catalog_json(),
    })

@seller_or_admin_required
def sale_edit(request, pk):
    sale = get_object_or_404(Sale, pk=pk)

    if request.method == 'POST':
        form = SaleForm(request.POST, instance=sale)
        formset = SaleItemFormSet(request.POST, instance=sale)
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    # Return stock from every previous line item first.
                    for item in sale.items.all():
                        _restore_stock(item.product_id, item.qty)

                    sale = form.save(commit=False)
                    sale.total = Decimal('0.00')
                    sale.save()

                    # Saves changed/new rows and deletes removed ones.
                    # Unchanged rows stay in the DB but are NOT returned by
                    # save(commit=False), so we must re-read all items below.
                    formset.save()

                    total = Decimal('0.00')
                    for item in sale.items.select_related('product').all():
                        if not item.unit_price:
                            item.unit_price = item.product.sale_price
                        item.profit = item.calculate_profit()
                        item.save()
                        _reduce_stock(item.product_id, item.qty)
                        total += item.line_total

                    sale.total = total
                    sale.save(update_fields=['total'])
                return redirect('sale')
            except ValueError as exc:
                form.add_error(None, str(exc))
    else:
        form = SaleForm(instance=sale)
        formset = SaleItemFormSet(instance=sale)

    form.fields['total'].widget.attrs['readonly'] = True

    return render(request, 'saleedit.html', {
        'form': form,
        'formset': formset,
        'sale': sale,
        'product_catalog_json': _product_catalog_json(sale=sale),
    })

@seller_or_admin_required
def sale_delete(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    if request.method == 'POST':
        with transaction.atomic():
            for item in sale.items.select_related('product'):
                _restore_stock(item.product_id, item.qty)
            sale.delete()
        return redirect('sale')
    return redirect('sale')

@seller_or_admin_required
def sale_item_create(request):
    if request.method == 'POST':
        sale_form = SaleSelectForm(request.POST)
        formset = SaleItemFormSet(request.POST)
        if sale_form.is_valid() and formset.is_valid():
            sale = sale_form.cleaned_data['sale']
            try:
                with transaction.atomic():
                    formset.instance = sale
                    items = formset.save(commit=False)

                    for item in items:
                        item.sale = sale
                        if not item.unit_price:
                            item.unit_price = item.product.sale_price
                        item.profit = item.calculate_profit()
                        item.save()
                        _reduce_stock(item.product_id, item.qty)

                    for obj in formset.deleted_objects:
                        obj.delete()

                    sale.total = sum(
                        (i.line_total for i in sale.items.all()),
                        Decimal('0.00'),
                    )
                    sale.save(update_fields=['total'])
                return redirect('sale')
            except ValueError as exc:
                sale_form.add_error(None, str(exc))
    else:
        initial = {}
        sale_id = request.GET.get('sale')
        if sale_id:
            initial['sale'] = sale_id
        sale_form = SaleSelectForm(initial=initial)
        formset = SaleItemFormSet()

    return render(request, 'saleitemcreate.html', {
        'sale_form': sale_form,
        'formset': formset,
        'product_catalog_json': _product_catalog_json(),
    })

@seller_or_admin_required
def sale_item_edit(request, pk):
    """Open the full POS sale editor so items can be added/updated together."""
    item = get_object_or_404(SaleItem, pk=pk)
    return redirect('sale_edit', pk=item.sale_id)

@seller_or_admin_required
def sale_item_delete(request, pk):
    item = get_object_or_404(SaleItem, pk=pk)
    if request.method == 'POST':
        with transaction.atomic():
            sale = item.sale
            _restore_stock(item.product_id, item.qty)
            item.delete()
            sale.total = sum(
                (i.line_total for i in sale.items.all()),
                Decimal('0.00'),
            )
            sale.save(update_fields=['total'])
        return redirect('sale')
    return redirect('sale')
