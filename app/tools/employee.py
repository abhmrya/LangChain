
import json

from langchain.tools import tool
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import text

from app.database import SessionLocal


class EmployeeLookupInput(BaseModel):
    employee_id: int = Field(
        description="Unique ID of the employee to retrieve.",
        gt=0,
    )


class EmployeeListInput(BaseModel):
    department: str | None = Field(
        default=None,
        description="Optional department filter, such as Engineering or HR.",
    )

    limit: int = Field(
        default=100,
        ge=1,
        le=100,
        description="Maximum number of employees to retrieve.",
    )

    @field_validator("department")
    @classmethod
    def validate_department(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            return None

        return value


@tool(args_schema=EmployeeLookupInput)
def get_employee_by_id(employee_id: int) -> str:
    """
    Retrieve one employee's details using their employee ID.
    """
    query = text("""
        SELECT
            employee_id,
            full_name,
            department,
            job_title,
            city,
            hire_date,
            is_active
        FROM public.employees
        WHERE employee_id = :employee_id
    """)

    try:
        with SessionLocal() as session:
            result = session.execute(
                query,
                {"employee_id": employee_id},
            )

            employee = result.mappings().one_or_none()

            if employee is None:
                return json.dumps({
                    "error": f"Employee {employee_id} not found."
                })

            return json.dumps(
                dict(employee),
                default=str,
                indent=2,
            )

    except Exception:
        return json.dumps({
            "error": "Unable to retrieve employee information."
        })


@tool(args_schema=EmployeeListInput)
def list_employees(
    department: str | None = None,
    limit: int = 100,
) -> str:
    """
    Retrieve employees, optionally filtered by department.
    """
    if department:
        query = text("""
            SELECT
                employee_id,
                full_name,
                department,
                job_title,
                city,
                hire_date,
                is_active
            FROM public.employees
            WHERE LOWER(department) = LOWER(:department)
            ORDER BY employee_id
            LIMIT :limit
        """)

        parameters = {
            "department": department,
            "limit": limit,
        }

    else:
        query = text("""
            SELECT
                employee_id,
                full_name,
                department,
                job_title,
                city,
                hire_date,
                is_active
            FROM public.employees
            ORDER BY employee_id
            LIMIT :limit
        """)

        parameters = {"limit": limit}

    try:
        with SessionLocal() as session:
            result = session.execute(
                query,
                parameters,
            )

            employees = [
                dict(row)
                for row in result.mappings().all()
            ]

            return json.dumps(
                {
                    "count": len(employees),
                    "employees": employees,
                },
                default=str,
                indent=2,
            )

    except Exception:
        return json.dumps({
            "error": "Unable to retrieve employee records."
        })
