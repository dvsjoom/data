
from database import engine, Base
from models import User, Report


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Таблицы успешно созданы!")


if __name__ == "__main__":
    init_db()
