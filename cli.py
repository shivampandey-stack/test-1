"""Command-line tools for the Orders API."""

import typer

from models import Base, Customer, Order, SessionLocal, engine

cli = typer.Typer()


@cli.command()
def seed():
    """Create the tables and add two sample customers with one order each."""
    Base.metadata.create_all(engine)
    db = SessionLocal()
    for name, email, amount in [("Asha", "asha@example.com", 2500), ("Ravi", "ravi@example.com", 4999)]:
        customer = Customer(name=name, email=email)
        db.add(customer)
        db.flush()
        db.add(Order(customer_id=customer.id, amount_cents=amount))
    db.commit()
    typer.echo("Seeded 2 customers and 2 orders.")


@cli.command()
def reset():
    """Drop every table. Destroys all data."""
    Base.metadata.drop_all(engine)
    typer.echo("Dropped all tables.")


if __name__ == "__main__":
    cli()
