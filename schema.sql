-- ========================================================
-- Pharmacy Management System - Complete Database Script
-- Database: MySQL / MariaDB / ANSI SQL
-- Unified single-tab schema & data dump script
-- ========================================================

-- 1. Database Creation & Context Switch
CREATE DATABASE IF NOT EXISTS pharmacy_db;
USE pharmacy_db;

-- 2. Schema Reset (Drop views & tables if re-initialising)
DROP VIEW IF EXISTS vw_inventory_overview;
DROP VIEW IF EXISTS vw_low_stock_alerts;
DROP VIEW IF EXISTS vw_category_analytics;
DROP VIEW IF EXISTS vw_expiring_medicines;
DROP TABLE IF EXISTS medicines;

-- 3. Create Medicines Table Schema
CREATE TABLE medicines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    generic_name VARCHAR(150),
    category VARCHAR(100) NOT NULL,
    batch_number VARCHAR(50) NOT NULL UNIQUE,
    quantity INT NOT NULL DEFAULT 0,
    price DECIMAL(10, 2) NOT NULL,
    expiry_date DATE NOT NULL,
    supplier VARCHAR(150),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_batch (batch_number),
    INDEX idx_expiry (expiry_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Seed Complete Live Inventory Data (23 Active Records)
INSERT INTO medicines (id, name, generic_name, category, batch_number, quantity, price, expiry_date, supplier) VALUES
    (9, 'Amoxicillin 500mg', 'Amoxicillin Trihydrate', 'Antibiotics', 'AMX-2024-001', 496020, 85.00, '2026-11-30', 'Pfizer Healthcare'),
    (10, 'Paracetamol 650mg', 'Acetaminophen', 'Analgesics', 'PCM-2024-042', 250, 32.50, '2027-04-15', 'GlaxoSmithKline'),
    (11, 'Metformin 850mg', 'Metformin Hydrochloride', 'Antidiabetic', 'MTF-2024-108', 85, 45.00, '2026-08-20', 'Novartis Pharma'),
    (12, 'Atorvastatin 20mg', 'Atorvastatin Calcium', 'Cardiovascular', 'ATV-2024-019', 15, 140.00, '2025-12-10', 'Sun Pharma'),
    (13, 'Cetirizine 10mg', 'Cetirizine Dihydrochloride', 'Antihistamine', 'CTZ-2024-088', 300, 28.00, '2027-09-01', 'Cipla Ltd'),
    (14, 'Omeprazole 20mg', 'Omeprazole', 'Gastrointestinal', 'OMP-2024-055', 8, 65.00, '2025-06-30', 'AstraZeneca'),
    (15, 'Azithromycin 500mg', 'Azithromycin Dihydrate', 'Antibiotics', 'AZM-2025-102', 95, 115.00, '2027-01-15', 'Lupin Ltd'),
    (16, 'Ibuprofen 400mg', 'Ibuprofen', 'Analgesics', 'IBU-2024-311', 180, 22.00, '2026-10-10', 'Abbott India'),
    (17, 'Pantoprazole 40mg', 'Pantoprazole Sodium', 'Gastrointestinal', 'PAN-2025-044', 140, 78.50, '2027-03-22', 'Alkem Laboratories'),
    (18, 'Telmisartan 40mg', 'Telmisartan', 'Cardiovascular', 'TLM-2024-819', 12, 92.00, '2026-07-18', 'Torrent Pharma'),
    (19, 'Glimepiride 2mg', 'Glimepiride', 'Antidiabetic', 'GLM-2025-007', 60, 54.00, '2027-05-30', 'Zydus Lifesciences'),
    (20, 'Montelukast 10mg', 'Montelukast Sodium', 'Antihistamine', 'MLK-2024-633', 110, 135.00, '2026-12-05', 'Mankind Pharma'),
    (21, 'Amlodipine 5mg', 'Amlodipine Besylate', 'Cardiovascular', 'AML-2025-204', 200, 38.00, '2027-08-14', 'Dr. Reddy''s Labs'),
    (22, 'Ciprofloxacin 500mg', 'Ciprofloxacin Hydrochloride', 'Antibiotics', 'CPR-2024-512', 5, 72.00, '2025-11-20', 'Ranbaxy Ltd'),
    (23, 'Vitamin D3 60K', 'Cholecalciferol', 'Vitamins & Minerals', 'VTD-2025-901', 160, 110.00, '2027-11-11', 'Cadila Healthcare'),
    (24, 'Losartan 50mg', 'Losartan Potassium', 'Cardiovascular', 'LST-2024-118', 75, 68.00, '2026-09-09', 'Sun Pharma'),
    (25, 'Doxycycline 100mg', 'Doxycycline Hyclate', 'Antibiotics', 'DOX-2025-305', 90, 82.00, '2027-02-28', 'Intas Pharmaceuticals'),
    (26, 'Levocetirizine 5mg', 'Levocetirizine Dihydrochloride', 'Antihistamine', 'LCT-2024-772', 14, 42.00, '2026-05-19', 'Glenmark Pharma'),
    (27, 'Ranitidine 150mg', 'Ranitidine Hydrochloride', 'Gastrointestinal', 'RNT-2024-401', 0, 18.00, '2025-04-10', 'JB Chemicals'),
    (28, 'Multivitamin Capsules', 'Essential Minerals & B-Complex', 'Vitamins & Minerals', 'MVT-2025-610', 220, 150.00, '2028-01-01', 'Himalaya Wellness'),
    (29, 'Clopidogrel 75mg', 'Clopidogrel Bisulfate', 'Cardiovascular', 'CPG-2024-888', 60, 125.00, '2026-10-31', 'Sanofi India'),
    (30, 'Budesonide Inhaler', 'Budesonide 200mcg', 'Antihistamine', 'BDS-2025-412', 146, 310.00, '2027-06-15', 'Cipla Ltd'),
    (31, 'h1', '2kl2', 'Cardiovascular', 'a23wez', 4430, 333.00, '2028-07-31', 'ee');

-- 5. Analytical Views for Reporting & Dashboards

-- View 1: Low Stock Alerts (Stock <= 15)
CREATE VIEW vw_low_stock_alerts AS
SELECT id, name, category, batch_number, quantity, supplier
FROM medicines
WHERE quantity <= 15;

-- View 2: KPI Summary
CREATE VIEW vw_inventory_overview AS
SELECT 
    COUNT(*) AS total_medicines,
    SUM(quantity) AS total_units_in_stock,
    ROUND(SUM(quantity * price), 2) AS total_inventory_value,
    SUM(CASE WHEN quantity <= 15 THEN 1 ELSE 0 END) AS low_stock_items_count
FROM medicines;

-- View 3: Category Distribution
CREATE VIEW vw_category_analytics AS
SELECT 
    category,
    COUNT(*) AS total_medicines,
    SUM(quantity) AS total_units,
    ROUND(SUM(quantity * price), 2) AS category_value
FROM medicines
GROUP BY category;

-- View 4: Expiring Medicines (Within 90 Days)
CREATE VIEW vw_expiring_medicines AS
SELECT id, name, batch_number, expiry_date, quantity, supplier
FROM medicines
WHERE expiry_date <= DATE_ADD(CURRENT_DATE, INTERVAL 90 DAY)
ORDER BY expiry_date ASC;


-- 6. Stored Procedures for Stock Operations

DELIMITER //

CREATE PROCEDURE sp_dispense_medicine(
    IN p_med_id INT,
    IN p_qty INT,
    OUT p_status_message VARCHAR(255)
)
BEGIN
    DECLARE current_stock INT;
    SELECT quantity INTO current_stock FROM medicines WHERE id = p_med_id;
    
    IF current_stock IS NULL THEN
        SET p_status_message = 'ERROR: Medicine record not found.';
    ELSEIF current_stock < p_qty THEN
        SET p_status_message = CONCAT('ERROR: Insufficient inventory. Stock available: ', current_stock);
    ELSE
        UPDATE medicines SET quantity = quantity - p_qty WHERE id = p_med_id;
        SET p_status_message = 'SUCCESS: Inventory dispensed successfully.';
    END IF;
END //

CREATE PROCEDURE sp_restock_medicine(
    IN p_med_id INT,
    IN p_qty INT
)
BEGIN
    UPDATE medicines SET quantity = quantity + p_qty WHERE id = p_med_id;
END //

DELIMITER ;
