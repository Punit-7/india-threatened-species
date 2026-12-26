-- A login the Streamlit app uses. It can only read the marts schema.
-- Run: psql -v pw='a-strong-password' -f sql/create_app_reader.sql
select format('create role app_reader login password %L', :'pw')
where not exists (select from pg_roles where rolname = 'app_reader')
\gexec
-- Rerun-safe: also sets login and the password if the role already existed.
select format('alter role app_reader login password %L', :'pw')
\gexec
create schema if not exists marts;
grant usage on schema marts to app_reader;