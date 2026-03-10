-- PostgreSQL Schema for EHR System
-- UUID Extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- ACCOUNTS APP - User Management
-- ============================================================================

-- Patient Profile Table
CREATE TABLE IF NOT EXISTS accounts_patientprofile (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id INTEGER NOT NULL UNIQUE,
    patient_id VARCHAR(20) NOT NULL UNIQUE,
    phone VARCHAR(20),
    dob DATE,
    blood_type VARCHAR(5),
    allergies TEXT,
    emergency_contact VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_patient_user FOREIGN KEY (user_id)
        REFERENCES auth_user(id) ON DELETE CASCADE
);

-- Create indexes on Patient Profile
CREATE INDEX idx_patient_patient_id ON accounts_patientprofile(patient_id);
CREATE INDEX idx_patient_user_id ON accounts_patientprofile(user_id);
CREATE INDEX idx_patient_is_active ON accounts_patientprofile(is_active);
CREATE INDEX idx_patient_created_at ON accounts_patientprofile(created_at);

-- Hospital Profile Table
CREATE TABLE IF NOT EXISTS accounts_hospitalprofile (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id INTEGER NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    city VARCHAR(100),
    state VARCHAR(100),
    postal_code VARCHAR(20),
    country VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(254),
    website VARCHAR(200),
    license_number VARCHAR(100) UNIQUE,
    total_beds INTEGER,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_hospital_user FOREIGN KEY (user_id)
        REFERENCES auth_user(id) ON DELETE CASCADE
);

-- Create indexes on Hospital Profile
CREATE INDEX idx_hospital_name ON accounts_hospitalprofile(name);
CREATE INDEX idx_hospital_city ON accounts_hospitalprofile(city);
CREATE INDEX idx_hospital_is_active ON accounts_hospitalprofile(is_active);
CREATE INDEX idx_hospital_license ON accounts_hospitalprofile(license_number);
CREATE INDEX idx_hospital_created_at ON accounts_hospitalprofile(created_at);

-- ============================================================================
-- HOSPITAL APP - Doctor Management
-- ============================================================================

-- Doctor Table
CREATE TABLE IF NOT EXISTS hospital_doctor (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    hospital_id UUID NOT NULL,
    name VARCHAR(255) NOT NULL,
    specialization VARCHAR(255),
    license_number VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    email VARCHAR(254),
    bio TEXT,
    years_experience INTEGER,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_doctor_hospital FOREIGN KEY (hospital_id)
        REFERENCES accounts_hospitalprofile(id) ON DELETE CASCADE
);

-- Create indexes on Doctor
CREATE INDEX idx_doctor_hospital_id ON hospital_doctor(hospital_id);
CREATE INDEX idx_doctor_name ON hospital_doctor(name);
CREATE INDEX idx_doctor_specialization ON hospital_doctor(specialization);
CREATE INDEX idx_doctor_license ON hospital_doctor(license_number);
CREATE INDEX idx_doctor_is_active ON hospital_doctor(is_active);
CREATE INDEX idx_doctor_hospital_active ON hospital_doctor(hospital_id, is_active);

-- Doctor Availability Table
CREATE TABLE IF NOT EXISTS hospital_doctoravailability (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    doctor_id UUID NOT NULL,
    day_of_week INTEGER NOT NULL,
    start_time TIME WITHOUT TIME ZONE NOT NULL,
    end_time TIME WITHOUT TIME ZONE NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_availability_doctor FOREIGN KEY (doctor_id)
        REFERENCES hospital_doctor(id) ON DELETE CASCADE,
    CONSTRAINT check_valid_day CHECK (day_of_week >= 0 AND day_of_week <= 6),
    CONSTRAINT check_time_order CHECK (start_time < end_time),
    CONSTRAINT unique_doctor_availability UNIQUE (doctor_id, day_of_week, start_time, end_time)
);

-- Create indexes on Doctor Availability
CREATE INDEX idx_availability_doctor_id ON hospital_doctoravailability(doctor_id);
CREATE INDEX idx_availability_day ON hospital_doctoravailability(day_of_week);
CREATE INDEX idx_availability_is_available ON hospital_doctoravailability(is_available);
CREATE INDEX idx_availability_doctor_day ON hospital_doctoravailability(doctor_id, day_of_week);

-- ============================================================================
-- RECORDS APP - Medical Records Management
-- ============================================================================

-- Record Table
CREATE TABLE IF NOT EXISTS records_record (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL,
    doctor_id UUID,
    hospital_id UUID,
    disease_name VARCHAR(255) NOT NULL,
    disease_description TEXT,
    diagnosis_date DATE NOT NULL,
    prescription TEXT,
    severity VARCHAR(20) DEFAULT 'medium',
    notes TEXT,
    is_confidential BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_record_patient FOREIGN KEY (patient_id)
        REFERENCES accounts_patientprofile(id) ON DELETE CASCADE,
    CONSTRAINT fk_record_doctor FOREIGN KEY (doctor_id)
        REFERENCES hospital_doctor(id) ON DELETE SET NULL,
    CONSTRAINT fk_record_hospital FOREIGN KEY (hospital_id)
        REFERENCES accounts_hospitalprofile(id) ON DELETE SET NULL,
    CONSTRAINT check_severity CHECK (severity IN ('low', 'medium', 'high', 'critical'))
);

-- Create indexes on Record
CREATE INDEX idx_record_patient_id ON records_record(patient_id);
CREATE INDEX idx_record_doctor_id ON records_record(doctor_id);
CREATE INDEX idx_record_hospital_id ON records_record(hospital_id);
CREATE INDEX idx_record_diagnosis_date ON records_record(diagnosis_date);
CREATE INDEX idx_record_severity ON records_record(severity);
CREATE INDEX idx_record_created_at ON records_record(created_at);
CREATE INDEX idx_record_patient_date ON records_record(patient_id, diagnosis_date);
CREATE INDEX idx_record_hospital_patient ON records_record(hospital_id, patient_id);

-- Report Table
CREATE TABLE IF NOT EXISTS records_report (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    record_id UUID NOT NULL,
    report_type VARCHAR(20) DEFAULT 'other',
    file VARCHAR(100) NOT NULL,
    title VARCHAR(255),
    description TEXT,
    is_verified BOOLEAN DEFAULT FALSE,
    verified_by VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_report_record FOREIGN KEY (record_id)
        REFERENCES records_record(id) ON DELETE CASCADE,
    CONSTRAINT check_report_type CHECK (report_type IN ('lab', 'imaging', 'pathology', 'pharmacy', 'other'))
);

-- Create indexes on Report
CREATE INDEX idx_report_record_id ON records_report(record_id);
CREATE INDEX idx_report_type ON records_report(report_type);
CREATE INDEX idx_report_is_verified ON records_report(is_verified);
CREATE INDEX idx_report_created_at ON records_report(created_at);

-- ============================================================================
-- AUDIT LOGGING AND TRIGGERS
-- ============================================================================

-- Audit Log Table
CREATE TABLE IF NOT EXISTS audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    table_name VARCHAR(255) NOT NULL,
    record_id UUID,
    action VARCHAR(10) NOT NULL, -- INSERT, UPDATE, DELETE
    old_values JSONB,
    new_values JSONB,
    changed_by VARCHAR(255),
    changed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45)
);

-- Create indexes on Audit Log
CREATE INDEX idx_audit_table_name ON audit_log(table_name);
CREATE INDEX idx_audit_record_id ON audit_log(record_id);
CREATE INDEX idx_audit_action ON audit_log(action);
CREATE INDEX idx_audit_changed_at ON audit_log(changed_at);

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- Patient Summary View
CREATE OR REPLACE VIEW patient_summary_view AS
SELECT
    pp.id as patient_uuid,
    pp.patient_id,
    au.username,
    au.first_name,
    au.last_name,
    au.email,
    pp.phone,
    pp.dob,
    pp.blood_type,
    pp.is_active,
    COUNT(DISTINCT r.id) as total_records,
    COUNT(DISTINCT CASE WHEN r.severity = 'critical' THEN r.id END) as critical_records,
    MAX(r.diagnosis_date) as last_diagnosis_date,
    pp.created_at,
    pp.updated_at
FROM accounts_patientprofile pp
LEFT JOIN auth_user au ON pp.user_id = au.id
LEFT JOIN records_record r ON pp.id = r.patient_id
GROUP BY pp.id, au.id;

-- Hospital Activity View
CREATE OR REPLACE VIEW hospital_activity_view AS
SELECT
    hp.id as hospital_uuid,
    hp.name,
    hp.city,
    COUNT(DISTINCT hd.id) as total_doctors,
    COUNT(DISTINCT r.id) as total_records,
    COUNT(DISTINCT r.patient_id) as unique_patients,
    COUNT(DISTINCT CASE WHEN r.diagnosis_date >= CURRENT_DATE - INTERVAL '30 days' THEN r.id END) as records_last_30_days,
    hp.is_active,
    hp.created_at,
    hp.updated_at
FROM accounts_hospitalprofile hp
LEFT JOIN hospital_doctor hd ON hp.id = hd.hospital_id AND hd.is_active = TRUE
LEFT JOIN records_record r ON hp.id = r.hospital_id
GROUP BY hp.id;

-- Record Summary View
CREATE OR REPLACE VIEW record_summary_view AS
SELECT
    r.id as record_uuid,
    pp.patient_id,
    au.first_name || ' ' || au.last_name as patient_name,
    hd.name as doctor_name,
    hd.specialization,
    hp.name as hospital_name,
    r.disease_name,
    r.diagnosis_date,
    r.severity,
    COUNT(rp.id) as attachment_count,
    r.created_at,
    r.updated_at
FROM records_record r
LEFT JOIN accounts_patientprofile pp ON r.patient_id = pp.id
LEFT JOIN auth_user au ON pp.user_id = au.id
LEFT JOIN hospital_doctor hd ON r.doctor_id = hd.id
LEFT JOIN accounts_hospitalprofile hp ON r.hospital_id = hp.id
LEFT JOIN records_report rp ON r.id = rp.record_id
GROUP BY r.id, pp.id, au.id, hd.id, hp.id;

-- ============================================================================
-- PERFORMANCE OPTIMIZATION - MATERIALIZED VIEW (optional)
-- ============================================================================

-- Materialized view for frequently accessed stats (refresh periodically)
CREATE MATERIALIZED VIEW IF NOT EXISTS hospital_stats_materialized AS
SELECT
    hp.id,
    hp.name,
    COUNT(DISTINCT hd.id) as active_doctors,
    COUNT(DISTINCT r.id) as total_records,
    COUNT(DISTINCT r.patient_id) as unique_patients,
    COALESCE(AVG(EXTRACT(YEAR FROM AGE(r.diagnosis_date))), 0) as avg_record_age_days
FROM accounts_hospitalprofile hp
LEFT JOIN hospital_doctor hd ON hp.id = hd.hospital_id AND hd.is_active = TRUE
LEFT JOIN records_record r ON hp.id = r.hospital_id
WHERE hp.is_active = TRUE
GROUP BY hp.id;

-- Create index on materialized view
CREATE UNIQUE INDEX idx_hospital_stats_materialized_id 
ON hospital_stats_materialized(id);

-- ============================================================================
-- STORED PROCEDURES AND FUNCTIONS
-- ============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for Patient Profile updated_at
CREATE TRIGGER update_patient_profile_updated_at
    BEFORE UPDATE ON accounts_patientprofile
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for Hospital Profile updated_at
CREATE TRIGGER update_hospital_profile_updated_at
    BEFORE UPDATE ON accounts_hospitalprofile
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for Doctor updated_at
CREATE TRIGGER update_doctor_updated_at
    BEFORE UPDATE ON hospital_doctor
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for DoctorAvailability updated_at
CREATE TRIGGER update_doctor_availability_updated_at
    BEFORE UPDATE ON hospital_doctoravailability
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for Record updated_at
CREATE TRIGGER update_record_updated_at
    BEFORE UPDATE ON records_record
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for Report updated_at
CREATE TRIGGER update_report_updated_at
    BEFORE UPDATE ON records_report
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Function to fetch patient records with pagination
CREATE OR REPLACE FUNCTION get_patient_records(
    p_patient_id UUID,
    p_limit INT DEFAULT 20,
    p_offset INT DEFAULT 0
)
RETURNS TABLE (
    record_id UUID,
    disease_name VARCHAR,
    diagnosis_date DATE,
    severity VARCHAR,
    doctor_name VARCHAR,
    hospital_name VARCHAR,
    created_at TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        r.id,
        r.disease_name,
        r.diagnosis_date,
        r.severity,
        hd.name,
        hp.name,
        r.created_at
    FROM records_record r
    LEFT JOIN hospital_doctor hd ON r.doctor_id = hd.id
    LEFT JOIN accounts_hospitalprofile hp ON r.hospital_id = hp.id
    WHERE r.patient_id = p_patient_id
    ORDER BY r.diagnosis_date DESC
    LIMIT p_limit OFFSET p_offset;
END;
$$ LANGUAGE plpgsql;

-- Function to get hospital statistics
CREATE OR REPLACE FUNCTION get_hospital_stats(p_hospital_id UUID)
RETURNS TABLE (
    total_doctors BIGINT,
    total_records BIGINT,
    unique_patients BIGINT,
    critical_records_count BIGINT,
    avg_records_per_doctor NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(DISTINCT hd.id),
        COUNT(DISTINCT r.id),
        COUNT(DISTINCT r.patient_id),
        COUNT(DISTINCT CASE WHEN r.severity = 'critical' THEN r.id END),
        CASE 
            WHEN COUNT(DISTINCT hd.id) > 0 
            THEN ROUND(COUNT(DISTINCT r.id)::NUMERIC / COUNT(DISTINCT hd.id), 2)
            ELSE 0
        END
    FROM accounts_hospitalprofile hp
    LEFT JOIN hospital_doctor hd ON hp.id = hd.hospital_id AND hd.is_active = TRUE
    LEFT JOIN records_record r ON hp.id = r.hospital_id
    WHERE hp.id = p_hospital_id;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- GRANTS AND SECURITY (adjust based on your user setup)
-- ============================================================================

-- Create application role with limited permissions (optional)
-- CREATE ROLE ehr_app WITH LOGIN PASSWORD 'secure_password';
-- GRANT CONNECT ON DATABASE ehr_system TO ehr_app;
-- GRANT USAGE ON SCHEMA public TO ehr_app;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ehr_app;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ehr_app;

-- ============================================================================
-- BACKUP AND MAINTENANCE RECOMMENDATIONS
-- ============================================================================

/*
1. Regular Backups:
   - pg_dump -U postgres -F custom -b -v -f "ehr_system_$(date +%Y%m%d).dump" ehr_system
   - Store dumps in secure, redundant location

2. VACUUM and ANALYZE (monthly or after bulk operations):
   - VACUUM ANALYZE;

3. Index Maintenance:
   - REINDEX INDEX index_name;

4. Materialized View Refresh:
   - REFRESH MATERIALIZED VIEW CONCURRENTLY hospital_stats_materialized;
   - Schedule via cron: 0 2 * * * psql -d ehr_system -c "REFRESH MATERIALIZED VIEW CONCURRENTLY hospital_stats_materialized;"

5. Query Performance Monitoring:
   - Enable query logging: log_min_duration_statement = 1000
   - Use EXPLAIN ANALYZE for slow queries

6. Connection Pool Tuning:
   - Monitor pg_stat_activity for connection usage
   - Adjust max_connections and shared_buffers in postgresql.conf

7. Transaction Log Archival:
   - Set up WAL archiving for point-in-time recovery
   - Use pg_basebackup for continuous replication
*/
    disease_name VARCHAR(255) NOT NULL,
    disease_description LONGTEXT,
    diagnosis_date DATE NOT NULL,
    prescription LONGTEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES accounts_patientprofile(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES hospital_doctor(id) ON DELETE SET NULL,
    FOREIGN KEY (hospital_id) REFERENCES accounts_hospitalprofile(id) ON DELETE SET NULL,
    INDEX (patient_id),
    INDEX (created_at)
);

CREATE TABLE records_report (
    id INT AUTO_INCREMENT PRIMARY KEY,
    record_id INT NOT NULL,
    file VARCHAR(255) NOT NULL,
    uploaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES records_record(id) ON DELETE CASCADE,
    INDEX (record_id)
);
