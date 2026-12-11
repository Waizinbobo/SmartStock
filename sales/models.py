from decimal import Decimal

from django.db import models

from customers.models import Customer
from products.models import Product


class Sale(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='sales',
    )
    sale_date = models.DateField()
    total = models.DecimalField(max_digits=14, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sale_date', '-id']

    def __str__(self):
        return f'SALE-{self.id:04d}'


class SaleItem(models.Model):
    sale = models.ForeignKey(
        Sale,
        on_delete=models.CASCADE,
        related_name='items',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='sale_items',
    )
    qty = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal('0.00'),
    )
    profit = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal('0.00'),
    )

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f'SI-{self.id:04d} ({self.product.name})'

    @property
    def line_total(self):
        return self.qty * self.unit_price

    def calculate_profit(self):
        """Profit = (sale_price - cost) × qty. unit_price is sale price."""
        cost = self.product.unit_price
        return (self.unit_price - cost) * self.qty

    def save(self, *args, **kwargs):
        self.subtotal = self.qty * self.unit_price
        self.profit = self.calculate_profit()
        super().save(*args, **kwargs)
