"""
Database Setup Script
Creates database and schema
"""

import os
import subprocess
from sqlalchemy import create_engine, text


def create_database():
    """Create PostgreSQL database"""
    db_user = os.getenv('DB_USER', 'postgres')
    db_password = os.getenv('DB_PASSWORD', 'postgres')
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '5432')
    db_name = os.getenv('DB_NAME', 'bi_assignment')
    
    # Connect to postgres database to create new database
    connection_string = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/postgres"
    engine = create_engine(connection_string)
    
    try:
        with engine.connect() as conn:
            conn.execute(text("COMMIT"))
            conn.execute(text(f"CREATE DATABASE {db_name}"))
            print(f"Database '{db_name}' created successfully")
    except Exception as e:
        print(f"Database may already exist or error occurred: {e}")
    finally:
        engine.dispose()


def execute_schema_sql():
    """Execute schema.sql file"""
    db_user = os.getenv('DB_USER', 'postgres')
    db_password = os.getenv('DB_PASSWORD', 'postgres')
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '5432')
    db_name = os.getenv('DB_NAME', 'bi_assignment')
    
    connection_string = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    engine = create_engine(connection_string)
    
    schema_file = os.path.join(os.path.dirname(__file__), '../sql/schema.sql')
    
    try:
        with open(schema_file, 'r') as f:
            sql = f.read()
        
        with engine.connect() as conn:
            conn.execute(text(sql))
            conn.commit()
            print("Schema created successfully")
    except Exception as e:
        print(f"Error creating schema: {e}")
    finally:
        engine.dispose()


def execute_seed_data():
    """Execute seed_data.sql file"""
    db_user = os.getenv('DB_USER', 'postgres')
    db_password = os.getenv('DB_PASSWORD', 'postgres')
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '5432')
    db_name = os.getenv('DB_NAME', 'bi_assignment')
    
    connection_string = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    engine = create_engine(connection_string)
    
    seed_file = os.path.join(os.path.dirname(__file__), '../sql/seed_data.sql')
    
    try:
        with open(seed_file, 'r') as f:
            sql = f.read()
        
        with engine.connect() as conn:
            conn.execute(text(sql))
            conn.commit()
            print("Seed data loaded successfully")
    except Exception as e:
        print(f"Error loading seed data: {e}")
    finally:
        engine.dispose()


def main():
    """Main setup function"""
    print("Setting up database...")
    
    # Create database
    create_database()
    
    # Create schema
    execute_schema_sql()
    
    # Load seed data
    execute_seed_data()
    
    print("Database setup complete!")


if __name__ == "__main__":
    main()
