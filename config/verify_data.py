"""验证演示数据"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'backend'))

from sqlalchemy import text
from database import engine

with engine.connect() as conn:
    for t in ['reviews','cart_items','orders','order_items','shipping','refunds']:
        r = conn.execute(text(f'SELECT COUNT(*) FROM {t}'))
        print(f'{t}: {r.fetchone()[0]} rows')
    
    print()
    r = conn.execute(text(
        'SELECT o.order_no, o.status, o.total_amount, COUNT(oi.id) as items '
        'FROM orders o LEFT JOIN order_items oi ON oi.order_id=o.id '
        'GROUP BY o.id'
    ))
    for row in r.fetchall():
        print(f'  Order {row[0]} | {row[1]:12s} | {float(row[2]):>10.2f} | {row[3]} items')
    
    print()
    r = conn.execute(text('SELECT name, avg_rating, review_count, sales_count FROM products'))
    for row in r.fetchall():
        print(f'  {row[0]}: rating={row[1]} reviews={row[2]} sales={row[3]}')
    
    print()
    r = conn.execute(text('SELECT COUNT(*), AVG(rating) FROM reviews'))
    cnt, avg = r.fetchone()
    print(f'Reviews: {cnt} total, avg rating={avg:.1f}')
