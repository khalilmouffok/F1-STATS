#!/usr/bin/env python3
"""
Data import - F1 CSV to PostgreSQL
Images stored as BINARY (PNG format)
"""

import csv
import random
import sys
from io import BytesIO
from pathlib import Path

# Add parent dir for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import psycopg2
from PIL import Image


def get_connection():
    """DB connexion"""
    return psycopg2.connect(
            database="f1_statistics",
            user="l3info_66",
            host="localhost",
            password="L3INFO_66"
        )


def get_image_files(directory: Path) -> list:
    """Get images from dir"""
    if not directory.exists():
        return []
    extensions = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}
    return [f for f in directory.iterdir() if f.suffix.lower() in extensions]


def load_image_as_binary(image_path: Path) -> bytes:
    """Load image & convert to PNG"""
    try:
        # Open with PIL
        img = Image.open(image_path)

        # No ICC profile - avoid Qt warnings
        if img.mode in ('RGBA', 'LA', 'P'):
            new_img = Image.new('RGBA', img.size)
            new_img.paste(img)
        else:
            new_img = Image.new('RGB', img.size)
            new_img.paste(img.convert('RGB'))

        # Save as PNG
        output = BytesIO()
        new_img.save(output, format='PNG', icc_profile=None)
        return output.getvalue()
    except Exception as e:
        print(f"  Warning: Could not read/convert image {image_path}: {e}")
        return None


def find_matching_image(name: str, image_dir: Path, fallback_images: list) -> bytes:
    """
    Find image by name or random fallback
    """
    if not image_dir.exists():
        return None

    # Normalize name for match
    normalized_name = name.lower().replace(' ', '_').replace('-', '_')

    # Try exact match
    for ext in ['.png', '.jpg', '.jpeg', '.gif', '.webp']:
        image_path = image_dir / f"{normalized_name}{ext}"
        if image_path.exists():
            return load_image_as_binary(image_path)

    # Try partial
    for image_file in get_image_files(image_dir):
        if normalized_name in image_file.stem.lower():
            return load_image_as_binary(image_file)

    # Use random fallback
    if fallback_images:
        random_image = random.choice(fallback_images)
        return load_image_as_binary(random_image)

    return None


def import_csv(conn, table_name: str, csv_file: Path, column_mapping: dict):
    """
    Import CSV file to table
    """
    if not csv_file.exists():
        print(f"  Warning: {csv_file} not found, skipping...")
        return 0

    cursor = conn.cursor()
    count = 0

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        db_columns = list(column_mapping.values())
        placeholders = ', '.join(['%s'] * len(db_columns))
        col_names = ', '.join(db_columns)
        query = f"INSERT INTO {table_name} ({col_names}) VALUES ({placeholders})"

        for row in reader:
            values = []
            for csv_col in column_mapping.keys():
                val = row.get(csv_col, '')
                if val == '' or val == '\\N' or val == 'NULL':
                    values.append(None)
                else:
                    values.append(val)

            try:
                cursor.execute(query, values)
                count += 1
            except psycopg2.Error as e:
                print(f"  Error inserting row into {table_name}: {e}")
                conn.rollback()
                continue

    conn.commit()
    cursor.close()
    return count


def import_seasons(conn, csv_dir: Path):
    """Import seasons"""
    print("Importing seasons...")
    mapping = {'year': 'year', 'url': 'url'}
    count = import_csv(conn, 'seasons', csv_dir / 'seasons.csv', mapping)
    print(f"  Imported {count} seasons")


def import_status(conn, csv_dir: Path):
    """Import status data"""
    print("Importing status...")
    mapping = {'statusId': 'status_id', 'status': 'status'}
    count = import_csv(conn, 'status', csv_dir / 'status.csv', mapping)
    print(f"  Imported {count} status records")


def import_drivers(conn, csv_dir: Path, data_dir: Path):
    """Import drivers with photos"""
    print("Importing drivers...")

    csv_file = csv_dir / 'drivers.csv'
    if not csv_file.exists():
        print(f"  Warning: {csv_file} not found, skipping...")
        return

    # Image dir & fallback
    image_dir = data_dir / 'drivers'
    fallback_images = get_image_files(image_dir)

    cursor = conn.cursor()
    count = 0

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        query = """
            INSERT INTO drivers (driver_id, driver_ref, number, code, forename, surname, dob, nationality, photo)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for row in reader:
            # Get values from CSV
            driver_id = row.get('driverId')
            driver_ref = row.get('driverRef', '')
            number = row.get('number', '')
            code = row.get('code', '')
            forename = row.get('forename', '')
            surname = row.get('surname', '')
            dob = row.get('dob', '')
            nationality = row.get('nationality', '')

            # Handle empty values
            number = None if number in ('', '\\N', 'NULL') else number
            code = None if code in ('', '\\N', 'NULL') else code
            dob = None if dob in ('', '\\N', 'NULL') else dob

            # Match image or fallback
            photo = find_matching_image(driver_ref, image_dir, fallback_images)

            try:
                cursor.execute(query, (
                    driver_id, driver_ref, number, code, forename, surname, dob, nationality, photo
                ))
                count += 1
            except psycopg2.Error as e:
                print(f"  Error inserting driver {driver_ref}: {e}")
                conn.rollback()
                continue

    conn.commit()
    cursor.close()
    print(f"  Imported {count} drivers")


def import_constructors(conn, csv_dir: Path, data_dir: Path):
    """Import constructors with photos"""
    print("Importing constructors...")

    csv_file = csv_dir / 'constructors.csv'
    if not csv_file.exists():
        print(f"  Warning: {csv_file} not found, skipping...")
        return

    # Image dir & fallback
    image_dir = data_dir / 'constructors'
    fallback_images = get_image_files(image_dir)

    cursor = conn.cursor()
    count = 0

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        query = """
            INSERT INTO constructors (constructor_id, constructor_ref, name, nationality, photo)
            VALUES (%s, %s, %s, %s, %s)
        """

        for row in reader:
            # Get values
            constructor_id = row.get('constructorId')
            constructor_ref = row.get('constructorRef', '')
            name = row.get('name', '')
            nationality = row.get('nationality', '')

            # Match image or fallback
            photo = find_matching_image(constructor_ref, image_dir, fallback_images)

            try:
                cursor.execute(query, (
                    constructor_id, constructor_ref, name, nationality, photo
                ))
                count += 1
            except psycopg2.Error as e:
                print(f"  Error inserting constructor {constructor_ref}: {e}")
                conn.rollback()
                continue

    conn.commit()
    cursor.close()
    print(f"  Imported {count} constructors")


def import_circuits(conn, csv_dir: Path, data_dir: Path):
    """Import circuits with photos & tracks"""
    print("Importing circuits...")

    csv_file = csv_dir / 'circuits.csv'
    if not csv_file.exists():
        print(f"  Warning: {csv_file} not found, skipping...")
        return

    # Image dirs & fallbacks
    photo_dir = data_dir / 'circuits' / 'photos'
    track_dir = data_dir / 'circuits' / 'tracks'
    fallback_photos = get_image_files(photo_dir)
    fallback_tracks = get_image_files(track_dir)

    cursor = conn.cursor()
    count = 0

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        query = """
            INSERT INTO circuits (circuit_id, circuit_ref, name, location, country, lat, lng, alt, photo, track)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for row in reader:
            # Get values
            circuit_id = row.get('circuitId')
            circuit_ref = row.get('circuitRef', '')
            name = row.get('name', '')
            location = row.get('location', '')
            country = row.get('country', '')
            lat = row.get('lat', '')
            lng = row.get('lng', '')
            alt = row.get('alt', '')

            # Handle empty
            lat = None if lat in ('', '\\N', 'NULL') else lat
            lng = None if lng in ('', '\\N', 'NULL') else lng
            alt = None if alt in ('', '\\N', 'NULL') else alt

            # Normalize for match
            country_normalized = country.lower().replace(' ', '-').replace('_', '-')

            # Match photo or fallback
            photo = find_matching_image(country_normalized, photo_dir, fallback_photos)
            if photo is None:
                # Try circuit_ref
                photo = find_matching_image(circuit_ref, photo_dir, fallback_photos)

            # Match track or fallback
            track = find_matching_image(country_normalized, track_dir, fallback_tracks)
            if track is None:
                # Try circuit_ref
                track = find_matching_image(circuit_ref, track_dir, fallback_tracks)

            try:
                cursor.execute(query, (
                    circuit_id, circuit_ref, name, location, country, lat, lng, alt, photo, track
                ))
                count += 1
            except psycopg2.Error as e:
                print(f"  Error inserting circuit {circuit_ref}: {e}")
                conn.rollback()
                continue

    conn.commit()
    cursor.close()
    print(f"  Imported {count} circuits")


def import_races(conn, csv_dir: Path):
    """Import races"""
    print("Importing races...")

    csv_file = csv_dir / 'races.csv'
    if not csv_file.exists():
        print(f"  Warning: {csv_file} not found, skipping...")
        return

    cursor = conn.cursor()
    count = 0

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        query = """
            INSERT INTO races (race_id, year, round, circuit_id, name, date, time,
                              fp1_date, fp1_time, fp2_date, fp2_time, fp3_date, fp3_time,
                              quali_date, quali_time, sprint_date, sprint_time)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for row in reader:
            # Get values (skip url)
            values = [
                row.get('raceId'),
                row.get('year'),
                row.get('round'),
                row.get('circuitId'),
                row.get('name', ''),
                row.get('date', ''),
                row.get('time', ''),
                row.get('fp1_date', ''),
                row.get('fp1_time', ''),
                row.get('fp2_date', ''),
                row.get('fp2_time', ''),
                row.get('fp3_date', ''),
                row.get('fp3_time', ''),
                row.get('quali_date', ''),
                row.get('quali_time', ''),
                row.get('sprint_date', ''),
                row.get('sprint_time', '')
            ]

            # Handle empty
            values = [None if v in ('', '\\N', 'NULL') else v for v in values]

            try:
                cursor.execute(query, values)
                count += 1
            except psycopg2.Error as e:
                print(f"  Error inserting race: {e}")
                conn.rollback()
                continue

    conn.commit()
    cursor.close()
    print(f"  Imported {count} races")


def import_results(conn, csv_dir: Path):
    """Import results"""
    print("Importing results...")
    mapping = {
        'resultId': 'result_id',
        'raceId': 'race_id',
        'driverId': 'driver_id',
        'constructorId': 'constructor_id',
        'number': 'number',
        'grid': 'grid',
        'position': 'position',
        'positionText': 'position_text',
        'positionOrder': 'position_order',
        'points': 'points',
        'laps': 'laps',
        'time': 'time',
        'milliseconds': 'milliseconds',
        'fastestLap': 'fastest_lap',
        'rank': 'rank',
        'fastestLapTime': 'fastest_lap_time',
        'fastestLapSpeed': 'fastest_lap_speed',
        'statusId': 'status_id'
    }
    count = import_csv(conn, 'results', csv_dir / 'results.csv', mapping)
    print(f"  Imported {count} results")


def import_qualifying(conn, csv_dir: Path):
    """Import qualifying"""
    print("Importing qualifying...")
    mapping = {
        'qualifyId': 'qualify_id',
        'raceId': 'race_id',
        'driverId': 'driver_id',
        'constructorId': 'constructor_id',
        'number': 'number',
        'position': 'position',
        'q1': 'q1',
        'q2': 'q2',
        'q3': 'q3'
    }
    count = import_csv(conn, 'qualifying', csv_dir / 'qualifying.csv', mapping)
    print(f"  Imported {count} qualifying records")


def import_sprint_results(conn, csv_dir: Path):
    """Import sprint results"""
    print("Importing sprint results...")
    mapping = {
        'resultId': 'sprint_result_id',
        'raceId': 'race_id',
        'driverId': 'driver_id',
        'constructorId': 'constructor_id',
        'number': 'number',
        'grid': 'grid',
        'position': 'position',
        'positionText': 'position_text',
        'positionOrder': 'position_order',
        'points': 'points',
        'laps': 'laps',
        'time': 'time',
        'milliseconds': 'milliseconds',
        'fastestLap': 'fastest_lap',
        'fastestLapTime': 'fastest_lap_time',
        'statusId': 'status_id'
    }
    count = import_csv(conn, 'sprint_results', csv_dir / 'sprint_results.csv', mapping)
    print(f"  Imported {count} sprint results")


def import_driver_standings(conn, csv_dir: Path):
    """Import driver standings"""
    print("Importing driver standings...")
    mapping = {
        'driverStandingsId': 'driver_standings_id',
        'raceId': 'race_id',
        'driverId': 'driver_id',
        'points': 'points',
        'position': 'position',
        'positionText': 'position_text',
        'wins': 'wins'
    }
    count = import_csv(conn, 'driver_standings', csv_dir / 'driver_standings.csv', mapping)
    print(f"  Imported {count} driver standings records")


def import_constructor_standings(conn, csv_dir: Path):
    """Import constructor standings"""
    print("Importing constructor standings...")
    mapping = {
        'constructorStandingsId': 'constructor_standings_id',
        'raceId': 'race_id',
        'constructorId': 'constructor_id',
        'points': 'points',
        'position': 'position',
        'positionText': 'position_text',
        'wins': 'wins'
    }
    count = import_csv(conn, 'constructor_standings', csv_dir / 'constructor_standings.csv', mapping)
    print(f"  Imported {count} constructor standings records")


def import_constructor_results(conn, csv_dir: Path):
    """Import constructor results"""
    print("Importing constructor results...")
    mapping = {
        'constructorResultsId': 'constructor_results_id',
        'raceId': 'race_id',
        'constructorId': 'constructor_id',
        'points': 'points',
        'status': 'status'
    }
    count = import_csv(conn, 'constructor_results', csv_dir / 'constructor_results.csv', mapping)
    print(f"  Imported {count} constructor results")


def import_lap_times(conn, csv_dir: Path):
    """Import lap times"""
    print("Importing lap times (this may take a while)...")
    mapping = {
        'raceId': 'race_id',
        'driverId': 'driver_id',
        'lap': 'lap',
        'position': 'position',
        'time': 'time',
        'milliseconds': 'milliseconds'
    }
    count = import_csv(conn, 'lap_times', csv_dir / 'lap_times.csv', mapping)
    print(f"  Imported {count} lap times")


def import_pit_stops(conn, csv_dir: Path):
    """Import pit stops"""
    print("Importing pit stops...")
    mapping = {
        'raceId': 'race_id',
        'driverId': 'driver_id',
        'stop': 'stop',
        'lap': 'lap',
        'time': 'time',
        'duration': 'duration',
        'milliseconds': 'milliseconds'
    }
    count = import_csv(conn, 'pit_stops', csv_dir / 'pit_stops.csv', mapping)
    print(f"  Imported {count} pit stops")


def create_schema(conn):
    """Create DB schema"""
    print("Creating database schema...")
    schema_file = Path(__file__).parent.parent / 'database' / 'schema.sql'

    with open(schema_file, 'r') as f:
        schema_sql = f.read()

    cursor = conn.cursor()
    cursor.execute(schema_sql)
    conn.commit()
    cursor.close()
    print("  Schema created successfully")


def main():
    """Run import"""
    data_dir = Path(__file__).parent.parent / 'data'
    csv_dir = data_dir / 'csv'

    if not csv_dir.exists():
        print(f"Error: CSV directory not found at {csv_dir}")
        print("Please download the F1 dataset from Kaggle and extract it to:")
        print(f"  {csv_dir}")
        sys.exit(1)

    print("=" * 60)
    print("F1 Statistics Data Import")
    print("=" * 60)
    print(f"CSV Directory: {csv_dir}")
    print(f"Data Directory: {data_dir}")
    print(f"Database: f1_statistics")
    print("=" * 60)

    # Check for image directories
    drivers_img = data_dir / 'drivers'
    constructors_img = data_dir / 'constructors'
    circuits_photos = data_dir / 'circuits' / 'photos'
    circuits_tracks = data_dir / 'circuits' / 'tracks'

    print("\nImage directories status:")
    print(f"  Drivers: {drivers_img.exists()} ({len(get_image_files(drivers_img))} images)")
    print(f"  Constructors: {constructors_img.exists()} ({len(get_image_files(constructors_img))} images)")
    print(f"  Circuits (photos): {circuits_photos.exists()} ({len(get_image_files(circuits_photos))} images)")
    print(f"  Circuits (tracks): {circuits_tracks.exists()} ({len(get_image_files(circuits_tracks))} images)")
    print("=" * 60)

    try:
        conn = get_connection()
        print("Connected to database successfully")
    except psycopg2.Error as e:
        print(f"Error connecting to database: {e}")
        print("\nMake sure to:")
        print("1. Create the database: createdb f1_statistics")
        print("2. Configure .env file with correct credentials")
        sys.exit(1)

    try:
        # Create schema
        create_schema(conn)

        # Import data in dependency order
        import_seasons(conn, csv_dir)
        import_status(conn, csv_dir)
        import_drivers(conn, csv_dir, data_dir)
        import_constructors(conn, csv_dir, data_dir)
        import_circuits(conn, csv_dir, data_dir)
        import_races(conn, csv_dir)
        import_results(conn, csv_dir)
        import_qualifying(conn, csv_dir)
        import_sprint_results(conn, csv_dir)
        import_driver_standings(conn, csv_dir)
        import_constructor_standings(conn, csv_dir)
        import_constructor_results(conn, csv_dir)
        import_lap_times(conn, csv_dir)
        import_pit_stops(conn, csv_dir)

        print("=" * 60)
        print("Data import completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"Error during import: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == '__main__':
    main()
