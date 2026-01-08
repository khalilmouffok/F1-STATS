# F1 Stats - Formula 1 Statistics Application

A comprehensive desktop application for exploring Formula 1 statistics and race data from 1950 to present. Built with PyQt6 and PostgreSQL.


## Features

### 🏠 Dashboard
- Current season statistics and progress
- Championship leaders (drivers & constructors)
- All-time records and circuit statistics

### 🏎️ Drivers
- Browse all F1 drivers with photos
- Search by name, filter by nationality and team
- Detailed driver profiles with career statistics
- Race-by-race results and championship history

### 🏁 Constructors
- Complete list of F1 teams/constructors
- Team statistics and championship history
- Season-by-season performance and driver rosters

### 🏆 Races
- Browse all races with search and filters
- Race results, qualifying times, and grid positions
- Lap times and pit stop strategies
- Sprint race results (modern era)

### 🛤️ Circuits
- All F1 circuits with geographic data
- Track layout diagrams and venue photos
- Circuit records (most wins, poles)
- Complete race history per circuit

### 📅 Seasons
- Browse all F1 seasons (1950-present)
- Championship standings (drivers & constructors)
- Complete race schedules

### 👤 User System
- User registration and authentication
- Save and manage search queries
- Guest access option

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | PyQt6 (Dark Theme) |
| Backend | Python 3.12 |
| Database | PostgreSQL |


## Project Structure

```
F1/
├── main.py                 # Application entry point
├── database/
│   ├── connection.py       # PostgreSQL connection wrapper
│   ├── queries.py          # QueryManager (80+ SQL queries)
│   └── schema.sql          # Database schema definition
├── gui/
│   ├── main_window.py      # Main window with navigation
│   ├── styles.py           # Global CSS styling
│   └── views/              # View components
│       ├── home.py
│       ├── drivers.py
│       ├── driver_detail.py
│       ├── constructors.py
│       ├── constructor_details.py
│       ├── races.py
│       ├── race_detail.py
│       ├── circuits.py
│       ├── circuit_detail.py
│       ├── seasons.py
│       └── login.py
├── scripts/
│   └── import_data.py      # CSV to PostgreSQL importer
└── data/
    ├── csv/                # Source data files
    ├── drivers/            # Driver photos
    ├── constructors/       # Team logos
    └── circuits/           # Circuit images
```

## Installation

### Prerequisites

- Python 3.12+
- PostgreSQL server (Institut Galilée)
- Git

### Setup

1. **Clone the repository**
   ```bash
   git clone https://gitlab.sorbonne-paris-nord.fr/12306654/f1-stats.git
   cd F1
   ```



2. **Run the application**
   ```bash
   python ./all-classes.py
   ```

## Database Schema

The database contains 16+ tables covering:

| Category | Tables |
|----------|--------|
| Core | `seasons`, `drivers`, `constructors`, `circuits`, `races` |
| Results | `results`, `qualifying`, `sprint_results`, `lap_times`, `pit_stops` |
| Standings | `driver_standings`, `constructor_standings`, `constructor_results` |
| Application | `app_users`, `saved_searches` |



## Dependencies

```
PyQt6>=6.4.0
psycopg2-binary>=2.9.0
```





## Acknowledgments

- Formula 1 for the sport and data
- kaggle database: https://www.kaggle.com/datasets/jtrotman/formula-1-race-data
- track images: https://en.wikipedia.org/wiki/List_of_Formula_One_circuits
- drivers, constructors, circuits images: https://www.formula1.com/
- PyQt6 community for the excellent GUI framework
