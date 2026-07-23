import os
from urllib.parse import urlencode

import psycopg2
from api_request import fetch_data


WEATHER_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

LOCATIONS = (
    ("Casablanca", 33.5731, -7.5898),
    ("Rabat", 34.0209, -6.8416),
    ("Marrakech", 31.6295, -7.9811),
    ("Tangier", 35.7595, -5.8340),
    ("Agadir", 30.4278, -9.5981),
)

# Function to connect to the PostgreSQL database
def connect_to_db():
    print("Connecting to the PostgreSQL database...")
    try:
        # Establish a connection to the database using the provided credentials
        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "db"),
            port=int(os.getenv("POSTGRES_PORT", "5432")),
            dbname=os.getenv("POSTGRES_DB", "db"),
            user=os.getenv("POSTGRES_USER", "db_user"),
            password=os.getenv("POSTGRES_PASSWORD", "db_password"),
        )
        return conn
    except Exception as e:
        print(f"Error connecting to the database: {e}")
        raise

# Function to create the table if it doesn't exist
def create_table(conn):
    print("Creating table if it doesn't exist...")
    try:
        # Use a cursor to execute the SQL command to create the schema and table if they don't exist
        with conn.cursor() as cur:
            cur.execute("""
                CREATE SCHEMA IF NOT EXISTS dev;        
                    
                CREATE TABLE IF NOT EXISTS dev.raw_weather_data (
                    id SERIAL PRIMARY KEY,
                    city TEXT,
                    temperature FLOAT,
                    weather_description TEXT,
                    wind_speed FLOAT,
                    time TIMESTAMP,
                    inserted_at TIMESTAMP DEFAULT NOW(),
                    utc_offset TEXT
                );
            """)
            # Commit the transaction to save changes to the database
            conn.commit()
            # Print a success message if the table is created successfully
            print("Table created successfully")
    except Exception as e:
        print(f"Error creating table: {e}")
        raise

# Function to insert a record into the database
def insert_record(conn, data, city):
    print("Inserting weather data into the database...")
    try:
        weather = data["current"]
        weather_code = weather["weather_code"]
        utc_offset_hours = data.get("utc_offset_seconds", 0) / 3600

        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO dev.raw_weather_data
                    (city, temperature, weather_description, wind_speed, time, inserted_at, utc_offset)
                SELECT %s, %s, %s, %s, %s, NOW(), %s
                WHERE NOT EXISTS (
                    SELECT 1 FROM dev.raw_weather_data WHERE city = %s AND time = %s
                );
            """, (
                city,
                weather["temperature_2m"],
                WEATHER_DESCRIPTIONS.get(weather_code, f"WMO code {weather_code}"),
                weather["wind_speed_10m"],
                weather["time"],
                str(utc_offset_hours),
                city,
                weather["time"],
            ))
            # Commit the transaction to save changes to the database
            conn.commit()
            print(f"Weather data synchronized for {city}")
    except psycopg2.Error as e:
        print(f"Error inserting data into the database: {e}")
        raise

# Main function to orchestrate the database connection, table creation, data fetching and record insertion
def main():
    try:
        conn = connect_to_db()      # Connect to the database
        create_table(conn)          # Create the table if it doesn't exist
        for city, latitude, longitude in LOCATIONS:
            query = urlencode({
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,weather_code,wind_speed_10m",
                "timezone": "auto",
            })
            api_url = f"https://api.open-meteo.com/v1/forecast?{query}"
            data = fetch_data(api_url)
            insert_record(conn, data, city)
    except Exception as e:
        print(f"An error occurred during execution: {e}")
        raise
    finally:
        # Ensure that the database connection is closed after all operations are completed, even if an error occurs
        if 'conn' in locals():
            conn.close()
            print("Database connection closed.")


if __name__ == "__main__":
    main()
