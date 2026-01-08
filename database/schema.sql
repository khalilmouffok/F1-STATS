-- F1 Statistics Database Schema
-- PostgreSQL schema for Formula 1 race data

-- Drop existing tables if they exist (in reverse dependency order)
DROP TABLE IF EXISTS saved_searches CASCADE;
DROP TABLE IF EXISTS app_users CASCADE;
DROP TABLE IF EXISTS sprint_results CASCADE;
DROP TABLE IF EXISTS pit_stops CASCADE;
DROP TABLE IF EXISTS lap_times CASCADE;
DROP TABLE IF EXISTS qualifying CASCADE;
DROP TABLE IF EXISTS results CASCADE;
DROP TABLE IF EXISTS driver_standings CASCADE;
DROP TABLE IF EXISTS constructor_standings CASCADE;
DROP TABLE IF EXISTS constructor_results CASCADE;
DROP TABLE IF EXISTS races CASCADE;
DROP TABLE IF EXISTS circuits CASCADE;
DROP TABLE IF EXISTS constructors CASCADE;
DROP TABLE IF EXISTS drivers CASCADE;
DROP TABLE IF EXISTS status CASCADE;
DROP TABLE IF EXISTS seasons CASCADE;

-- ==================== CORE TABLES ====================

-- Seasons table
CREATE TABLE seasons (
    year INTEGER PRIMARY KEY,
    url VARCHAR(255)
);

-- Status table (race finish status)
CREATE TABLE status (
    status_id SERIAL PRIMARY KEY,
    status VARCHAR(255) NOT NULL
);

-- Drivers table
CREATE TABLE drivers (
    driver_id SERIAL PRIMARY KEY,
    driver_ref VARCHAR(255) NOT NULL UNIQUE,
    number INTEGER,
    code VARCHAR(3),
    forename VARCHAR(255) NOT NULL,
    surname VARCHAR(255) NOT NULL,
    dob DATE,
    nationality VARCHAR(255),
    photo BYTEA
);

-- Constructors (Teams) table
CREATE TABLE constructors (
    constructor_id SERIAL PRIMARY KEY,
    constructor_ref VARCHAR(255) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    nationality VARCHAR(255),
    photo BYTEA
);

-- Circuits table
CREATE TABLE circuits (
    circuit_id SERIAL PRIMARY KEY,
    circuit_ref VARCHAR(255) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    country VARCHAR(255),
    lat DECIMAL(10, 6),
    lng DECIMAL(10, 6),
    alt INTEGER,
    photo BYTEA,
    track BYTEA
);

-- Races table
CREATE TABLE races (
    race_id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL REFERENCES seasons(year),
    round INTEGER NOT NULL,
    circuit_id INTEGER NOT NULL REFERENCES circuits(circuit_id),
    name VARCHAR(255) NOT NULL,
    date DATE,
    time TIME,
    fp1_date DATE,
    fp1_time TIME,
    fp2_date DATE,
    fp2_time TIME,
    fp3_date DATE,
    fp3_time TIME,
    quali_date DATE,
    quali_time TIME,
    sprint_date DATE,
    sprint_time TIME,
    UNIQUE(year, round)
);

-- ==================== RESULTS TABLES ====================

-- Race results table
CREATE TABLE results (
    result_id SERIAL PRIMARY KEY,
    race_id INTEGER NOT NULL REFERENCES races(race_id),
    driver_id INTEGER NOT NULL REFERENCES drivers(driver_id),
    constructor_id INTEGER NOT NULL REFERENCES constructors(constructor_id),
    number INTEGER,
    grid INTEGER,
    position INTEGER,
    position_text VARCHAR(255),
    position_order INTEGER NOT NULL,
    points DECIMAL(5, 2) DEFAULT 0,
    laps INTEGER,
    time VARCHAR(255),
    milliseconds INTEGER,
    fastest_lap INTEGER,
    rank INTEGER,
    fastest_lap_time VARCHAR(255),
    fastest_lap_speed DECIMAL(10, 3),
    status_id INTEGER NOT NULL REFERENCES status(status_id)
);

-- Qualifying results table
CREATE TABLE qualifying (
    qualify_id SERIAL PRIMARY KEY,
    race_id INTEGER NOT NULL REFERENCES races(race_id),
    driver_id INTEGER NOT NULL REFERENCES drivers(driver_id),
    constructor_id INTEGER NOT NULL REFERENCES constructors(constructor_id),
    number INTEGER,
    position INTEGER,
    q1 VARCHAR(255),
    q2 VARCHAR(255),
    q3 VARCHAR(255)
);

-- Sprint results table
CREATE TABLE sprint_results (
    sprint_result_id SERIAL PRIMARY KEY,
    race_id INTEGER NOT NULL REFERENCES races(race_id),
    driver_id INTEGER NOT NULL REFERENCES drivers(driver_id),
    constructor_id INTEGER NOT NULL REFERENCES constructors(constructor_id),
    number INTEGER,
    grid INTEGER,
    position INTEGER,
    position_text VARCHAR(255),
    position_order INTEGER NOT NULL,
    points DECIMAL(5, 2) DEFAULT 0,
    laps INTEGER,
    time VARCHAR(255),
    milliseconds INTEGER,
    fastest_lap INTEGER,
    fastest_lap_time VARCHAR(255),
    status_id INTEGER NOT NULL REFERENCES status(status_id)
);

-- ==================== STANDINGS TABLES ====================

-- Driver standings table
CREATE TABLE driver_standings (
    driver_standings_id SERIAL PRIMARY KEY,
    race_id INTEGER NOT NULL REFERENCES races(race_id),
    driver_id INTEGER NOT NULL REFERENCES drivers(driver_id),
    points DECIMAL(7, 2) DEFAULT 0,
    position INTEGER,
    position_text VARCHAR(255),
    wins INTEGER DEFAULT 0
);

-- Constructor standings table
CREATE TABLE constructor_standings (
    constructor_standings_id SERIAL PRIMARY KEY,
    race_id INTEGER NOT NULL REFERENCES races(race_id),
    constructor_id INTEGER NOT NULL REFERENCES constructors(constructor_id),
    points DECIMAL(7, 2) DEFAULT 0,
    position INTEGER,
    position_text VARCHAR(255),
    wins INTEGER DEFAULT 0
);

-- Constructor results table (points per race)
CREATE TABLE constructor_results (
    constructor_results_id SERIAL PRIMARY KEY,
    race_id INTEGER NOT NULL REFERENCES races(race_id),
    constructor_id INTEGER NOT NULL REFERENCES constructors(constructor_id),
    points DECIMAL(5, 2) DEFAULT 0,
    status VARCHAR(255)
);

-- ==================== DETAILED DATA TABLES ====================

-- Lap times table
CREATE TABLE lap_times (
    race_id INTEGER NOT NULL REFERENCES races(race_id),
    driver_id INTEGER NOT NULL REFERENCES drivers(driver_id),
    lap INTEGER NOT NULL,
    position INTEGER,
    time VARCHAR(255),
    milliseconds INTEGER,
    PRIMARY KEY (race_id, driver_id, lap)
);

-- Pit stops table
CREATE TABLE pit_stops (
    race_id INTEGER NOT NULL REFERENCES races(race_id),
    driver_id INTEGER NOT NULL REFERENCES drivers(driver_id),
    stop INTEGER NOT NULL,
    lap INTEGER NOT NULL,
    time TIME,
    duration VARCHAR(255),
    milliseconds INTEGER,
    PRIMARY KEY (race_id, driver_id, stop)
);

-- ==================== APPLICATION TABLES ====================

-- Application users table (for login/authentication)
CREATE TABLE app_users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Saved searches table
CREATE TABLE saved_searches (
    search_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES app_users(user_id) ON DELETE CASCADE,
    search_name VARCHAR(255) NOT NULL,
    search_type VARCHAR(50) NOT NULL,  -- 'driver', 'race', 'constructor', 'season'
    search_params TEXT NOT NULL,  -- JSON string of search parameters
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==================== COMMENTS ====================

COMMENT ON TABLE seasons IS 'Formula 1 seasons from 1950 to present';
COMMENT ON TABLE drivers IS 'All F1 drivers who have participated in races';
COMMENT ON TABLE constructors IS 'F1 teams/constructors';
COMMENT ON TABLE circuits IS 'Race circuits/tracks';
COMMENT ON TABLE races IS 'Individual race events';
COMMENT ON TABLE results IS 'Race finish results for each driver';
COMMENT ON TABLE qualifying IS 'Qualifying session results';
COMMENT ON TABLE driver_standings IS 'Championship standings after each race';
COMMENT ON TABLE constructor_standings IS 'Constructor championship standings after each race';
COMMENT ON TABLE lap_times IS 'Individual lap times during races';
COMMENT ON TABLE pit_stops IS 'Pit stop data during races';
COMMENT ON TABLE app_users IS 'Application user accounts';
COMMENT ON TABLE saved_searches IS 'User saved search queries';
