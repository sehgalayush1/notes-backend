-- Setup script for PostgreSQL test database
-- Run this script to create the test database and user

-- Create test database user (if not exists)
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'notes_user') THEN

      CREATE ROLE notes_user LOGIN PASSWORD 'notes_password';
   END IF;
END
$do$;

-- Create test database (if not exists)
SELECT 'CREATE DATABASE notes_test OWNER notes_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'notes_test')\gexec

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE notes_test TO notes_user;

-- Connect to test database and grant schema privileges
\c notes_test
GRANT ALL ON SCHEMA public TO notes_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO notes_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO notes_user;