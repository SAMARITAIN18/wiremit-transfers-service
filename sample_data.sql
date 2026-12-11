INSERT INTO customers (id, full_name, email) VALUES
(1, 'Tariro Moyo', 'tariro@example.test'),
(2, 'Kudzai Ncube', 'kudzai@example.test'),
(3, 'Nyasha Dube', 'nyasha@example.test')
ON CONFLICT (id) DO NOTHING;

INSERT INTO recipients (id, customer_id, full_name, phone_number) VALUES
(1, 1, 'Rudo Moyo', '+263771000001'),
(2, 1, 'Tawanda Moyo', '+263771000002'),
(3, 2, 'Sihle Ncube', '+263772000001'),
(4, 3, 'Farai Dube', '+263773000001')
ON CONFLICT (id) DO NOTHING;

INSERT INTO transfers (id, customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
(1, 1, 1, 10.00, 2.00, 12.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '2 hours'),
(2, 1, 2, 50.00, 2.00, 52.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '5 days'),
(3, 1, 1, 100.00, 3.00, 103.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '30 minutes'),
(4, 2, 3, 250.00, 7.50, 257.50, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '3 days'),
(5, 2, 3, 66.67, 2.00, 68.67, 'CANCELLED', CURRENT_TIMESTAMP - INTERVAL '1 day'),
(6, 3, 4, 1000.00, 30.00, 1030.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '8 days'),
(7, 1, 2, 75.00, 2.25, 77.25, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '90 minutes'),
(8, 2, 3, 20.00, 2.00, 22.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '12 days'),
(9, 3, 4, 300.00, 9.00, 309.00, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '2 days'),
(10, 3, 4, 40.00, 2.00, 42.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '15 minutes')
ON CONFLICT (id) DO NOTHING;

-- Keep identity sequences correct after explicit sample IDs.
SELECT setval(pg_get_serial_sequence('customers', 'id'), GREATEST((SELECT COALESCE(MAX(id), 1) FROM customers), 1));
SELECT setval(pg_get_serial_sequence('recipients', 'id'), GREATEST((SELECT COALESCE(MAX(id), 1) FROM recipients), 1));
SELECT setval(pg_get_serial_sequence('transfers', 'id'), GREATEST((SELECT COALESCE(MAX(id), 1) FROM transfers), 1));
