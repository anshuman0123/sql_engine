from typing import Dict, Any, List
from . import storage

class Executor:
    def __init__(self, current_db: str):
        self.current_db = current_db

    def execute(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        op_type = ast.get("type")
        if op_type == "CREATE_DATABASE":
            storage.create_database(ast["name"])
            return {"status": "success", "message": f"Database {ast['name']} created."}
        elif op_type == "CREATE_TABLE":
            storage.create_table(self.current_db, ast["name"], ast["columns"])
            return {"status": "success", "message": f"Table {ast['name']} created."}
        elif op_type == "INSERT":
            table_data = storage.read_table(self.current_db, ast["table"])
            schema = table_data["schema"]
            if len(schema) != len(ast["values"]):
                raise ValueError("Insert values count does not match schema columns count")
            row = {}
            for col, val in zip(schema, ast["values"]):
                row[col["name"]] = val
            storage.insert_row(self.current_db, ast["table"], row)
            return {"status": "success", "message": "Row inserted."}
        elif op_type == "SELECT":
            table_data = storage.read_table(self.current_db, ast["table"])
            rows = table_data["rows"]
            
            # Filtering
            if "where" in ast:
                rows = [r for r in rows if self._evaluate_condition(r, ast["where"])]
                
            # Projection
            cols = ast["columns"]
            if cols != ["*"]:
                filtered_rows = []
                for r in rows:
                    filtered_rows.append({k: v for k, v in r.items() if k in cols})
                rows = filtered_rows
                
            return {"status": "success", "data": rows, "columns": cols if cols != ["*"] else [c["name"] for c in table_data["schema"]]}
        elif op_type == "UPDATE":
            table_data = storage.read_table(self.current_db, ast["table"])
            rows = table_data["rows"]
            updated = 0
            for r in rows:
                if "where" not in ast or self._evaluate_condition(r, ast["where"]):
                    r[ast["set"]["column"]] = ast["set"]["value"]
                    updated += 1
            storage.write_table(self.current_db, ast["table"], table_data)
            return {"status": "success", "message": f"{updated} rows updated."}
        elif op_type == "DELETE":
            table_data = storage.read_table(self.current_db, ast["table"])
            initial_count = len(table_data["rows"])
            if "where" in ast:
                table_data["rows"] = [r for r in table_data["rows"] if not self._evaluate_condition(r, ast["where"])]
            else:
                table_data["rows"] = []
            deleted = initial_count - len(table_data["rows"])
            storage.write_table(self.current_db, ast["table"], table_data)
            return {"status": "success", "message": f"{deleted} rows deleted."}
            
        raise ValueError(f"Unknown operation type: {op_type}")

    def _evaluate_condition(self, row: Dict[str, Any], condition: Dict[str, Any]) -> bool:
        left_val = row.get(condition["left"], condition["left"])
        right_val = condition["right"]
        op = condition["operator"]
        
        if op == "=" or op == "==":
            return left_val == right_val
        elif op == "!=" or op == "<>":
            return left_val != right_val
        elif op == ">":
            return left_val > right_val
        elif op == "<":
            return left_val < right_val
        elif op == ">=":
            return left_val >= right_val
        elif op == "<=":
            return left_val <= right_val
        return False
