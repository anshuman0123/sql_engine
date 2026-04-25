import os
import time
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from engine import execute_query
import traceback

app = FastAPI(title="Online SQL Engine")

# Ensure static directory exists
if not os.path.exists("static"):
    os.makedirs("static")

app.mount("/static", StaticFiles(directory="static"), name="static")

class QueryRequest(BaseModel):
    query: str
    database: str = "default"

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.post("/query")
def run_query(request: QueryRequest):
    start_time = time.time()
    try:
        queries = [q.strip() for q in request.query.split(';') if q.strip()]
        if not queries:
            raise ValueError("No query provided")
            
        result = None
        for q in queries:
            result = execute_query(q, current_db=request.database)
            
        exec_time = time.time() - start_time
        if result:
            result["execution_time_ms"] = round(exec_time * 1000, 2)
        return result
    except Exception as e:
        exec_time = time.time() - start_time
        print(traceback.format_exc())
        return JSONResponse(
            status_code=400, 
            content={
                "status": "error", 
                "message": str(e), 
                "execution_time_ms": round(exec_time * 1000, 2)
            }
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
