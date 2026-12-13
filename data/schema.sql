CREATE TABLE IF NOT EXISTS "user" (
  id CHAR(32) PRIMARY KEY, email VARCHAR(255) NOT NULL UNIQUE, name VARCHAR(100) NOT NULL,
  password_hash VARCHAR(255), cv_path VARCHAR(500), created_at TIMESTAMP NOT NULL
);
CREATE TABLE IF NOT EXISTS offer (
  id CHAR(32) PRIMARY KEY, source VARCHAR(50) NOT NULL, source_id VARCHAR(255) NOT NULL,
  origin_url TEXT NOT NULL, title VARCHAR(255), company_name VARCHAR(255), description TEXT,
  search_text TEXT NOT NULL, education_level VARCHAR(100), city VARCHAR(150), postal_code VARCHAR(10),
  latitude DECIMAL(9,6), longitude DECIMAL(9,6),
  contract_type VARCHAR(20) CHECK (contract_type IN ('stage','alternance','autre')),
  duration_months INTEGER, salary_monthly_min DECIMAL(10,2), salary_monthly_max DECIMAL(10,2),
  published_at TIMESTAMP, expires_at TIMESTAMP,
  status VARCHAR(10) NOT NULL CHECK (status IN ('active','expired')),
  imported_at TIMESTAMP NOT NULL, last_seen_at TIMESTAMP NOT NULL, is_complete BOOLEAN NOT NULL,
  duplicate_of_id CHAR(32) REFERENCES offer(id),
  UNIQUE (source, source_id)
);
CREATE TABLE IF NOT EXISTS offer_tracking (
  id CHAR(32) PRIMARY KEY, user_id CHAR(32) NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
  offer_id CHAR(32) NOT NULL REFERENCES offer(id),
  status VARCHAR(30) NOT NULL CHECK (status IN ('saved','applied','interview_scheduled','accepted','rejected')),
  updated_at TIMESTAMP NOT NULL, notes TEXT, UNIQUE (user_id, offer_id)
);
CREATE TABLE IF NOT EXISTS ingestion_run (
  id CHAR(32) PRIMARY KEY, source VARCHAR(50) NOT NULL, started_at TIMESTAMP NOT NULL,
  finished_at TIMESTAMP, status VARCHAR(10) NOT NULL, nb_new INTEGER NOT NULL DEFAULT 0,
  nb_updated INTEGER NOT NULL DEFAULT 0, nb_expired INTEGER NOT NULL DEFAULT 0,
  nb_rejected INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS alert (
  id CHAR(32) PRIMARY KEY, user_id CHAR(32) NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
  name VARCHAR(150) NOT NULL, is_active BOOLEAN NOT NULL, frequency VARCHAR(10) NOT NULL,
  channel VARCHAR(10) NOT NULL, last_run_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS criterion (
  id CHAR(32) PRIMARY KEY, alert_id CHAR(32) NOT NULL REFERENCES alert(id) ON DELETE CASCADE,
  keyword VARCHAR(255), contract_type VARCHAR(20), duration_min_months INTEGER,
  duration_max_months INTEGER, center_lat DECIMAL(9,6), center_lon DECIMAL(9,6),
  radius_km DECIMAL(8,2), salary_min DECIMAL(10,2)
);
CREATE TABLE IF NOT EXISTS notification (
  id CHAR(32) PRIMARY KEY, user_id CHAR(32) NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
  alert_id CHAR(32) NOT NULL REFERENCES alert(id) ON DELETE CASCADE,
  offer_id CHAR(32) NOT NULL REFERENCES offer(id), created_at TIMESTAMP NOT NULL,
  read_at TIMESTAMP, UNIQUE (alert_id, offer_id)
);
