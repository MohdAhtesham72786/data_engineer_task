-- Simple validation queries
SELECT COUNT(*) AS properties_count FROM properties;
SELECT COUNT(*) AS valuations_count FROM valuations;
SELECT COUNT(*) AS hoas_count FROM hoas;
SELECT COUNT(*) AS rehabs_count FROM rehabs;

-- Find valuations with missing property FK
SELECT v.id FROM valuations v LEFT JOIN properties p ON v.property_id = p.id WHERE p.id IS NULL LIMIT 10;

-- Sample join
SELECT p.id,p.city,p.state,v.list_price FROM properties p JOIN valuations v ON v.property_id=p.id LIMIT 10;
