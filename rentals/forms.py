
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Property, House, Tenant
from .models import RentInvoice

class RegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    role = forms.ChoiceField(
        choices=User.ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password1', 'password2']



class PropertyForm(forms.ModelForm):

    class Meta:
        model = Property
        fields = ['name', 'address', 'description']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter property name'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter property address'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }

class HouseForm(forms.ModelForm):

    class Meta:
        model = House
        fields = ['house_number', 'monthly_rent']

        widgets = {
            'house_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. A01'
            }),
            'monthly_rent': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter monthly rent',
                'min': '1'
            }),
        }


class TenantForm(forms.ModelForm):

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control'
        })
    )

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control'
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control'
        })
    )

    class Meta:
        model = Tenant
        fields = ['phone_number', 'house']

        widgets = {
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 0712345678'
            }),
            'house': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        landlord = kwargs.pop('landlord')
        super().__init__(*args, **kwargs)

        self.fields['house'].queryset = House.objects.filter(
            property__landlord=landlord,
            status='VACANT'
        )

class RentInvoiceForm(forms.ModelForm):

    class Meta:
        model = RentInvoice
        fields = ['tenant', 'billing_month', 'due_date', 'amount']

        widgets = {
            'billing_month': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'due_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1'
            }),
            'tenant': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        landlord = kwargs.pop('landlord')
        super().__init__(*args, **kwargs)

        self.fields['tenant'].queryset = Tenant.objects.filter(
            house__property__landlord=landlord
        ).select_related('user', 'house')

    def clean(self):
        cleaned_data = super().clean()

        tenant = cleaned_data.get('tenant')
        billing_month = cleaned_data.get('billing_month')

        if tenant and billing_month:
            existing = RentInvoice.objects.filter(
                tenant=tenant,
                billing_month=billing_month
            )

            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():
                raise forms.ValidationError(
                    'An invoice already exists for this tenant and month.'
                )

        return cleaned_data



class MPesaPaymentForm(forms.Form):
    phone_number = forms.CharField(
        max_length=15,
        label="M-Pesa Phone Number",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. 0712345678'
        })
    )















