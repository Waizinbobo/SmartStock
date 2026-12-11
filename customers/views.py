from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import seller_or_admin_required

from .forms import CustomerForm
from .models import Customer

@seller_or_admin_required
def customer_list(request):
    customers = Customer.objects.all()
    context = {
        'customers': customers,
        'total_customers': customers.count(),
    }
    return render(request, 'customer.html', context)

@seller_or_admin_required
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('customer')
    else:
        form = CustomerForm()

    return render(request, 'customercreate.html', {'form': form})

@seller_or_admin_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            return redirect('customer')
    else:
        form = CustomerForm(instance=customer)

    return render(request, 'customeredit.html', {'form': form, 'customer': customer})

@seller_or_admin_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.delete()
        return redirect('customer')
    return redirect('customer')
