from src.database.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    try:
        conn.execute(text('DROP TYPE IF EXISTS taskpriority CASCADE'))
        conn.execute(text('DROP TYPE IF EXISTS messagerole CASCADE'))
        conn.commit()
        print('Enum types dropped successfully')
    except Exception as e:
        print(f'Error: {e}')
