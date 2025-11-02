CREATE DATABASE healthcare_db;
USE healthcare_db;
CREATE TABLE patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL
);

CREATE TABLE doctors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL
);

CREATE TABLE appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT,
    doctor_id INT,
    date DATE,
    status VARCHAR(20) DEFAULT 'Pending',
    report_summary TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

CREATE TABLE prescriptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    appointment_id INT,
    medicine_name VARCHAR(100),
    breakfast_before_after VARCHAR(10),
    lunch_before_after VARCHAR(10),
    dinner_before_after VARCHAR(10),
    FOREIGN KEY (appointment_id) REFERENCES appointments(id)
);
select * from patients;
select * from doctors;
DELETE FROM prescriptions WHERE appointment_id IN (SELECT id FROM appointments);
DELETE FROM appointments;
select * from appointments;
Select * from prescriptions;




