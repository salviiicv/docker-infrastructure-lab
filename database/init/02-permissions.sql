\set app_password `cat /run/secrets/postgres_app_password`
\getenv db_name POSTGRES_DB

CREATE ROLE inventory_app WITH
	LOGIN
	PASSWORD :'app_password'
	NOSUPERUSER
	NOCREATEDB
	NOCREATEROLE
	NOREPLICATION;

REVOKE ALL ON DATABASE :"db_name" FROM PUBLIC;

GRANT CONNECT ON DATABASE :"db_name" TO inventory_app;

GRANT USAGE ON SCHEMA public TO inventory_app;

GRANT SELECT, INSERT, UPDATE, DELETE
	ON TABLE public.devices TO inventory_app;

GRANT USAGE
	ON SEQUENCE public.devices_id_seq TO inventory_app;

\unset app_password
