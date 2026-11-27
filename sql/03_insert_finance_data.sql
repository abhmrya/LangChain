
-- ============================================
-- Enterprise AI Super Agent
-- Finance Sample Data
-- ============================================


-- 1. Insert Financial Records

INSERT INTO public.finance_records
    (period, revenue, expenses, currency)
VALUES
    ('2026-Q1', 500000.00, 300000.00, 'USD'),
    ('2026-Q2', 550000.00, 320000.00, 'USD'),
    ('2026-Q3', 600000.00, 350000.00, 'USD'),
    ('2026-Q4', 550000.00, 350000.00, 'USD');


-- 2. Insert Business Metrics

INSERT INTO public.business_metrics
    (metric_name, metric_value, unit)
VALUES
    ('Total Employees', 10, 'employees'),
    ('Customer Satisfaction', 92.5, 'percent'),
    ('Customer Retention', 88.0, 'percent'),
    ('Active Projects', 25, 'projects');
