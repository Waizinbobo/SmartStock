from django import forms

from .models import Customer


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'phone', 'email', 'address']
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'placeholder': 'e.g. Acme Corp',
                }
            ),
            'phone': forms.TextInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'placeholder': '+959 111 111 111',
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'class': 'form-control form-control-lg fs-6',
                    'placeholder': 'contact@gmail.com',
                }
            ),
            'address': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 6,
                    'placeholder': 'Enter full business address',
                }
            ),
        }
