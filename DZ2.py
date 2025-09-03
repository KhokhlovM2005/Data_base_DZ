import json
import sqlalchemy
from sqlalchemy.orm import sessionmaker
from models2 import create_tables, Publisher, Shop, Book, Stock, Sale
from datetime import date

DSN = 'postgresql://postgres:Ctrhtn00!@localhost:5432/author'
engine = sqlalchemy.create_engine(DSN)

create_tables(engine)

# сессия
Session = sessionmaker(bind=engine)
session = Session()


# создание объектов
p1 = Publisher(name="Пушкин")
session.add(p1)
session.commit()

b1 = Book(title="Капитанская дочка", id_publisher=1)
b2 = Book(title="Руслан и Людмила", id_publisher=1)
b3 = Book(title="Евгений Онегин", id_publisher=1)
session.add_all([b1, b2, b3,])
session.commit()

sh1 = Shop(name="Буквоед")
sh2 = Shop(name="Лабиринт")
sh3 = Shop(name="Книжный дом")
session.add_all([sh1, sh2, sh3])
session.commit()


st1 = Stock(id_book=b1.id, id_shop=sh1.id, count=15)  # Капитанская дочка в Буквоеде
st2 = Stock(id_book=b1.id, id_shop=sh2.id, count=8)   # Капитанская дочка в Лабиринте
st3 = Stock(id_book=b2.id, id_shop=sh1.id, count=10)  # Руслан и Людмила в Буквоеде
st4 = Stock(id_book=b3.id, id_shop=sh3.id, count=5)   # Евгений Онегин в Книжном доме
st5 = Stock(id_book=b2.id, id_shop=sh3.id, count=12)  # Руслан и Людмила в Книжном доме


session.add_all([st1, st2, st3, st4, st5])
session.commit()

#заполняем таблицу Sale (используем реальные ID из Stock!)
s1 = Sale(price=600.00, date_sale=date(2022, 11, 9), id_stock=st1.id, count=2)   # Продажа из Буквоеда
s2 = Sale(price=580.00, date_sale=date(2022, 11, 5), id_stock=st2.id, count=1)   # Продажа из Лабиринта
s3 = Sale(price=500.00, date_sale=date(2022, 11, 8), id_stock=st3.id, count=1)   # Продажа из Буквоеда
s4 = Sale(price=490.00, date_sale=date(2022, 11, 2), id_stock=st4.id, count=1)   # Продажа из Книжного дома
s5 = Sale(price=600.00, date_sale=date(2022, 10, 26), id_stock=st1.id, count=3)  # Еще продажа из Буквоеда

session.add_all([s1, s2, s3, s4, s5])
session.commit()

session.commit()
print(f"Добавлен издатель: {p1.name} с ID: {p1.id}")

# запросы
# Все продажи книг издателя "Пушкин"
query1 = (
    session.query(
        Book.title,
        Shop.name,
        Sale.price,
        Sale.date_sale
    )
    .select_from(Publisher)
    .join(Book, Book.id_publisher == Publisher.id)
    .join(Stock, Stock.id_book == Book.id)
    .join(Shop, Shop.id == Stock.id_shop)
    .join(Sale, Sale.id_stock == Stock.id)
    .filter(Publisher.name == "Пушкин")
    .order_by(Sale.date_sale.desc())
)

results1 = query1.all()
print("Продажи книг Пушкина:")
for title, shop_name, price, date_sale in results1:
    print(f"{title} | {shop_name} | {price} | {date_sale}")