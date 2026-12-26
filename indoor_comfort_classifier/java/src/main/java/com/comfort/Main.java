package com.comfort;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.Statement;
import java.time.OffsetDateTime;
import java.util.Scanner;

public class Main {
    // Run this program from the java folder. The database is shared with Python.
    private static final String DB_URL = "jdbc:sqlite:../data/comfort.db";

    private static String classify(double t, double h, double co2, double aqi) {
        boolean comfortable = t >= 20 && t <= 26 && h >= 30 && h <= 60
                && co2 <= 1000 && aqi <= 50;
        boolean withinWideLimits = t >= 18 && t <= 29 && h >= 25 && h <= 70
                && co2 <= 1500 && aqi <= 100;
        if (comfortable) return "Comfortable";
        if (withinWideLimits) return "Slightly Uncomfortable";
        return "Uncomfortable";
    }

    private static void validate(double t, double h, double co2, double aqi) {
        if (t < -10 || t > 60) throw new IllegalArgumentException("Temperature must be -10 to 60 °C.");
        if (h < 0 || h > 100) throw new IllegalArgumentException("Humidity must be 0 to 100%.");
        if (co2 < 0 || co2 > 10000) throw new IllegalArgumentException("CO2 must be 0 to 10000 ppm.");
        if (aqi < 0 || aqi > 500) throw new IllegalArgumentException("AQI must be 0 to 500.");
    }

    private static void createTable() throws Exception {
        try (Connection con = DriverManager.getConnection(DB_URL);
             Statement st = con.createStatement()) {
            st.execute("""
                CREATE TABLE IF NOT EXISTS readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    recorded_at TEXT NOT NULL,
                    temperature REAL NOT NULL,
                    humidity REAL NOT NULL,
                    co2 REAL NOT NULL,
                    aqi REAL NOT NULL,
                    source TEXT NOT NULL CHECK(source IN ('MANUAL','SIMULATED')),
                    comfort_label TEXT NOT NULL
                )
            """);
        }
    }

    public static void main(String[] args) {
        try (Scanner sc = new Scanner(System.in)) {
            createTable();
            System.out.println("=== Indoor Comfort Classifier (Java + JDBC + SQLite) ===");
            System.out.print("Temperature (°C): ");
            double t = Double.parseDouble(sc.nextLine().trim());
            System.out.print("Relative humidity (%): ");
            double h = Double.parseDouble(sc.nextLine().trim());
            System.out.print("CO2 (ppm): ");
            double co2 = Double.parseDouble(sc.nextLine().trim());
            System.out.print("AQI (0-500): ");
            double aqi = Double.parseDouble(sc.nextLine().trim());
            System.out.print("Source (MANUAL or SIMULATED): ");
            String source = sc.nextLine().trim().toUpperCase();

            validate(t, h, co2, aqi);
            if (!source.equals("MANUAL") && !source.equals("SIMULATED")) {
                throw new IllegalArgumentException("Source must be MANUAL or SIMULATED.");
            }

            String label = classify(t, h, co2, aqi);
            String sql = """
                INSERT INTO readings
                (recorded_at, temperature, humidity, co2, aqi, source, comfort_label)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """;
            try (Connection con = DriverManager.getConnection(DB_URL);
                 PreparedStatement ps = con.prepareStatement(sql)) {
                ps.setString(1, OffsetDateTime.now().toString());
                ps.setDouble(2, t);
                ps.setDouble(3, h);
                ps.setDouble(4, co2);
                ps.setDouble(5, aqi);
                ps.setString(6, source);
                ps.setString(7, label);
                ps.executeUpdate();
            }
            System.out.println("\nReading saved successfully!");
            System.out.println("Room classification: " + label);
            System.out.println("Open the Python dashboard to view this record.");
        } catch (Exception e) {
            System.err.println("Could not save reading: " + e.getMessage());
            System.err.println("Check that you entered valid numbers and ran the program from the java folder.");
        }
    }
}
