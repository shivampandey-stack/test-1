# Orders API

A small FastAPI service that manages customers and their orders, takes payment
webhooks from the payment provider and emails customers when an order is paid.

## Run

```bash
pip install -r requirements.txt
python cli.py seed        # create the SQLite database with sample data
uvicorn main:app --reload
```

Settings come from environment variables: `DATABASE_URL` (default `sqlite:///orders.db`),
`PAYMENTS_API_URL`, `PAYMENTS_API_KEY` and `EMAIL_API_URL`.
