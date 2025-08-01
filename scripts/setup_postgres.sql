-- PostgreSQL Database Setup Script
-- Run this script as a PostgreSQL superuser (e.g., postgres user)
-- 
-- Usage:
-- sudo -u postgres psql -f scripts/setup_postgres.sql
--

-- Create database user
CREATE USER notes_user WITH PASSWORD 'notes_password';

-- Create database
CREATE DATABASE notes_app OWNER notes_user;

-- Grant all privileges on the database to the user
GRANT ALL PRIVILEGES ON DATABASE notes_app TO notes_user;

-- Connect to the new database and grant schema privileges
\c notes_app;
GRANT ALL ON SCHEMA public TO notes_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO notes_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO notes_user;

-- Set default privileges for future tables and sequences
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO notes_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO notes_user;

\echo 'PostgreSQL database setup complete!'
\echo 'Database: notes_app'
\echo 'User: notes_user'
\echo 'Password: notes_password'
\echo ''
\echo 'Connection URL: postgresql://notes_user:notes_password@localhost:5432/notes_app'