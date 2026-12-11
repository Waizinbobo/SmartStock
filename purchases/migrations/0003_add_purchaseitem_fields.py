# Generated manually to add qty, unit_price, and subtotal to PurchaseItem
# and update Purchase.total field

from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('purchases', '0002_purchase_item'),
    ]

    operations = [
        # Add qty field to PurchaseItem
        migrations.AddField(
            model_name='purchaseitem',
            name='qty',
            field=models.PositiveIntegerField(default=1),
        ),
        # Add unit_price field to PurchaseItem
        migrations.AddField(
            model_name='purchaseitem',
            name='unit_price',
            field=models.DecimalField(max_digits=12, decimal_places=2),
        ),
        # Add subtotal field to PurchaseItem
        migrations.AddField(
            model_name='purchaseitem',
            name='subtotal',
            field=models.DecimalField(
                max_digits=14,
                decimal_places=2,
                default=Decimal('0.00'),
                editable=False,
            ),
        ),
        # Modify Purchase.total field to be non-editable with default
        migrations.AlterField(
            model_name='purchase',
            name='total',
            field=models.DecimalField(
                max_digits=14,
                decimal_places=2,
                default=Decimal('0.00'),
                editable=False,
            ),
        ),
    ]
