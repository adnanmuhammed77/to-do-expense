from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.timezone import localdate

CATEGORIES = {
    'Food & drinks': '#7056db', 'Transport': '#278a86',
    'Shopping': '#e8934d', 'Bills': '#4079cc',
    'Health': '#ce5877', 'Entertainment': '#ac68be',
    'Education': '#819744', 'Other': '#737987',
}


class Expense(models.Model):
    title = models.CharField('Description', max_length=100)
    amount = models.DecimalField('Amount (₹)', max_digits=12, decimal_places=2,
                                 validators=[MinValueValidator(Decimal('0.01'))])
    category = models.CharField(max_length=32, choices=[(x, x) for x in CATEGORIES])
    date = models.DateField(default=localdate)

    class Meta:
        ordering = ['-date', '-pk']

    def __str__(self):
        return self.title
