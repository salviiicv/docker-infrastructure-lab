CREATE TABLE public.devices (
	id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	hostname VARCHAR(63) NOT NULL UNIQUE,
	ip_address INET NOT NULL,
	device_type VARCHAR(30) NOT NULL,
	operating_system VARCHAR(100) NOT NULL,
	location VARCHAR(100) NOT NULL,
	status VARCHAR(20) NOT NULL DEFAULT 'active',
	created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

	CONSTRAINT valid_status
		CHECK (status IN ('active', 'inactive', 'maintenance'))
);
