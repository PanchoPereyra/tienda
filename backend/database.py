# - SQLModel: nos permitirá definir las tablas de la base de datos.
# - create_engine: crea el motor que administra las conexiones.
# - Session: permite realizar consultas y operaciones en la base de datos.
# - DATABASE_URL: contiene los datos de conexión.
# - echo=True: muestra en la consola las consultas SQL que ejecuta SQLModel.
# - get_session(): proporciona una sesión para que nuestros endpoints puedan trabajar con la base de datos.


from sqlmodel import SQLModel, create_engine, Session

# Datos para conectarnos a PostgreSQL
DATABASE_URL = "postgresql+psycopg://postgres:admin@localhost:5432/tienda_educativa"

# Creamos el motor de conexión
engine = create_engine(DATABASE_URL, echo=True)


# Función para obtener una sesión de base de datos
def get_session():
    with Session(engine) as session:
        yield session
