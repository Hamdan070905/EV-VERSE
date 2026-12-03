# EVVERSE: RELATIONAL DATABASE DESIGN SPECIFICATION
## SQLite Persistence Architecture & SQLAlchemy ORM Mapping

---

## 1. Schema Architecture & Entity Relationships

The EVVERSE database (`backend/data/evverse.db`) provides full persistent storage for simulation sessions, high-frequency telemetry samples, AI ground-truth predictions, optimizer recommendations, and diagnostic fault logs.

```mermaid
erDiagram
    SIMULATION_SESSIONS ||--o{ TELEMETRY_RECORDS : "records (10 Hz / 1 Hz batch)"
    SIMULATION_SESSIONS ||--o{ AI_PREDICTION_RECORDS : "logs"
    SIMULATION_SESSIONS ||--o{ OPTIMIZER_RECORDS : "evaluates"
    SIMULATION_SESSIONS ||--o{ DIAGNOSTIC_EVENTS : "records"

    SIMULATION_SESSIONS {
        int id PK "autoincrement"
        string session_uuid "UUIDv4 unique"
        datetime start_time "indexed"
        datetime end_time
        string status "RUNNING / STOPPED / COMPLETED"
        string driving_profile "CITY / HIGHWAY / UPHILL"
        string driver_style "ECO / NORMAL / SPORT"
        float total_duration_seconds
        float total_distance_km
        float starting_soc
        float ending_soc
        float starting_soh
        float ending_soh
        float average_speed_kmh
        float maximum_speed_kmh
        float total_energy_consumed_kwh
        float total_regenerated_energy_kwh
    }

    TELEMETRY_RECORDS {
        int id PK "autoincrement"
        int session_id FK "REFERENCES simulation_sessions(id) ON DELETE CASCADE"
        datetime timestamp "indexed"
        float speed
        float acceleration
        float road_slope
        float battery_soc
        float battery_voltage
        float battery_current
        float battery_power_kw
        float motor_power_kw
        float motor_torque
        float motor_rpm
        float battery_temperature
        float motor_temperature
        float distance_km
        float energy_consumed_kwh
        float regenerative_energy_kwh "monotonic cumulative"
    }

    AI_PREDICTION_RECORDS {
        int id PK "autoincrement"
        int session_id FK "REFERENCES simulation_sessions(id) ON DELETE SET NULL"
        datetime timestamp "indexed"
        string driving_profile
        string driver_style
        float road_slope
        float battery_soc
        float predicted_energy_consumption
        float estimated_range
        string prediction_source
    }

    OPTIMIZER_RECORDS {
        int id PK "autoincrement"
        int session_id FK "REFERENCES simulation_sessions(id) ON DELETE SET NULL"
        datetime timestamp "indexed"
        string driving_profile
        string baseline_driver_style
        string recommended_driver_style
        float energy_savings
        float improvement_percentage
        string safety_status
        string recommendation_reason
    }

    DIAGNOSTIC_EVENTS {
        int id PK "autoincrement"
        int session_id FK "REFERENCES simulation_sessions(id) ON DELETE CASCADE"
        datetime timestamp "indexed"
        string anomaly_type
        string severity "WARNING / CRITICAL"
        string description
        float probability
    }
```

---

## 2. Integrity Constraints & SQLite Foreign Keys

- **SQLite Pragmas:** SQLite defaults to disabling foreign key constraint checks. EVVERSE enforces foreign keys at connection initialization via SQLAlchemy event hooks:
  ```python
  @event.listens_for(engine, "connect")
  def set_sqlite_pragma(dbapi_connection, connection_record):
      cursor = dbapi_connection.cursor()
      cursor.execute("PRAGMA foreign_keys=ON")
      cursor.close()
  ```
- **Cascade Rules:**
  - `telemetry_records` and `diagnostic_events` specify `ON DELETE CASCADE`. Purging an invalid or obsolete simulation session immediately removes all child time-series records to eliminate orphaned data.
  - `ai_prediction_records` and `optimizer_records` specify `ON DELETE SET NULL`, preserving historical machine learning training/evaluation records for fleet benchmarking even if an experimental session is pruned.
- **Deduplication Strategy:**
  Diagnostic fault events are deduplicated within a 5-second sliding window per session to prevent flooding the database with identical fault logs during sustained critical events.
- **Monotonic Energy Meters:**
  `regenerative_energy_kwh` and `energy_consumed_kwh` are stored as strictly monotonic odometers, allowing exact differential energy calculation across arbitrary time intervals without discrete sampling loss.
