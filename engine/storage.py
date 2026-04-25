import os
import json
from typing import Dict, Any, List

DATA_DIR = "data"

def init_storage():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    default_db = os.path.join(DATA_DIR, "default")
    if not os.path.exists(default_db):
        os.makedirs(default_db)

def get_db_path(db_name: str) -> str:
    return os.path.join(DATA_DIR, db_name)

def get_table_path(db_name: str, table_name: str) -> str:
    return os.path.join(DATA_DIR, db_name, f"{table_name}.json")

def create_database(db_name: str):
    db_path = get_db_path(db_name)
    if os.path.exists(db_path):
        raise ValueError(f"Database '{db_name}' already exists.")
    os.makedirs(db_path)

def create_table(db_name: str, table_name: str, schema: List[Dict[str, str]]):
    db_path = get_db_path(db_name)
    if not os.path.exists(db_path):
        raise ValueError(f"Database '{db_name}' does not exist.")
    
    table_path = get_table_path(db_name, table_name)
    if os.path.exists(table_path):
        raise ValueError(f"Table '{table_name}' already exists in database '{db_name}'.")
    
    table_data = {
        "schema": schema,  # e.g., [{"name": "id", "type": "int"}, {"name": "name", "type": "varchar"}]
        "rows": []
    }
    with open(table_path, "w") as f:
        json.dump(table_data, f, indent=2)

def read_table(db_name: str, table_name: str) -> Dict[str, Any]:
    table_path = get_table_path(db_name, table_name)
    if not os.path.exists(table_path):
        raise ValueError(f"Table '{table_name}' does not exist in database '{db_name}'.")
    
    with open(table_path, "r") as f:
        return json.load(f)

def write_table(db_name: str, table_name: str, table_data: Dict[str, Any]):
    table_path = get_table_path(db_name, table_name)
    if not os.path.exists(table_path):
        raise ValueError(f"Table '{table_name}' does not exist in database '{db_name}'.")
    
    with open(table_path, "w") as f:
        json.dump(table_data, f, indent=2)

def insert_row(db_name: str, table_name: str, row: Dict[str, Any]):
    table_data = read_table(db_name, table_name)
    
    # Optional: Basic schema validation could happen here.
    
    table_data["rows"].append(row)
    write_table(db_name, table_name, table_data)

init_storage()
