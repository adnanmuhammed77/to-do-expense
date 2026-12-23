import calendar
from collections import defaultdict
from datetime import datetime, timedelta

from django import forms
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.timezone import localdate
from django.views.decorators.http import require_POST

from .models import Expense, CATEGORIES


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'amount', 'category', 'date']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Lunch at the café'}),
            'amount': forms.NumberInput(attrs={'min': '0.01', 'placeholder': '0.00'}),
            'date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
        }

    def clean_date(self):
        day = self.cleaned_data['date']
        if day > localdate() or day.year < 1900:
            raise forms.ValidationError('Choose a date between 1900 and today.')
        return day


def month_url(day):
    return reverse('home') + day.strftime('?month=%Y-%m')


def dashboard(request, pk=None):
    today = localdate()
    current = today.replace(day=1)
    try:
        start = datetime.strptime(request.GET.get('month', ''), '%Y-%m').date()
    except ValueError:
        start = current
    if start > current or start.year < 1900:
        start = current
    item = get_object_or_404(Expense, pk=pk) if pk else None
    if item:
        start = item.date.replace(day=1)
    days = calendar.monthrange(start.year, start.month)[1]
    end = start.replace(day=days)
    form = ExpenseForm(request.POST if request.method == 'POST' else None, instance=item,
                       initial={} if item else {'date': min(today, end)})
    form.fields['date'].widget.attrs.update(max=today.isoformat(), min='1900-01-01')
    if request.method == 'POST' and form.is_valid():
        saved = form.save()
        messages.success(request, 'Changes saved.' if pk else 'Expense added.')
        return redirect(month_url(saved.date))

    entries = list(Expense.objects.filter(date__range=(start, end)))
    totals, daily = defaultdict(int), defaultdict(int)
    for entry in entries:
        totals[entry.category] += entry.amount
        daily[entry.date.day] += entry.amount
        entry.color = CATEGORIES[entry.category]
    total = sum(totals.values())
    breakdown = [(key, CATEGORIES[key], amount, round(100 * amount / total, 1))
                 for key, amount in sorted(totals.items(), key=lambda pair: -pair[1])]
    peak = max(daily.values(), default=1)
    bars = [(i, daily[i], round(100 * daily[i] / peak, 1)) for i in range(1, days + 1)]
    category = request.GET.get('category', '')
    query = request.GET.get('q', '').strip()
    day = request.GET.get('day', '')
    results = [e for e in entries if (not category or category == e.category)
               and (not day or str(e.date.day) == day) and query.casefold() in e.title.casefold()]
    return render(request, 'dashboard.html', {
        'form': form, 'editing': pk, 'start': start, 'month': start.strftime('%Y-%m'),
        'prev': month_url(start - timedelta(days=1)) if start.year > 1900 or start.month > 1 else '',
        'next': month_url(end + timedelta(days=1)) if start < current else '',
        'total': total, 'today': today, 'spent_today': daily[today.day] if start == current else None,
        'bars': bars, 'breakdown': breakdown, 'categories': CATEGORIES,
        'count': len(entries), 'results': results, 'category': category, 'q': query, 'day': day,
        'filtered': category or query or day, 'subtotal': sum(e.amount for e in results),
    })


@require_POST
def remove(request, pk):
    item = get_object_or_404(Expense, pk=pk)
    url = month_url(item.date)
    item.delete()
    messages.success(request, 'Expense deleted.')
    return redirect(url)
