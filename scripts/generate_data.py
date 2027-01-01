import random, sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from faker import Faker

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def generate():
    r = random.Random(42)
    f = Faker("en_US")
    f.seed_instance(42)
    catalog = [
        (
            "Electronics",
            "Technology",
            "Headphones Speaker Keyboard Charger Camera Tablet Mouse Monitor Router Laptop",
        ),
        (
            "Apparel",
            "Lifestyle",
            "Shirt Jeans Jacket Scarf Dress Sweater Socks Hoodie Shorts Coat",
        ),
        (
            "Kitchen",
            "Home",
            "Pan Kettle Mixer Blender Mug Toaster Bowl Tray Skillet Flask",
        ),
        (
            "Groceries",
            "Essentials",
            "Rice Coffee Tea Oats Almonds Flour Honey Lentils Pasta Cereal",
        ),
        (
            "Sports",
            "Lifestyle",
            "Racket Ball Helmet Mat Gloves Dumbbells Net Goggles Cleats Bat",
        ),
        (
            "Beauty",
            "Essentials",
            "Shampoo Lotion Serum Cleanser Toner Balm Mascara Powder Soap Conditioner",
        ),
    ]
    categories = [(i, n, d) for i, (n, d, _) in enumerate(catalog, 1)]
    stores = [
        (
            i + 1,
            c,
            ["North", "South", "East", "West"][i // 3],
            f.name(),
            ["Flagship", "Express", "Online"][i % 3],
        )
        for i, c in enumerate(
            "Chicago Detroit Minneapolis Dallas Austin Miami Boston Newark Philadelphia Seattle Portland Oakland".split()
        )
    ]

    def messy(s):
        return "  " + s.lower() + "  "

    products = []
    dirty = r.sample(range(60), 6)
    for j, (_, _, names) in enumerate(catalog):
        for n in names.split():
            i = len(products)
            label = r.choice(["Prime", "Everyday", "Classic", "Select"]) + " " + n
            products.append(
                (
                    i + 1,
                    messy(label) if i in dirty else label,
                    j + 1,
                    Decimal(
                        r.randint(500, [120000, 15000, 25000, 3000, 30000, 8000][j])
                    )
                    / 100,
                )
            )
    customers = []
    dirty = r.sample(range(242), 25)
    missing = r.sample(range(242), 20)
    for i in range(242):
        name = f.first_name() + " " + f.last_name()
        customers.append(
            (
                i + 1,
                messy(name) if i in dirty else name,
                None if i in missing else f.user_name() + str(i) + "@example.com",
                f.city(),
                r.choice(["Standard", "Silver", "Gold"]),
                f.date_between(date(2021, 1, 1), date(2023, 12, 31)),
            )
        )
    for row in r.sample([x for x in customers if x[2] and x[1] == x[1].strip()], 8):
        customers.append((len(customers) + 1, *row[1:]))
    orders = []
    items = []
    for i in range(900):
        orders.append(
            (
                i + 1,
                r.randint(1, 250),
                r.randint(1, 12),
                date(2024, 1, 1) + timedelta(days=i * 546 // 899),
            )
        )
        for pid, _, _, price in r.sample(products, r.randint(1, 5)):
            qty = r.randint(1, 10)
            discount = (price * qty * r.choice([0, 0, 5, 10, 15]) / 100).quantize(
                Decimal(".01")
            )
            items.append((len(items) + 1, i + 1, pid, qty, price, discount))
    for i in r.sample(range(len(items)), round(len(items) * 0.02)):
        items[i] = (*items[i][:-1], -max(Decimal("1"), items[i][-1]))
    return dict(
        Categories=categories,
        Stores=stores,
        Products=products,
        Customers=customers,
        Orders=orders,
        Order_Items=items,
    )


def seed(cur):
    data = generate()
    for table in data:
        cur.execute(f"SELECT COUNT(*) FROM novamart_oltp.{table}")
        if cur.fetchone()[0]:
            raise RuntimeError("Source already populated. Use python main.py run")
    for table, rows in data.items():
        fields = ",".join(["%s"] * len(rows[0]))
        cur.executemany(f"INSERT INTO novamart_oltp.{table} VALUES ({fields})", rows)
        print(table, len(rows))


if __name__ == "__main__":
    from src.db_manager import DatabaseManager

    with DatabaseManager().transaction() as cur:
        seed(cur)
