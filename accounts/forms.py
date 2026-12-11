from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm

from .models import UserProfile

User = get_user_model()


class EmailAuthenticationForm(AuthenticationForm):
    """Login with email + password (maps email to username)."""

    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(
            attrs={
                'class': 'form-input-custom w-full px-4 py-3.5 rounded-lg text-base',
                'placeholder': 'Work Email',
                'autofocus': True,
            }
        ),
    )
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-input-custom w-full px-4 py-3.5 rounded-lg text-base',
                'placeholder': 'Password',
            }
        ),
    )

    error_messages = {
        **AuthenticationForm.error_messages,
        'invalid_login': 'Invalid email or password.',
    }

    def clean(self):
        email = self.cleaned_data.get('username')
        if email:
            try:
                user = User.objects.get(email__iexact=email)
                self.cleaned_data['username'] = user.get_username()
            except User.DoesNotExist:
                pass
            except User.MultipleObjectsReturned:
                user = User.objects.filter(email__iexact=email).order_by('id').first()
                if user:
                    self.cleaned_data['username'] = user.get_username()
        return super().clean()


class UserCreateForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'Jonathan Smith'}
        ),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={'class': 'form-control', 'placeholder': 'john@smartstock.com'}
        ),
    )
    phone = forms.CharField(
        required=False,
        max_length=30,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': '+95 9xxxxxxxxx'}
        ),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': 'Enter password'}
        ),
    )
    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        initial=UserProfile.ROLE_SELLER,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
    )
    is_active = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = User
        fields = ['email']

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('A user with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        email = self.cleaned_data['email']
        user.username = email
        user.email = email
        user.first_name = self.cleaned_data['full_name']
        user.set_password(self.cleaned_data['password'])
        user.is_active = self.cleaned_data.get('is_active', True)
        if commit:
            user.save()
            profile = user.profile
            profile.role = self.cleaned_data['role']
            profile.phone = self.cleaned_data.get('phone', '')
            profile.save()
        return user


class UserUpdateForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'Jonathan Smith'}
        ),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={'class': 'form-control', 'placeholder': 'john@smartstock.com'}
        ),
    )
    phone = forms.CharField(
        required=False,
        max_length=30,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': '+95 9xxxxxxxxx'}
        ),
    )
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Leave blank to keep current password',
            }
        ),
    )
    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
    )
    is_active = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = User
        fields = ['email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['full_name'].initial = self.instance.first_name or self.instance.username
            self.fields['email'].initial = self.instance.email
            self.fields['is_active'].initial = self.instance.is_active
            profile = getattr(self.instance, 'profile', None)
            if profile:
                self.fields['role'].initial = profile.role
                self.fields['phone'].initial = profile.phone

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        qs = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('A user with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        email = self.cleaned_data['email']
        user.username = email
        user.email = email
        user.first_name = self.cleaned_data['full_name']
        user.is_active = self.cleaned_data.get('is_active', False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = self.cleaned_data['role']
            profile.phone = self.cleaned_data.get('phone', '')
            profile.save()
        return user
