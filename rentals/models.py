from django.db import models

# Create your models here.

from django.contrib.auth.models import AbstractUser
from django.db import models
from decimal import Decimal

class User(AbstractUser):

    LANDLORD = 'LANDLORD'
    TENANT = 'TENANT'

    ROLE_CHOICES = [
        (LANDLORD, 'Landlord/Property Manager'),
        (TENANT, 'Tenant'),
    ]

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES
    )

    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"



class Property(models.Model):

    landlord = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='properties'
    )

    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class House(models.Model):

    VACANT = 'VACANT'
    OCCUPIED = 'OCCUPIED'

    STATUS_CHOICES = [
        (VACANT, 'Vacant'),
        (OCCUPIED, 'Occupied'),
    ]

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='houses'
    )

    house_number = models.CharField(max_length=20)

    monthly_rent = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=VACANT
    )

    def __str__(self):
        return f"{self.property.name} - {self.house_number}"


class Tenant(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='tenant_profile'
    )

    phone_number = models.CharField(max_length=15)

    house = models.ForeignKey(
        House,
        on_delete=models.PROTECT,
        related_name='tenants'
    )

    date_registered = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.house}"


class RentInvoice(models.Model):

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.PROTECT,
        related_name='invoices'
    )

    billing_month = models.DateField()

    due_date = models.DateField()

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['tenant', 'billing_month'],
                name='unique_tenant_monthly_invoice'
            )
        ]
        ordering = ['-billing_month']

    def __str__(self):
        return f"{self.tenant.user.username} - {self.billing_month}"

    @property
    def paid_amount(self):
        total = self.payments.filter(
            status='CONFIRMED'
        ).aggregate(total=models.Sum('amount'))['total']

        return total or Decimal('0.00')

    @property
    def balance(self):
        return max(
            self.amount - self.paid_amount,
            Decimal('0.00')
        )

    @property
    def status(self):
        if self.balance <= 0:
            return 'Paid'
        elif self.paid_amount > 0:
            return 'Partially Paid'
        return 'Unpaid'


class Payment(models.Model):

    PENDING = 'PENDING'
    CONFIRMED = 'CONFIRMED'
    FAILED = 'FAILED'

    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (CONFIRMED, 'Confirmed'),
        (FAILED, 'Failed'),
    ]

    invoice = models.ForeignKey(
        RentInvoice,
        on_delete=models.PROTECT,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=PENDING
    )

    mpesa_receipt_number = models.CharField(
        max_length=30,
        blank=True,
        null=True,
        unique=True
    )
    transaction_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.invoice} - KSh {self.amount}"

