INSERT INTO public.devices
	(hostname, ip_address, device_type, operating_system, location, status)
VALUES
    ('srv-01', '192.0.2.10', 'server', 'Debian 13', 'Server Room', 'active'),
    ('srv-02', '192.0.2.11', 'server', 'Ubuntu 24.04', 'Server Room', 'active'),
    ('ws-01', '192.0.2.20', 'workstation', 'Windows 11', 'Office A', 'active'),
    ('sw-01', '192.0.2.30', 'switch', 'Network OS', 'Network Room', 'maintenance'),
    ('fw-01', '192.0.2.40', 'firewall', 'Linux', 'Server Room', 'inactive');
