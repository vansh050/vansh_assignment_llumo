from pydantic import BaseModel, Field, BeforeValidator
from typing import Optional, List, Annotated
from datetime import date
from bson import ObjectId

# This is a custom type to handle MongoDB's ObjectId
# It converts a string representation of an ObjectId to a valid ObjectId object
PyObjectId = Annotated[str, BeforeValidator(str)]

class EmployeeModel(BaseModel):
    """
    Pydantic model for an employee document in MongoDB.
    
    The `id` field is an optional alias for `_id` and is used in API responses.
    The `employee_id` is a unique identifier.
    """
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    employee_id: str = Field(...)
    name: str = Field(...)
    department: str = Field(...)
    salary: int = Field(..., gt=0)
    joining_date: date = Field(...)
    skills: List[str] = Field(default_factory=list)

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True

class UpdateEmployeeModel(BaseModel):
    """
    Pydantic model for updating an employee.
    
    All fields are optional, allowing for partial updates.
    """
    name: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[int] = Field(None, gt=0)
    joining_date: Optional[date] = None
    skills: Optional[List[str]] = None

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class AverageSalaryModel(BaseModel):
    """
    Pydantic model for the average salary aggregation output.
    """
    department: str
    avg_salary: float