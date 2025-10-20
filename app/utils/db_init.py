from typing import Iterable
from app.repository.models import Building, Organization, Phone, Activity, organization_activities
from sqlalchemy import select
import typing
if typing.TYPE_CHECKING:
    from app.api.app import Application


async def initialize_test_data(app: "Application") -> None:
    async with app.db.session() as session:
        existing = await session.execute(select(Building.id).limit(1))
        if existing.scalar() is not None:
            return

        food = Activity(name="Еда")
        meat = Activity(name="Мясная продукция", parent=food)
        milk = Activity(name="Молочная продукция", parent=food)

        cars = Activity(name="Автомобили")
        trucks = Activity(name="Грузовые", parent=cars)
        cars_light = Activity(name="Легковые", parent=cars)
        parts = Activity(name="Запчасти", parent=cars_light)
        accessories = Activity(name="Аксессуары", parent=cars_light)

        session.add_all([food, meat, milk, cars, trucks, cars_light, parts, accessories])

        b1 = Building(address="г. Москва, ул. Ленина 1, офис 3", latitude=55.7558, longitude=37.6173)
        b2 = Building(address="г. Москва, ул. Тверская 10", latitude=55.7650, longitude=37.6050)
        session.add_all([b1, b2])

        await session.flush()


        o1 = Organization(name="ООО Рога и Копыта", building=b1)
        o1.phones = [Phone(number="2-222-222"), Phone(number="8-923-666-13-13")]
        o1.activities = [meat, milk]

        o2 = Organization(name="ИП Автодеталь", building=b2)
        o2.phones = [Phone(number="3-333-333")]
        o2.activities = [parts, accessories]

        session.add_all([o1, o2])
        await session.commit()

