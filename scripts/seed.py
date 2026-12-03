import os, sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from app.db.session import SessionLocal, Base, engine
from app.models.entities import Order

Base.metadata.create_all(bind=engine)
db = SessionLocal()
orders = [
    Order(id='ORD-1001', customer_id='CUS-1', product='Wireless Headphones', status='OUT_FOR_DELIVERY', total=2999, expected_delivery='2026-12-03', last_updated='2026-11-25 10:42 IST'),
    Order(id='ORD-1002', customer_id='CUS-2', product='Mechanical Keyboard', status='SHIPPED', total=4499, expected_delivery='2026-12-04', last_updated='2026-11-25 08:10 IST'),
    Order(id='ORD-1003', customer_id='CUS-3', product='USB-C Hub', status='DELIVERED', total=1799, expected_delivery='2026-11-22', last_updated='2026-11-22 16:30 IST'),
    Order(id='ORD-1004', customer_id='CUS-4', product='4K Monitor', status='PROCESSING', total=22999, expected_delivery='2026-12-06', last_updated='2026-11-25 09:15 IST'),
    Order(id='ORD-1005', customer_id='CUS-5', product='Laptop Stand', status='SHIPPED', total=3499, expected_delivery='2026-12-05', last_updated='2026-11-25 11:20 IST'),
]
for o in orders:
    if not db.get(Order, o.id): db.add(o)
db.commit(); db.close(); print('Seeded orders')
