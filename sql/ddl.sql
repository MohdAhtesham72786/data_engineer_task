-- Normalized schema DDL for Data Engineering Assessment
-- Creates tables: markets, sources, reviewers, properties, valuations, hoas, rehabs
SET FOREIGN_KEY_CHECKS=0;
DROP TABLE IF EXISTS rehabs;
DROP TABLE IF EXISTS hoas;
DROP TABLE IF EXISTS valuations;
DROP TABLE IF EXISTS properties;
DROP TABLE IF EXISTS reviewers;
DROP TABLE IF EXISTS sources;
DROP TABLE IF EXISTS markets;
SET FOREIGN_KEY_CHECKS=1;

CREATE TABLE markets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(128) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sources (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(128) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE reviewers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE properties (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_title TEXT,
  address TEXT,
  street_address VARCHAR(255),
  city VARCHAR(128),
  state VARCHAR(8),
  zip VARCHAR(32),
  reviewed_status VARCHAR(64),
  most_recent_status VARCHAR(64),
  market_id INT,
  source_id INT,
  occupancy VARCHAR(64),
  flood VARCHAR(128),
  property_type VARCHAR(128),
  highway VARCHAR(64),
  train VARCHAR(64),
  tax_rate DECIMAL(6,3),
  sqft_basement INT,
  htw VARCHAR(16),
  pool VARCHAR(16),
  commercial VARCHAR(16),
  water VARCHAR(64),
  sewage VARCHAR(64),
  year_built INT,
  sqft_mu INT,
  sqft_total INT,
  parking VARCHAR(128),
  bed INT,
  bath INT,
  basement_yes_no VARCHAR(16),
  layout VARCHAR(128),
  net_yield DECIMAL(8,4),
  irr DECIMAL(8,4),
  rent_restricted BOOLEAN,
  neighborhood_rating INT,
  latitude DECIMAL(10,7),
  longitude DECIMAL(11,7),
  subdivision VARCHAR(255),
  taxes DECIMAL(12,2),
  selling_reason VARCHAR(255),
  seller_retained_broker VARCHAR(255),
  final_reviewer_id INT,
  school_average DECIMAL(5,2),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (market_id) REFERENCES markets(id) ON DELETE SET NULL,
  FOREIGN KEY (source_id) REFERENCES sources(id) ON DELETE SET NULL,
  FOREIGN KEY (final_reviewer_id) REFERENCES reviewers(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE valuations (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_id BIGINT NOT NULL,
  list_price DECIMAL(14,2),
  zestimate DECIMAL(14,2),
  previous_rent DECIMAL(12,2),
  expected_rent DECIMAL(12,2),
  rent_zestimate DECIMAL(12,2),
  low_fmr DECIMAL(12,2),
  high_fmr DECIMAL(12,2),
  arv DECIMAL(14,2),
  redfin_value DECIMAL(14,2),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE hoas (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_id BIGINT NOT NULL,
  hoa_amount DECIMAL(12,2),
  hoa_flag VARCHAR(16),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE rehabs (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_id BIGINT NOT NULL,
  underwriting_rehab DECIMAL(14,2),
  rehab_calculation DECIMAL(14,2),
  paint VARCHAR(16),
  flooring_flag VARCHAR(16),
  foundation_flag VARCHAR(16),
  roof_flag VARCHAR(16),
  hvac_flag VARCHAR(16),
  kitchen_flag VARCHAR(16),
  bathroom_flag VARCHAR(16),
  appliances_flag VARCHAR(16),
  windows_flag VARCHAR(16),
  landscaping_flag VARCHAR(16),
  trashout_flag VARCHAR(16),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- End of DDL
