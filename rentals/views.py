from decimal import Decimal

from django.shortcuts import render, get_object_or_404 # this ensures that a landlord can only add houses to their own properties.


# Create your views here.

from django.shortcuts import render, redirect
from django.contrib.auth import login
from .forms import RegistrationForm, HouseForm, MPesaPaymentForm
from django.contrib.auth.decorators import login_required
from .models import Property, House, Tenant, Payment
from .forms import PropertyForm
from django.contrib import messages
from .forms import TenantForm
from django.contrib.auth import get_user_model
from .models import RentInvoice
from .forms import RentInvoiceForm

User = get_user_model()

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')

    else:
        form = RegistrationForm()

    return render(request, 'rentals/register.html', {'form': form})



@login_required

def dashboard(request):

    if request.user.role == 'LANDLORD':

        invoices = RentInvoice.objects.filter(
            tenant__house__property__landlord=request.user
        ).prefetch_related('payments')

        total_collected = sum(
            (invoice.paid_amount for invoice in invoices),
            Decimal('0.00')
        )

        total_outstanding = sum(
            (invoice.balance for invoice in invoices),
            Decimal('0.00')
        )

        paid_invoices = 0
        unpaid_invoices = 0
        partially_paid_invoices = 0

        for invoice in invoices:
            if invoice.status == 'Paid':
                paid_invoices += 1
            elif invoice.status == 'Unpaid':
                unpaid_invoices += 1
            else:
                partially_paid_invoices += 1

        context = {
            'total_collected': total_collected,
            'total_outstanding': total_outstanding,
            'paid_invoices': paid_invoices,
            'unpaid_invoices': unpaid_invoices,
            'partially_paid_invoices': partially_paid_invoices,
        }

        return render(
            request,
            'rentals/landlord_dashboard.html',
            context
        )

    elif request.user.role == 'TENANT':

        tenant = get_object_or_404(
            Tenant,
            user=request.user
        )

        invoices = RentInvoice.objects.filter(
            tenant=tenant
        ).prefetch_related('payments')

        return render(
            request,
            'rentals/tenant_dashboard.html',
            {
                'tenant': tenant,
                'invoices': invoices
            }
        )

    return redirect('login')







@login_required
def add_property(request):

    if request.user.role != 'LANDLORD':
        return redirect('dashboard')

    if request.method == 'POST':
        form = PropertyForm(request.POST)

        if form.is_valid():
            property = form.save(commit=False)
            property.landlord = request.user
            property.save()

            messages.success(
                request,
                'Property added successfully!'
            )

            return redirect('property_list')

    else:
        form = PropertyForm()

    return render(
        request,
        'rentals/add_property.html',
        {'form': form}
    )


@login_required
def property_list(request):

    if request.user.role != 'LANDLORD':
        return redirect('dashboard')

    properties = Property.objects.filter(
        landlord=request.user
    )

    return render(
        request,
        'rentals/property_list.html',
        {'properties': properties}
    )


@login_required
def add_house(request, property_id):

    if request.user.role != 'LANDLORD':
        return redirect('dashboard')

    property = get_object_or_404(
        Property,
        id=property_id,
        landlord=request.user
    )

    if request.method == 'POST':
        form = HouseForm(request.POST)

        if form.is_valid():
            house = form.save(commit=False)
            house.property = property
            house.save()

            messages.success(
                request,
                'House added successfully!'
            )

            return redirect('property_list')

    else:
        form = HouseForm()

    return render(
        request,
        'rentals/add_house.html',
        {
            'form': form,
            'property': property
        }
    )

@login_required
def add_tenant(request):

    if request.user.role != 'LANDLORD':
        return redirect('dashboard')

    if request.method == 'POST':
        form = TenantForm(
            request.POST,
            landlord=request.user
        )

        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            if User.objects.filter(username=username).exists():
                form.add_error('username', 'Username already exists.')

            else:
                tenant_user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    role='TENANT'
                )

                tenant = form.save(commit=False)
                tenant.user = tenant_user
                tenant.save()

                house = tenant.house
                house.status = 'OCCUPIED'
                house.save()

                messages.success(
                    request,
                    'Tenant registered successfully!'
                )

                return redirect('tenant_list')

    else:
        form = TenantForm(landlord=request.user)

    return render(
        request,
        'rentals/add_tenant.html',
        {'form': form}
    )


@login_required
def tenant_list(request):

    if request.user.role != 'LANDLORD':
        return redirect('dashboard')

    tenants = Tenant.objects.filter(
        house__property__landlord=request.user
    ).select_related('user', 'house', 'house__property')

    return render(
        request,
        'rentals/tenant_list.html',
        {'tenants': tenants}
    )

@login_required
def create_invoice(request):

    if request.user.role != 'LANDLORD':
        return redirect('dashboard')

    if request.method == 'POST':
        form = RentInvoiceForm(
            request.POST,
            landlord=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Rent invoice created successfully!'
            )

            return redirect('invoice_list')

    else:
        form = RentInvoiceForm(landlord=request.user)

    return render(
        request,
        'rentals/create_invoice.html',
        {'form': form}
    )


@login_required
def invoice_list(request):

    if request.user.role != 'LANDLORD':
        return redirect('dashboard')

    invoices = RentInvoice.objects.filter(
        tenant__house__property__landlord=request.user
    ).select_related(
        'tenant__user',
        'tenant__house'
    )

    return render(
        request,
        'rentals/invoice_list.html',
        {'invoices': invoices}
    )

@login_required
def pay_rent(request, invoice_id):
    if request.user.role != 'TENANT':
        return redirect('dashboard')

    tenant = get_object_or_404(
        Tenant,
        user=request.user
    )

    invoice = get_object_or_404(
        RentInvoice,
        id=invoice_id,
        tenant=tenant
    )

    if invoice.balance <= 0:
        messages.info(request, "This invoice is already paid.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = MPesaPaymentForm(request.POST)

        if form.is_valid():
            phone_number = form.cleaned_data['phone_number']

            messages.success(
                request,
                "Your payment details have been received. "
                "M-Pesa integration is the next step."
            )

            return redirect('dashboard')

    else:
        form = MPesaPaymentForm()

    return render(request, 'rentals/pay_rent.html', {
        'invoice': invoice,
        'form': form
    })


@login_required
def payment_history(request):
    if request.user.role == 'TENANT':
        tenant = get_object_or_404(Tenant, user=request.user)

        payments = Payment.objects.filter(
            invoice__tenant=tenant
        ).select_related(
            'invoice'
        ).order_by('-created_at')

    elif request.user.role == 'LANDLORD':
        payments = Payment.objects.filter(
            invoice__tenant__house__property__landlord=request.user
        ).select_related(
            'invoice',
            'invoice__tenant',
            'invoice__tenant__user'
        ).order_by('-created_at')

    else:
        messages.error(request, "You are not authorized to view payments.")
        return redirect('dashboard')

    return render(request, 'rentals/payment_history.html', {
        'payments': payments
    })

def home(request):
    return render(request, 'rentals/home.html')