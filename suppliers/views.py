from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import admin_required

from .forms import SupplierForm
from .models import Supplier

@admin_required
def supplier_list(request):
    suppliers = Supplier.objects.all()
    context = {
        'suppliers': suppliers,
        'total_suppliers': suppliers.count(),
    }
    return render(request, 'supplier.html', context)

@admin_required
def supplier_create(request):
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('supplier')
    else:
        form = SupplierForm()

    return render(request, 'suppliercreate.html', {'form': form})

@admin_required
def supplier_edit(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            return redirect('supplier')
    else:
        form = SupplierForm(instance=supplier)

    return render(request, 'supplieredit.html', {'form': form, 'supplier': supplier})

@admin_required
def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        supplier.delete()
        return redirect('supplier')
    return redirect('supplier')
