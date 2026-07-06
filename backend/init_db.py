from backend.app.database import engine, Base
import backend.app.models


# from backend.config import Base, engine
# import backend.models  # Import models to register tables

print("Creating tables...")
Base.metadata.create_all(bind=engine)
print("Tables created successfully!")
