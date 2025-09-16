from fastapi import FastAPI, HTTPException, status, Query
from fastapi.responses import JSONResponse
from typing import List
from pymongo.errors import DuplicateKeyError
from database import employee_collection
from models import EmployeeModel, UpdateEmployeeModel, AverageSalaryModel
from bson import ObjectId

app = FastAPI()

# Section 2: Core CRUD APIs

@app.post("/employees", response_model=EmployeeModel, status_code=status.HTTP_201_CREATED)
async def create_employee(employee: EmployeeModel):
    """
    1. Create a new employee record.
    """
    try:
        employee_dict = employee.model_dump(by_alias=True, exclude_unset=True)
        new_employee = employee_collection.insert_one(employee_dict)
        created_employee = employee_collection.find_one({"_id": new_employee.inserted_id})
        return created_employee
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Employee with ID '{employee.employee_id}' already exists."
        )

@app.get("/employees/{employee_id}", response_model=EmployeeModel)
async def get_employee(employee_id: str):
    """
    2. Get employee details by employee_id.
    """
    employee = employee_collection.find_one({"employee_id": employee_id})
    if employee:
        return employee
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

@app.put("/employees/{employee_id}", response_model=EmployeeModel)
async def update_employee(employee_id: str, employee_data: UpdateEmployeeModel):
    """
    3. Update employee details. Allows for partial updates.
    """
    employee = employee_collection.find_one({"employee_id": employee_id})
    if employee:
        update_data = employee_data.model_dump(exclude_unset=True)
        if update_data:
            employee_collection.update_one({"employee_id": employee_id}, {"$set": update_data})
            updated_employee = employee_collection.find_one({"employee_id": employee_id})
            return updated_employee
        return employee
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

@app.delete("/employees/{employee_id}")
async def delete_employee(employee_id: str):
    """
    4. Delete an employee record.
    """
    result = employee_collection.delete_one({"employee_id": employee_id})
    if result.deleted_count == 1:
        return {"message": "Employee deleted successfully."}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

# Section 3: Querying & Aggregation

@app.get("/employees", response_model=List[EmployeeModel])
async def list_employees(department: str = Query(None)):
    """
    5. List employees by department, sorted by joining date (newest first).
    """
    query = {}
    if department:
        query["department"] = department
    
    # Sort by joining_date in descending order (-1) for newest first
    employees = list(employee_collection.find(query).sort("joining_date", -1))
    return employees

@app.get("/employees/avg-salary", response_model=List[AverageSalaryModel])
async def get_average_salary():
    """
    6. Use MongoDB aggregation to compute average salary by department.
    """
    pipeline = [
        {"$group": {
            "_id": "$department",
            "avg_salary": {"$avg": "$salary"}
        }},
        {"$project": {
            "department": "$_id",
            "avg_salary": {"$round": ["$avg_salary", 2]},
            "_id": 0
        }}
    ]
    
    avg_salaries = list(employee_collection.aggregate(pipeline))
    return avg_salaries

@app.get("/employees/search", response_model=List[EmployeeModel])
async def search_employees_by_skill(skill: str = Query(...)):
    """
    7. Return employees who have the given skill in their skills array.
    """
    employees = list(employee_collection.find({"skills": {"$in": [skill]}}))
    return employees