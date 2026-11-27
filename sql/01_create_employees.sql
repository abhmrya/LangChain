
-- Create employees table
CREATE TABLE IF NOT EXISTS public.employees (
    employee_id INTEGER PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    department VARCHAR(100) NOT NULL,
    job_title VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    hire_date DATE NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- Insert fictional employee records
INSERT INTO public.employees (
    employee_id,
    full_name,
    email,
    department,
    job_title,
    city,
    hire_date,
    is_active
)
VALUES
    (101, 'Rahul Sharma', 'rahul.sharma@example.com', 'Engineering', 'Software Engineer', 'Delhi', '2023-01-15', TRUE),
    (102, 'Priya Singh', 'priya.singh@example.com', 'HR', 'HR Manager', 'Mumbai', '2022-06-10', TRUE),
    (103, 'Amit Verma', 'amit.verma@example.com', 'Finance', 'Financial Analyst', 'Noida', '2021-03-20', TRUE),
    (104, 'Neha Gupta', 'neha.gupta@example.com', 'Engineering', 'Backend Developer', 'Bengaluru', '2023-08-05', TRUE),
    (105, 'Vikas Yadav', 'vikas.yadav@example.com', 'Sales', 'Sales Executive', 'Lucknow', '2022-11-12', TRUE),
    (106, 'Anjali Mishra', 'anjali.mishra@example.com', 'Marketing', 'Marketing Specialist', 'Pune', '2024-02-01', TRUE),
    (107, 'Rohit Kumar', 'rohit.kumar@example.com', 'Engineering', 'DevOps Engineer', 'Hyderabad', '2021-09-18', TRUE),
    (108, 'Sneha Patel', 'sneha.patel@example.com', 'Finance', 'Accountant', 'Ahmedabad', '2023-04-25', TRUE),
    (109, 'Karan Mehta', 'karan.mehta@example.com', 'Sales', 'Sales Manager', 'Jaipur', '2020-12-01', TRUE),
    (110, 'Pooja Agarwal', 'pooja.agarwal@example.com', 'HR', 'HR Executive', 'Agra', '2024-05-15', TRUE)
ON CONFLICT (employee_id) DO NOTHING;
