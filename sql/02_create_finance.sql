
-- ============================================
-- Enterprise AI Super Agent
-- Finance Database Schema
-- ============================================


-- 1. Finance Records Table

CREATE TABLE IF NOT EXISTS public.finance_records (

    record_id SERIAL PRIMARY KEY,

    period VARCHAR(50) NOT NULL,

    revenue NUMERIC(15, 2) NOT NULL,

    expenses NUMERIC(15, 2) NOT NULL,

    currency VARCHAR(10) NOT NULL DEFAULT 'USD',

    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT valid_financial_values
        CHECK (revenue >= 0 AND expenses >= 0)

);


-- 2. Business Metrics Table

CREATE TABLE IF NOT EXISTS public.business_metrics (

    metric_id SERIAL PRIMARY KEY,

    metric_name VARCHAR(100) NOT NULL,

    metric_value NUMERIC(15, 2) NOT NULL,

    unit VARCHAR(30),

    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);
