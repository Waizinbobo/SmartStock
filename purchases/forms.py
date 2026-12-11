from django import forms

from .models import Purchase, PurchaseItem


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ['supplier', 'date']
        widgets = {
            'supplier': forms.Select(
                attrs={'class': 'form-select form-select-lg fs-6'}
            ),
            'date': forms.DateInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'type': 'date',
                }
            ),
        }


class PurchaseItemForm(forms.ModelForm):
    class Meta:
        model = PurchaseItem
        fields = ['purchase', 'product', 'qty', 'unit_price']
        widgets = {
            'purchase': forms.Select(
                attrs={'class': 'form-select form-select-lg fs-6'}
            ),
            'product': forms.Select(
                attrs={'class': 'form-select form-select-lg fs-6'}
            ),
            'qty': forms.NumberInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'placeholder': '1',
                    'min': '1',
                    'step': '1',
                }
            ),
            'unit_price': forms.NumberInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'placeholder': '0.00',
                    'step': '0.01',
                    'min': '0',
                }
            ),
        }
