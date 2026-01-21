-- Seneshal Bot Database Initialization
-- This file is executed on first PostgreSQL startup

-- Leads table - stores all lead submissions
CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    username VARCHAR(255),
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    wedding_date VARCHAR(100),
    comment TEXT,
    role VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index for querying by user
CREATE INDEX IF NOT EXISTS idx_leads_user_id ON leads(user_id);

-- Index for querying by creation date
CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads(created_at);

-- Anti-spam tracking table
CREATE TABLE IF NOT EXISTS user_submissions (
    user_id BIGINT PRIMARY KEY,
    last_submission_at TIMESTAMP WITH TIME ZONE NOT NULL
);

-- Grant permissions (if using separate app user)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO seneshal;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO seneshal;

