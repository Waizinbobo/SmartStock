from decimal import Decimal, ROUND_HALF_UP

from django.db import models

from products.models import Product
from suppliers.models import Supplier


class Purchase(models.Model):
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name='purchases',
    )
    date = models.DateField()
    total = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal('0.00'),
        editable=False,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-id']

    def __str__(self):
        return f'PO-{self.id:04d}'

    def calculate_total(self):
        total = self.items.aggregate(
            total=models.Sum('subtotal')
        )['total'] or Decimal('0.00')
        return total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def save(self, *args, **kwargs):
        # Only calculate total if instance has a primary key (not on initial creation)
        if self.pk:
            self.total = self.calculate_total()
        super().save(*args, **kwargs)


class PurchaseItem(models.Model):
    purchase = models.ForeignKey(
        Purchase,
        on_delete=models.CASCADE,
        related_name='items',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='purchase_items',
    )
    qty = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal('0.00'),
        editable=False,
    )

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f'PI-{self.id:04d} ({self.product.name})'

    def calculate_subtotal(self):
        subtotal = self.qty * self.unit_price
        return subtotal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def save(self, *args, **kwargs):
        self.subtotal = self.calculate_subtotal()
        super().save(*args, **kwargs)
        
        # Update purchase total after saving item
        self.purchase.save()

    def update_product_stock_and_price(self, old_qty=None):
        """
        Update product stock and price based on purchase item.
        old_qty is used for edits to adjust stock properly.
        """
        product = self.product
        
        # Update stock quantity
        if old_qty is not None:
            # Edit case: adjust by the difference
            qty_diff = self.qty - old_qty
            product.stock_qty += qty_diff
        else:
            # Create case: add full quantity
            product.stock_qty += self.qty
        
        # Update unit_price with latest purchase price
        product.unit_price = self.unit_price
        
        # Recalculate sale_price using profit_margin
        product.sale_price = product.calculate_sale_price()
        
        product.save()
