# To-Do Expense

A personal expense tracker built with Django and SQLite. Record daily purchases in Indian rupees, see where your money goes across eight categories, and compare spending from month to month.

![Monthly spending dashboard with daily totals and category breakdown](docs/screenshots/dashboard.png)

Click a day or category to filter the list, or search by description. You can edit or delete entries, and the totals update automatically.

| Edit an expense | Filter by transport |
| --- | --- |
| ![Edit expense form](docs/screenshots/edit.png) | ![Transport expenses and subtotal](docs/screenshots/transport.png) |

Use **Export CSV** to download the selected month as a spreadsheet-friendly file. The export respects the day, category and search filters. Each row includes the date, description, category and amount in INR.

Screenshots use fictional data. A fresh installation starts empty.

## Run locally

With Python 3.13 installed, open PowerShell in the project folder and run

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001
~~~

Open [To-Do Expense](http://127.0.0.1:8001/). This single-user app has no login. Keep it on localhost and back up db.sqlite3 with the server stopped.

Run the tests with ` .\.venv\Scripts\python.exe manage.py test expenses `.
