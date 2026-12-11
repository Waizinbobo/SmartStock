from django import forms

from .models import Category, Product


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'placeholder': 'Industrial Robotics',
                }
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 8,
                    'placeholder': 'Explain the scope and characteristics of this category...',
                }
            ),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name',
            'category',
            'description',
            'stock_qty',
            'unit_price',
            'profit_margin',
            'sale_price',
            'image',
        ]
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'placeholder': 'High Performance Industrial Sensor',
                }
            ),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 5,
                    'placeholder': 'Detailed product description...',
                }
            ),
            'stock_qty': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': '0',
                    'min': '0',
                }
            ),
            'unit_price': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': '0',
                    'step': '0.01',
                    'min': '0',
                }
            ),
            'profit_margin': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': '0',
                    'step': '0.01',
                    'min': '0',
                }
            ),
            'sale_price': forms.NumberInput(
                attrs={
                    'class': 'form-control bg-light',
                    'placeholder': '0',
                    'step': '0.01',
                    'min': '0',
                    'readonly': True,
                }
            ),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # sale_price is calculated; keep validation soft if JS is unavailable
        self.fields['sale_price'].required = False
