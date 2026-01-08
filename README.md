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
| DB Adapter | psycopg2-binary |
| Image Processing | Pillow (PIL) |
| Config | python-dotenv |

## Project Structure

```
F1/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── .env                    # Database configuration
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
- PostgreSQL server
- Git

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/F1.git
   cd F1
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   # or
   .venv\Scripts\activate     # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup PostgreSQL database**
   ```bash
   # Create database
   createdb f1_statistics

   # Import schema
   psql f1_statistics < database/schema.sql
   ```

5. **Import data**
   ```bash
   python scripts/import_data.py
   ```

6. **Configure environment**

   Create a `.env` file in the project root:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=f1_statistics
   DB_USER=your_username
   DB_PASSWORD=your_password
   ```

7. **Run the application**
   ```bash
   python main.py
   ```

## Database Schema

The database contains 20+ tables covering:

| Category | Tables |
|----------|--------|
| Core | `seasons`, `drivers`, `constructors`, `circuits`, `races` |
| Results | `results`, `qualifying`, `sprint_results`, `lap_times`, `pit_stops` |
| Standings | `driver_standings`, `constructor_standings`, `constructor_results` |
| Application | `app_users`, `saved_searches` |

## Screenshots

*Application features a dark theme with Formula 1 red accents (#e10600)*

## Dependencies

```
PyQt6>=6.4.0
psycopg2-binary>=2.9.0
beautifulsoup4>=4.12.0
python-dotenv>=1.0.0
Pillow>=10.0.0
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -m 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Acknowledgments

- Formula 1 for the sport and data
- [Ergast Developer API](http://ergast.com/mrd/) for historical F1 data
- PyQt6 community for the excellent GUI framework
