from collections import defaultdict
from decimal import Decimal

from django import forms
from django.forms import inlineformset_factory

from products.models import Product

from .models import Sale, SaleItem


class SaleSelectForm(forms.Form):
    sale = forms.ModelChoiceField(
        queryset=Sale.objects.select_related('customer').all(),
        empty_label='Select sale…',
        widget=forms.Select(
            attrs={'class': 'form-select form-select-lg fs-6'}
        ),
    )


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['customer', 'sale_date', 'total']
        widgets = {
            'customer': forms.Select(
                attrs={'class': 'form-select form-select-lg fs-6'}
            ),
            'sale_date': forms.DateInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'type': 'date',
                }
            ),
            'total': forms.NumberInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'placeholder': '0',
                    'step': '0.01',
                    'min': '0',
                }
            ),
        }


class SaleItemForm(forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = ['sale', 'product', 'qty', 'unit_price']
        widgets = {
            'sale': forms.Select(
                attrs={'class': 'form-select form-select-lg fs-6'}
            ),
            'product': forms.Select(
                attrs={
                    'class': 'form-select form-select-lg fs-6 product-select',
                }
            ),
            'qty': forms.NumberInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6 qty-input',
                    'placeholder': '1',
                    'min': '1',
                }
            ),
            'unit_price': forms.NumberInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6 unit-price-input',
                    'placeholder': '0',
                    'step': '0.01',
                    'min': '0',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product'].queryset = Product.objects.order_by('name')
        self.fields['product'].empty_label = 'Search product…'

    def clean(self):
        cleaned = super().clean()
        product = cleaned.get('product')
        qty = cleaned.get('qty')

        if product and qty is not None:
            available = product.stock_qty
            # When editing, restore this item's previous qty into available stock.
            if self.instance and self.instance.pk:
                if self.instance.product_id == product.id:
                    available += self.instance.qty
            if qty > available:
                self.add_error(
                    'qty',
                    f'Only {available} unit(s) available in stock.',
                )
        return cleaned


class SaleItemInlineForm(forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = ['product', 'qty', 'unit_price']
        widgets = {
            'product': forms.Select(
                attrs={
                    'class': 'form-select form-select-lg fs-6 product-select',
                }
            ),
            'qty': forms.NumberInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6 qty-input',
                    'placeholder': '1',
                    'min': '1',
                }
            ),
            'unit_price': forms.NumberInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6 unit-price-input',
                    'placeholder': '0',
                    'step': '0.01',
                    'min': '0',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product'].queryset = Product.objects.order_by('name')
        self.fields['product'].empty_label = 'Search product…'
        self.fields['product'].required = False
        self.fields['qty'].required = False
        self.fields['unit_price'].required = False

    def clean(self):
        cleaned = super().clean()
        product = cleaned.get('product')
        qty = cleaned.get('qty')
        unit_price = cleaned.get('unit_price')
        deleted = cleaned.get('DELETE')

        if deleted:
            return cleaned

        # Skip completely empty rows.
        if not product and not qty and unit_price in (None, ''):
            return cleaned

        if not product:
            self.add_error('product', 'Select a product.')
        if not qty:
            self.add_error('qty', 'Enter a quantity.')
        elif qty < 1:
            self.add_error('qty', 'Quantity must be at least 1.')
        if unit_price in (None, ''):
            self.add_error('unit_price', 'Unit price is required.')

        return cleaned


class BaseSaleItemFormSet(forms.BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        needed = defaultdict(int)
        product_names = {}
        has_item = False

        for form in self.forms:
            if not hasattr(form, 'cleaned_data'):
                continue
            data = form.cleaned_data
            if not data or data.get('DELETE'):
                continue
            product = data.get('product')
            qty = data.get('qty')
            if not product or not qty:
                continue
            has_item = True
            needed[product.id] += qty
            product_names[product.id] = product.name

        if not has_item:
            raise forms.ValidationError('Add at least one sale item.')

        # When editing an existing sale, credit back qty already reserved on it.
        already_on_sale = defaultdict(int)
        if self.instance and self.instance.pk:
            for item in self.instance.items.all():
                already_on_sale[item.product_id] += item.qty

        for product_id, qty in needed.items():
            product = Product.objects.get(pk=product_id)
            available = product.stock_qty + already_on_sale.get(product_id, 0)
            if qty > available:
                raise forms.ValidationError(
                    f'Not enough stock for “{product_names[product_id]}”: '
                    f'requested {qty}, available {available}.'
                )


SaleItemFormSet = inlineformset_factory(
    Sale,
    SaleItem,
    form=SaleItemInlineForm,
    formset=BaseSaleItemFormSet,
    extra=0,
    can_delete=True,
    min_num=0,
    validate_min=False,
)
