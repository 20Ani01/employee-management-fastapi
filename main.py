from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import sqlite3
import math
import os


app = FastAPI()


# -----------------------------------------------------
# DATABASE
# -----------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_NAME = os.path.join(
    BASE_DIR,
    "Employees.db"
)

TABLE_NAME = "employees_tbl"


# -----------------------------------------------------
# DATABASE FUNCTION
# -----------------------------------------------------

def get_employees_from_database(
    filters,
    page=1,
    limit=10
):

    conditions = []
    values = []

    for column, value in filters.items():

        if value is not None:

            conditions.append(
                f"{column} = ?"
            )

            values.append(value)

    offset = (page - 1) * limit

    conn = sqlite3.connect(DB_NAME)

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()


    # -------------------------------------------------
    # GET TOTAL NUMBER OF RECORDS
    # -------------------------------------------------

    count_query = f"""
        SELECT COUNT(*)
        FROM {TABLE_NAME}
    """

    if conditions:

        count_query += (
            " WHERE " +
            " AND ".join(conditions)
        )

    cursor.execute(
        count_query,
        values
    )

    total_records = cursor.fetchone()[0]


    # -------------------------------------------------
    # GET RECORDS FOR CURRENT PAGE
    # -------------------------------------------------

    query = f"""
        SELECT *
        FROM {TABLE_NAME}
    """

    if conditions:

        query += (
            " WHERE " +
            " AND ".join(conditions)
        )

    query += """
        LIMIT ? OFFSET ?
    """

    query_values = values + [
        limit,
        offset
    ]

    cursor.execute(
        query,
        query_values
    )

    records = cursor.fetchall()


    data = [
        dict(record)
        for record in records
    ]


    conn.close()


    # -------------------------------------------------
    # PAGINATION INFORMATION
    # -------------------------------------------------

    total_pages = math.ceil(
        total_records / limit
    )

    if total_records == 0:

        total_pages = 0


    start_record = 0
    end_record = 0


    if total_records > 0:

        start_record = offset + 1

        end_record = min(
            offset + limit,
            total_records
        )


    return {

        "data": data,

        "total_records": total_records,

        "total_pages": total_pages,

        "current_page": page,

        "limit": limit,

        "start_record": start_record,

        "end_record": end_record

    }


# -----------------------------------------------------
# GET EMPLOYEES
# -----------------------------------------------------

@app.get("/employees")
def get_employees(

    name: str | None = None,

    department: str | None = None,

    designation: str | None = None,

    joining_date: str | None = None,

    location: str | None = None,

    employment_type: str | None = None,

    employee_id: int | None = None,

    salary: int | None = None,

    age: int | None = None

):


    filters = {

        "name": name,

        "department": department,

        "designation": designation,

        "joining_date": joining_date,

        "location": location,

        "employment_type": employment_type,

        "employee_id": employee_id,

        "salary": salary,

        "age": age

    }


    # -------------------------------------------------
    # REMOVE EMPTY FILTERS
    # -------------------------------------------------

    filters = {

        key: value

        for key, value in filters.items()

        if value is not None

    }


    return get_employees_from_database(

        filters=filters,

        page=1,

        limit=10

    )


# -----------------------------------------------------
# PAGINATION REQUEST
# -----------------------------------------------------

class EmployeePageRequest(BaseModel):

    page: int

    name: str | None = None

    department: str | None = None

    designation: str | None = None

    joining_date: str | None = None

    location: str | None = None

    employment_type: str | None = None

    employee_id: int | None = None

    salary: int | None = None

    age: int | None = None


# -----------------------------------------------------
# POST EMPLOYEE PAGE
# -----------------------------------------------------

@app.post("/employees/page")
def get_employee_page(

    request: EmployeePageRequest

):


    filters = {

        "name": request.name,

        "department": request.department,

        "designation": request.designation,

        "joining_date": request.joining_date,

        "location": request.location,

        "employment_type": request.employment_type,

        "employee_id": request.employee_id,

        "salary": request.salary,

        "age": request.age

    }


    # -------------------------------------------------
    # REMOVE EMPTY FILTERS
    # -------------------------------------------------

    filters = {

        key: value

        for key, value in filters.items()

        if value is not None

    }


    return get_employees_from_database(

        filters=filters,

        page=request.page,

        limit=10

    )


# -----------------------------------------------------
# WEB PAGE
# -----------------------------------------------------

@app.get(
    "/web",
    response_class=HTMLResponse
)
def web_page():

    template_path = os.path.join(
        BASE_DIR,
        "templates",
        "index.html"
    )


    with open(

        template_path,

        "r",

        encoding="utf-8"

    ) as file:

        return file.read()