-- =========================================================
-- SCRIPT INICIALIZADOR DE BASE DE DATOS PARA EL PROYECTO CONCESIONARIO
-- Descripción:
--   Este script elimina la base de datos si ya existe,
--   la vuelve a crear desde cero y define la tabla 'coches'.
-- =========================================================

-- 1️⃣ Borrar la base de datos si ya existe
DROP DATABASE IF EXISTS concesionario_db;

-- 2️⃣ Crear una nueva base de datos
CREATE DATABASE concesionario_db CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;

-- 3️⃣ Seleccionar la base de datos recién creada
USE concesionario_db;

-- 4️⃣ Crear tabla 'coches'
CREATE TABLE coches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    marca VARCHAR(100) NOT NULL,
    modelo VARCHAR(100) NOT NULL,
    anio INT NOT NULL,
    precio DECIMAL(10, 2) NOT NULL,
    combustible ENUM('Gasolina', 'Diesel', 'Eléctrico', 'Híbrido') DEFAULT 'Gasolina',
    estado VARCHAR(50) DEFAULT 'Disponible'
);

-- 5️⃣ Insertar algunos registros de ejemplo
INSERT INTO coches (marca, modelo, anio, precio, combustible, estado) VALUES
('Toyota', 'Corolla', 2023, 25500.00, 'Híbrido', 'Disponible'),
('Tesla', 'Model 3', 2024, 42000.00, 'Eléctrico', 'Disponible'),
('Volkswagen', 'Golf', 2021, 19800.00, 'Gasolina', 'Vendido'),
('Hyundai', 'Tucson', 2022, 31000.00, 'Diesel', 'Disponible'),
('Ford', 'Mustang', 1967, 75000.00, 'Gasolina', 'Reservado');

-- 6️⃣ Confirmar
SELECT * FROM coches;