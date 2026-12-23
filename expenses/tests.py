from datetime import timedelta
from django.test import TestCase
from django.utils.timezone import localdate
from .models import Expense


class DashboardTests(TestCase):
    def setUp(self):
        self.data = dict(title='Lunch', amount='100.25', category='Food & drinks', date=localdate())

    def test_expenses(self):
        self.assertContains(self.client.get('/'), 'No spending yet')
        self.assertContains(self.client.post('/', self.data, follow=True), 'Lunch')
        row = Expense.objects.get()
        self.assertContains(self.client.get(f'/edit/{row.pk}/'), 'Lunch')
        self.client.post(f'/edit/{row.pk}/', dict(self.data, title='Dinner', amount='45.50'))
        self.assertContains(self.client.get('/'), '₹45.50')
        self.assertEqual(self.client.get(f'/delete/{row.pk}/').status_code, 405)
        self.client.post(f'/delete/{row.pk}/')
        self.assertFalse(Expense.objects.exists())

    def test_invalid(self):
        for change in [dict(amount='0'), dict(amount='-9'), dict(category='fake'),
                       dict(date=localdate()+timedelta(days=1))]:
            self.assertContains(self.client.post('/', self.data | change), 'errorlist')
        self.assertFalse(Expense.objects.exists())

    def test_filters(self):
        self.client.post('/', self.data)
        self.client.post('/', dict(self.data, category='Transport', title='Taxi'))
        last = localdate().replace(day=1)-timedelta(days=1)
        self.client.post('/', dict(self.data, date=last, title='Tea'))
        response = self.client.get('/', {'category':'Transport','day':localdate().day,'q':'tax'})
        self.assertEqual(response.context['total'], 200.50)
        self.assertEqual(response.context['subtotal'], 100.25)
        self.assertEqual([e.title for e in response.context['results']], ['Taxi'])
        self.assertContains(self.client.get('/', {'month':last.strftime('%Y-%m')}), 'Tea')
