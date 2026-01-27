


CREATE DATABASE HotelPMS_DB;
GO

USE HotelPMS_DB;
GO


CREATE TABLE TiposHabitacion (
    TipoHabitacionID INT IDENTITY(1,1) PRIMARY KEY,
    NombreTipo NVARCHAR(50) NOT NULL UNIQUE,
    Descripcion NVARCHAR(255),
    PrecioBase DECIMAL(10, 2) NOT NULL,
    CapacidadMaxima INT NOT NULL,
    Amenidades NVARCHAR(500),
    FechaCreacion DATETIME2 DEFAULT SYSUTCDATETIME(),
    Activo BIT DEFAULT 1,
    CONSTRAINT CHK_PrecioBase_Positivo CHECK (PrecioBase >= 0), --El precio base debe ser mayor o igual a 0
    CONSTRAINT CHK_Capacidad_Positiva CHECK (CapacidadMaxima > 0) --La capacidad maxima debe ser mayor a 0
);
GO


CREATE TABLE Habitaciones (
    HabitacionID INT IDENTITY(1,1) PRIMARY KEY,
    NumeroHabitacion NVARCHAR(10) NOT NULL UNIQUE,
    TipoHabitacionID INT NOT NULL,
    Piso INT NOT NULL,
    Vista NVARCHAR(50),
    Estado NVARCHAR(20) DEFAULT 'Disponible',
    Notas NVARCHAR(255),
    FechaCreacion DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT FK_Habitaciones_TiposHabitacion 
        FOREIGN KEY (TipoHabitacionID) REFERENCES TiposHabitacion(TipoHabitacionID)
        ON DELETE NO ACTION ON UPDATE CASCADE,
    CONSTRAINT CHK_Estado_Valido CHECK (Estado IN ('Disponible', 'Ocupada', 'Mantenimiento', 'Limpieza')), 
    CONSTRAINT CHK_Piso_Valido CHECK (Piso > 0 AND Piso <= 50)
);
GO

CREATE TABLE Huespedes (
    HuespedID INT IDENTITY(1,1) PRIMARY KEY,
    Nombre NVARCHAR(100) NOT NULL,
    Apellido NVARCHAR(100) NOT NULL,
    Email NVARCHAR(150) NOT NULL UNIQUE,
    Telefono NVARCHAR(20),
    DocumentoIdentidad NVARCHAR(50) NOT NULL,
    TipoDocumento NVARCHAR(30) DEFAULT 'Cédula',
    Direccion NVARCHAR(200),
    Ciudad NVARCHAR(100),
    Pais NVARCHAR(100) DEFAULT 'República Dominicana',
    FechaNacimiento DATE,
    Notas NVARCHAR(500),
    FechaRegistro DATETIME2 DEFAULT SYSUTCDATETIME(),
    Activo BIT DEFAULT 1,
    CONSTRAINT CHK_TipoDocumento_Valido CHECK (TipoDocumento IN ('Cédula', 'Pasaporte', 'Licencia', 'Otro'))
);
GO

CREATE TABLE TarifasEstacionales (
    TarifaID INT IDENTITY(1,1) PRIMARY KEY,
    NombreTemporada NVARCHAR(50) NOT NULL,
    FechaInicio DATE NOT NULL,
    FechaFin DATE NOT NULL,
    Multiplicador DECIMAL(3, 2) NOT NULL DEFAULT 1.00,
    TipoHabitacionID INT NULL, --Si es Null, se aplicaría a todos los tipos.
    Descripcion NVARCHAR(255),
    Activo BIT DEFAULT 1,
    CONSTRAINT FK_Tarifas_TiposHabitacion 
        FOREIGN KEY (TipoHabitacionID) REFERENCES TiposHabitacion(TipoHabitacionID)
        ON DELETE SET NULL,
    CONSTRAINT CHK_Fechas_Temporada CHECK (FechaFin >= FechaInicio),
    CONSTRAINT CHK_Multiplicador_Valido CHECK (Multiplicador >= 0.5 AND Multiplicador <= 3.0)
);
GO

CREATE TABLE Reservaciones (
    ReservacionID INT IDENTITY(1,1) PRIMARY KEY,
    HuespedID INT NOT NULL,
    HabitacionID INT NOT NULL,
    FechaCheckIn DATE NOT NULL,
    FechaCheckOut DATE NOT NULL,
    NumeroAdultos INT NOT NULL DEFAULT 1,
    NumeroNinos INT DEFAULT 0,
    CostoHabitacion DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    CostoServicios DECIMAL(12, 2) DEFAULT 0.00,
    Impuestos DECIMAL(12, 2) DEFAULT 0.00,
    Total DECIMAL(12, 2) DEFAULT 0.00,
    Estado NVARCHAR(20) NOT NULL DEFAULT 'Confirmada',
    MetodoPago NVARCHAR(50),
    Notas NVARCHAR(500),
    FechaCreacion DATETIME2 DEFAULT SYSUTCDATETIME(),
    FechaModificacion DATETIME2,
    CONSTRAINT FK_Reservaciones_Huespedes 
        FOREIGN KEY (HuespedID) REFERENCES Huespedes(HuespedID)
        ON DELETE NO ACTION,
    CONSTRAINT FK_Reservaciones_Habitaciones 
        FOREIGN KEY (HabitacionID) REFERENCES Habitaciones(HabitacionID)
        ON DELETE NO ACTION,
    CONSTRAINT CHK_CheckOut_Mayor_CheckIn CHECK (FechaCheckOut > FechaCheckIn),
    CONSTRAINT CHK_Estado_Reservacion CHECK (Estado IN ('Pendiente', 'Confirmada', 'CheckIn', 'CheckOut', 'Cancelada', 'NoShow')),
    CONSTRAINT CHK_NumeroAdultos_Positivo CHECK (NumeroAdultos > 0),
    CONSTRAINT CHK_NumeroNinos_NoNegativo CHECK (NumeroNinos >= 0)
);
GO

CREATE TABLE Servicios (
    ServicioID INT IDENTITY(1,1) PRIMARY KEY,
    NombreServicio NVARCHAR(100) NOT NULL,
    Descripcion NVARCHAR(255),
    PrecioUnitario DECIMAL(10, 2) NOT NULL,
    Categoria NVARCHAR(50) NOT NULL,
    Disponible BIT DEFAULT 1,
    FechaCreacion DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT CHK_PrecioServicio_Positivo CHECK (PrecioUnitario >= 0),
    CONSTRAINT CHK_Categoria_Valida CHECK (Categoria IN ('Alimentos', 'Bebidas', 'Spa', 'Lavandería', 'Transporte', 'Tours', 'Otros'))
);
GO

CREATE TABLE ServiciosReservacion (  --MM
    ServicioReservacionID INT IDENTITY(1,1) PRIMARY KEY,
    ReservacionID INT NOT NULL,
    ServicioID INT NOT NULL,
    Cantidad INT NOT NULL DEFAULT 1,
    PrecioUnitario DECIMAL(10, 2) NOT NULL,
    Subtotal DECIMAL(12, 2) NOT NULL,
    FechaConsumo DATETIME2 DEFAULT SYSUTCDATETIME(),
    Notas NVARCHAR(255),
    CONSTRAINT FK_ServReserv_Reservaciones 
        FOREIGN KEY (ReservacionID) REFERENCES Reservaciones(ReservacionID)
        ON DELETE CASCADE,
    CONSTRAINT FK_ServReserv_Servicios 
        FOREIGN KEY (ServicioID) REFERENCES Servicios(ServicioID)
        ON DELETE NO ACTION,
    CONSTRAINT CHK_Cantidad_Positiva CHECK (Cantidad > 0)
);
GO

--Indices para reservaciones

CREATE NONCLUSTERED INDEX IX_Reservaciones_Fechas 
    ON Reservaciones(FechaCheckIn, FechaCheckOut) 
    INCLUDE (HabitacionID, Estado);

CREATE NONCLUSTERED INDEX IX_Reservaciones_Estado 
    ON Reservaciones(Estado) 
    INCLUDE (HuespedID, HabitacionID);

CREATE NONCLUSTERED INDEX IX_Reservaciones_Huesped 
    ON Reservaciones(HuespedID);

-- Indices para huéspedes
CREATE NONCLUSTERED INDEX IX_Huespedes_Email 
    ON Huespedes(Email);

CREATE NONCLUSTERED INDEX IX_Huespedes_Documento 
    ON Huespedes(DocumentoIdentidad);

CREATE NONCLUSTERED INDEX IX_Huespedes_NombreCompleto 
    ON Huespedes(Apellido, Nombre);

-- Indices para habitaciones
CREATE NONCLUSTERED INDEX IX_Habitaciones_Estado 
    ON Habitaciones(Estado) 
    INCLUDE (TipoHabitacionID);

CREATE NONCLUSTERED INDEX IX_Habitaciones_Tipo 
    ON Habitaciones(TipoHabitacionID);

-- Indices para tarifas estacionales
CREATE NONCLUSTERED INDEX IX_Tarifas_Fechas 
    ON TarifasEstacionales(FechaInicio, FechaFin) 
    INCLUDE (Multiplicador, TipoHabitacionID);

-- Indices para servicios de reservación
CREATE NONCLUSTERED INDEX IX_ServReserv_Reservacion 
    ON ServiciosReservacion(ReservacionID);

CREATE NONCLUSTERED INDEX IX_ServReserv_Fecha 
    ON ServiciosReservacion(FechaConsumo);

GO

-- Datos

INSERT INTO TiposHabitacion (NombreTipo, Descripcion, PrecioBase, CapacidadMaxima, Amenidades) VALUES
('Individual', 'Habitación confortable para una persona con cama individual', 75.00, 1, 'WiFi, TV, Aire Acondicionado, Baño Privado'),
('Doble Estándar', 'Habitación con dos camas individuales o una cama doble', 120.00, 2, 'WiFi, TV 42", Aire Acondicionado, Minibar, Baño Privado'),
('Doble Superior', 'Habitación amplia con cama king size y área de trabajo', 150.00, 2, 'WiFi, TV 50", Aire Acondicionado, Minibar, Escritorio, Baño con Tina'),
('Triple', 'Habitación familiar con tres camas individuales', 180.00, 3, 'WiFi, TV 42", Aire Acondicionado, Minibar, Baño Privado'),
('Cuádruple', 'Habitación familiar amplia con dos camas dobles', 220.00, 4, 'WiFi, TV 50", Aire Acondicionado, Minibar, Sala de Estar'),
('Junior Suite', 'Suite con sala de estar separada y cama king size', 280.00, 2, 'WiFi, TV 55", Aire Acondicionado, Minibar Premium, Jacuzzi, Balcón'),
('Suite Ejecutiva', 'Suite de lujo con oficina y sala de reuniones', 350.00, 2, 'WiFi Alta Velocidad, TV 60", Climatización, Bar Completo, Jacuzzi, Terraza'),
('Suite Presidencial', 'La mejor suite del hotel con todas las comodidades', 500.00, 4, 'WiFi Premium, TV 75", Climatización, Bar Premium, Jacuzzi, Terraza Privada, Mayordomo'),
('Habitación Accesible', 'Habitación adaptada para personas con movilidad reducida', 130.00, 2, 'WiFi, TV, Aire Acondicionado, Baño Adaptado, Barras de Apoyo'),
('Suite Familiar', 'Suite grande ideal para familias con niños', 320.00, 6, 'WiFi, 2 TV, Aire Acondicionado, Cocina, 2 Baños, Área de Juegos'),
('Penthouse', 'Ático de lujo con vista panorámica de la ciudad', 750.00, 4, 'WiFi Premium, Smart TV 85", Climatización Central, Chef Privado, Piscina Privada'),
('Cabana', 'Cabaña independiente junto a la piscina', 200.00, 2, 'WiFi, TV, Aire Acondicionado, Acceso Directo Piscina, Terraza'),
('Villa', 'Villa privada con jardín y piscina propia', 600.00, 6, 'WiFi Premium, Múltiples TV, Climatización, Cocina Completa, Piscina Privada, Jardín'),
('Loft', 'Habitación estilo loft con diseño moderno', 175.00, 2, 'WiFi, Smart TV, Aire Acondicionado, Kitchenette, Diseño Industrial'),
('Suite Luna de Miel', 'Suite romántica con decoración especial', 400.00, 2, 'WiFi, TV 55", Climatización, Jacuzzi Corazón, Pétalos, Champagne, Balcón Privado');
GO


INSERT INTO Habitaciones (NumeroHabitacion, TipoHabitacionID, Piso, Vista, Estado, Notas) VALUES
('101', 1, 1, 'Interior', 'Disponible', 'Cerca de recepción'),
('102', 1, 1, 'Interior', 'Disponible', NULL),
('103', 2, 1, 'Piscina', 'Disponible', 'Vista parcial a la piscina'),
('104', 2, 1, 'Piscina', 'Ocupada', NULL),
('201', 3, 2, 'Ciudad', 'Disponible', 'Renovada en 2025'),
('202', 3, 2, 'Ciudad', 'Disponible', NULL),
('203', 4, 2, 'Jardín', 'Mantenimiento', 'Reparación de aire acondicionado'),
('204', 5, 2, 'Jardín', 'Disponible', 'Habitación esquinera amplia'),
('301', 6, 3, 'Mar', 'Disponible', 'Vista parcial al mar'),
('302', 6, 3, 'Mar', 'Ocupada', NULL),
('303', 7, 3, 'Mar', 'Disponible', 'Suite con terraza grande'),
('304', 7, 3, 'Panorámica', 'Disponible', 'Mejor vista del piso'),
('401', 8, 4, 'Panorámica', 'Disponible', 'Suite Presidencial Principal'),
('402', 10, 4, 'Panorámica', 'Disponible', 'Ideal para familias grandes'),
('501', 11, 5, 'Panorámica', 'Disponible', 'Penthouse con terraza'),
('P01', 12, 1, 'Piscina', 'Disponible', 'Cabaña junto a piscina principal'),
('P02', 12, 1, 'Piscina', 'Limpieza', 'En proceso de limpieza profunda'),
('V01', 13, 1, 'Jardín', 'Disponible', 'Villa con jardín privado'),
('L01', 14, 2, 'Ciudad', 'Disponible', 'Loft estilo industrial'),
('LM01', 15, 3, 'Mar', 'Disponible', 'Suite Luna de Miel con mejor vista');
GO


INSERT INTO Huespedes (Nombre, Apellido, Email, Telefono, DocumentoIdentidad, TipoDocumento, Direccion, Ciudad, Pais, FechaNacimiento, Notas) VALUES
('María', 'González Pérez', 'maria.gonzalez@email.com', '+1-809-555-0101', '001-1234567-8', 'Cédula', 'Calle Principal #123', 'Santo Domingo', 'República Dominicana', '1985-03-15', 'Cliente frecuente, prefiere piso alto'),
('Juan Carlos', 'Rodríguez Silva', 'jc.rodriguez@gmail.com', '+1-809-555-0102', '002-7654321-9', 'Cédula', 'Av. Independencia #456', 'Santiago', 'República Dominicana', '1978-07-22', 'Alérgico a mariscos'),
('Ana María', 'Martínez López', 'ana.martinez@hotmail.com', '+1-809-555-0103', '003-1111111-1', 'Cédula', 'Calle El Sol #789', 'La Romana', 'República Dominicana', '1990-11-08', NULL),
('Roberto', 'Fernández García', 'roberto.fernandez@empresa.com', '+34-612-345-678', 'AB123456', 'Pasaporte', 'Gran Vía 100', 'Madrid', 'España', '1982-05-30', 'Viajero de negocios'),
('Carmen', 'Díaz Hernández', 'carmen.diaz@outlook.com', '+1-809-555-0104', '004-2222222-2', 'Cédula', 'Av. 27 de Febrero #321', 'Santo Domingo', 'República Dominicana', '1995-09-12', 'Primera visita'),
('Michael', 'Johnson Smith', 'mjohnson@email.com', '+1-305-555-0105', 'US12345678', 'Pasaporte', '123 Ocean Drive', 'Miami', 'Estados Unidos', '1970-12-25', 'VIP - Cliente corporativo'),
('Laura', 'Sánchez Torres', 'laura.sanchez@correo.com', '+1-809-555-0106', '005-3333333-3', 'Cédula', 'Calle Las Flores #567', 'Puerto Plata', 'República Dominicana', '1988-02-14', 'Celebración de aniversario'),
('Pedro', 'Ramírez Castro', 'pedro.ramirez@mail.com', '+1-809-555-0107', '006-4444444-4', 'Cédula', 'Av. España #890', 'Higüey', 'República Dominicana', '1975-06-18', NULL),
('Sofía', 'Vargas Mendoza', 'sofia.vargas@gmail.com', '+57-310-555-0108', 'CO87654321', 'Pasaporte', 'Carrera 7 #45-67', 'Bogotá', 'Colombia', '1992-04-03', 'Requiere habitación tranquila'),
('Diego', 'Morales Ruiz', 'diego.morales@yahoo.com', '+1-809-555-0109', '007-5555555-5', 'Cédula', 'Calle Duarte #234', 'San Pedro de Macorís', 'República Dominicana', '1983-08-27', 'Cliente regular'),
('Isabella', 'Cruz Vega', 'isabella.cruz@empresa.mx', '+52-55-5555-0110', 'MX98765432', 'Pasaporte', 'Reforma 222', 'Ciudad de México', 'México', '1991-01-19', NULL),
('Francisco', 'Herrera Molina', 'f.herrera@correo.com', '+1-809-555-0111', '008-6666666-6', 'Cédula', 'Av. Tiradentes #678', 'Santo Domingo Este', 'República Dominicana', '1968-10-05', 'Prefiere planta baja'),
('Valentina', 'Jiménez Flores', 'valentina.j@gmail.com', '+1-809-555-0112', '009-7777777-7', 'Cédula', 'Calle Central #901', 'La Vega', 'República Dominicana', '1998-07-31', 'Estudiante universitaria'),
('Alejandro', 'Núñez Reyes', 'alejandro.nunez@tech.com', '+1-809-555-0113', '010-8888888-8', 'Cédula', 'Av. Lincoln #345', 'Santo Domingo', 'República Dominicana', '1980-03-22', 'CEO de empresa tecnológica'),
('Gabriela', 'Ortiz Luna', 'gaby.ortiz@mail.com', '+1-809-555-0114', '011-9999999-9', 'Cédula', 'Calle Primera #567', 'Punta Cana', 'República Dominicana', '1987-12-08', 'Trabaja en turismo');
GO


INSERT INTO TarifasEstacionales (NombreTemporada, FechaInicio, FechaFin, Multiplicador, TipoHabitacionID, Descripcion) VALUES
('Temporada Baja 2025', '2025-05-01', '2025-06-30', 0.85, NULL, 'Descuento general temporada baja'),
('Verano 2025', '2025-07-01', '2025-08-31', 1.25, NULL, 'Temporada alta de verano'),
('Semana Santa 2026', '2026-03-28', '2026-04-05', 1.50, NULL, 'Máxima demanda Semana Santa'),
('Navidad 2025', '2025-12-20', '2026-01-05', 1.75, NULL, 'Temporada navideña premium'),
('San Valentín 2026', '2026-02-12', '2026-02-15', 1.40, 15, 'Promoción Suite Luna de Miel'),
('Fin de Semana Largo', '2026-02-27', '2026-03-01', 1.20, NULL, 'Puente festivo'),
('Carnaval 2026', '2026-02-14', '2026-02-18', 1.35, NULL, 'Festividades de Carnaval'),
('Primavera 2026', '2026-03-20', '2026-05-31', 1.00, NULL, 'Tarifa estándar primavera'),
('Promo Suites Q1', '2026-01-15', '2026-03-15', 0.90, 6, 'Descuento especial Junior Suites'),
('Promo Suites Q1', '2026-01-15', '2026-03-15', 0.90, 7, 'Descuento especial Suites Ejecutivas'),
('Año Nuevo 2026', '2025-12-31', '2026-01-01', 2.00, NULL, 'Tarifa especial Año Nuevo'),
('Temporada Media 2026', '2026-09-01', '2026-11-30', 1.10, NULL, 'Ligero incremento otoño');
GO


INSERT INTO Servicios (NombreServicio, Descripcion, PrecioUnitario, Categoria) VALUES
('Desayuno Buffet', 'Desayuno completo estilo buffet con opciones internacionales', 25.00, 'Alimentos'),
('Almuerzo Ejecutivo', 'Menú del día con entrada, plato principal y postre', 35.00, 'Alimentos'),
('Cena Romántica', 'Cena para dos con vino y ambiente especial', 120.00, 'Alimentos'),
('Room Service 24h', 'Servicio de comida a la habitación las 24 horas', 15.00, 'Alimentos'),
('Minibar Premium', 'Surtido de bebidas y snacks en la habitación', 45.00, 'Bebidas'),
('Botella de Vino', 'Selección de vinos de la casa', 55.00, 'Bebidas'),
('Masaje Relajante', 'Masaje de 60 minutos en el spa', 85.00, 'Spa'),
('Tratamiento Facial', 'Tratamiento facial completo de 45 minutos', 65.00, 'Spa'),
('Día de Spa Completo', 'Acceso full day al spa con tratamientos incluidos', 150.00, 'Spa'),
('Lavandería Express', 'Servicio de lavado y planchado en 4 horas', 30.00, 'Lavandería'),
('Lavandería Regular', 'Servicio de lavado y planchado en 24 horas', 20.00, 'Lavandería'),
('Transfer Aeropuerto', 'Traslado privado desde/hacia el aeropuerto', 50.00, 'Transporte'),
('Alquiler de Vehículo', 'Alquiler de vehículo por día', 75.00, 'Transporte'),
('Tour Ciudad', 'Tour guiado por los principales atractivos de la ciudad', 60.00, 'Tours'),
('Excursión Playa', 'Excursión de día completo a playas cercanas', 95.00, 'Tours');
GO


INSERT INTO Reservaciones (HuespedID, HabitacionID, FechaCheckIn, FechaCheckOut, NumeroAdultos, NumeroNinos, CostoHabitacion, Estado, MetodoPago, Notas) VALUES
(1, 5, '2026-01-20', '2026-01-25', 2, 0, 750.00, 'Confirmada', 'Tarjeta de Crédito', 'Solicita habitación tranquila'),
(2, 3, '2026-01-18', '2026-01-21', 2, 1, 360.00, 'CheckIn', 'Efectivo', NULL),
(3, 9, '2026-01-22', '2026-01-26', 2, 0, 1120.00, 'Confirmada', 'Tarjeta de Débito', 'Aniversario de bodas'),
(4, 11, '2026-01-25', '2026-01-28', 1, 0, 1050.00, 'Pendiente', 'Transferencia', 'Viaje de negocios'),
(5, 1, '2026-01-19', '2026-01-20', 1, 0, 75.00, 'CheckIn', 'Efectivo', 'Solo una noche'),
(6, 13, '2026-02-01', '2026-02-07', 2, 2, 3000.00, 'Confirmada', 'Tarjeta de Crédito', 'VIP - Atención especial'),
(7, 20, '2026-02-12', '2026-02-15', 2, 0, 1680.00, 'Confirmada', 'Tarjeta de Crédito', 'Celebración San Valentín'),
(8, 14, '2026-01-30', '2026-02-02', 2, 3, 960.00, 'Confirmada', 'Efectivo', 'Familia con niños pequeños'),
(9, 6, '2026-01-21', '2026-01-24', 2, 0, 450.00, 'Confirmada', 'Tarjeta de Crédito', NULL),
(10, 4, '2026-01-19', '2026-01-22', 2, 0, 360.00, 'CheckIn', 'Efectivo', 'Cliente frecuente'),
(11, 15, '2026-03-01', '2026-03-05', 2, 0, 3000.00, 'Pendiente', 'Transferencia', 'Reserva anticipada'),
(12, 2, '2026-01-17', '2026-01-19', 1, 0, 150.00, 'CheckOut', 'Tarjeta de Débito', 'Estancia corta');
GO


INSERT INTO ServiciosReservacion (ReservacionID, ServicioID, Cantidad, PrecioUnitario, Subtotal, Notas) VALUES
(1, 1, 5, 25.00, 125.00, 'Desayuno para 2 personas x 5 días'),
(1, 7, 2, 85.00, 170.00, 'Masajes para la pareja'),
(2, 1, 3, 25.00, 75.00, 'Desayuno familiar'),
(2, 4, 2, 15.00, 30.00, 'Room service cena'),
(3, 3, 1, 120.00, 120.00, 'Cena romántica de aniversario'),
(3, 9, 2, 150.00, 300.00, 'Día de spa para la pareja'),
(3, 6, 2, 55.00, 110.00, 'Vino especial'),
(4, 1, 3, 25.00, 75.00, 'Desayunos'),
(4, 12, 2, 50.00, 100.00, 'Transfer ida y vuelta'),
(5, 1, 1, 25.00, 25.00, 'Desayuno'),
(6, 1, 6, 25.00, 150.00, 'Desayuno familia completa'),
(6, 14, 4, 60.00, 240.00, 'Tour ciudad para toda la familia'),
(6, 5, 3, 45.00, 135.00, 'Minibar renovado'),
(7, 3, 2, 120.00, 240.00, 'Cenas románticas'),
(7, 9, 2, 150.00, 300.00, 'Spa completo pareja'),
(7, 6, 3, 55.00, 165.00, 'Champagne y vinos'),
(8, 1, 4, 25.00, 100.00, 'Desayuno familiar'),
(8, 15, 5, 95.00, 475.00, 'Excursión playa familia'),
(9, 1, 3, 25.00, 75.00, 'Desayunos'),
(10, 11, 1, 20.00, 20.00, 'Lavandería');
GO


-- CostoServicios en cada reservación
UPDATE r
SET CostoServicios = ISNULL(s.TotalServicios, 0)
FROM Reservaciones r
LEFT JOIN (
    SELECT ReservacionID, SUM(Subtotal) AS TotalServicios
    FROM ServiciosReservacion
    GROUP BY ReservacionID
) s ON r.ReservacionID = s.ReservacionID;

-- Calcular Impuestos (18% ITBIS)
UPDATE Reservaciones
SET Impuestos = (CostoHabitacion + CostoServicios) * 0.18;

-- Calcular Total Final
UPDATE Reservaciones
SET Total = CostoHabitacion + CostoServicios + Impuestos;

GO


-- Vista para el Reporte de ocupación actual
CREATE VIEW vw_OcupacionActual AS
SELECT 
    h.NumeroHabitacion,
    th.NombreTipo AS TipoHabitacion,
    h.Estado AS EstadoHabitacion,
    CASE 
        WHEN r.ReservacionID IS NOT NULL THEN 'Ocupada'
        ELSE 'Libre'
    END AS Ocupacion,
    r.ReservacionID,
    CONCAT(hu.Nombre, ' ', hu.Apellido) AS Huesped,
    r.FechaCheckIn,
    r.FechaCheckOut
FROM Habitaciones h
INNER JOIN TiposHabitacion th ON h.TipoHabitacionID = th.TipoHabitacionID
LEFT JOIN Reservaciones r ON h.HabitacionID = r.HabitacionID 
    AND r.Estado IN ('CheckIn', 'Confirmada')
    AND CAST(GETDATE() AS DATE) BETWEEN r.FechaCheckIn AND DATEADD(DAY, -1, r.FechaCheckOut)
LEFT JOIN Huespedes hu ON r.HuespedID = hu.HuespedID;
GO

-- Vista par los Ingresos por tipo de habitación
CREATE VIEW vw_IngresosPorTipoHabitacion AS
SELECT 
    th.NombreTipo,
    COUNT(r.ReservacionID) AS TotalReservaciones,
    SUM(r.CostoHabitacion) AS IngresoHabitaciones,
    SUM(r.CostoServicios) AS IngresoServicios,
    SUM(r.Total) AS IngresoTotal,
    AVG(r.Total) AS PromedioReservacion
FROM TiposHabitacion th
INNER JOIN Habitaciones h ON th.TipoHabitacionID = h.TipoHabitacionID
INNER JOIN Reservaciones r ON h.HabitacionID = r.HabitacionID
WHERE r.Estado NOT IN ('Cancelada', 'NoShow')
GROUP BY th.NombreTipo;
GO

-- Vista de los servicios más solicitados
CREATE VIEW vw_ServiciosMasSolicitados AS
SELECT 
    s.NombreServicio,
    s.Categoria,
    COUNT(sr.ServicioReservacionID) AS VecesContratado,
    SUM(sr.Cantidad) AS CantidadTotal,
    SUM(sr.Subtotal) AS IngresoTotal,
    AVG(sr.Subtotal) AS PromedioVenta
FROM Servicios s
LEFT JOIN ServiciosReservacion sr ON s.ServicioID = sr.ServicioID
GROUP BY s.ServicioID, s.NombreServicio, s.Categoria;
GO


-- Verificar disponibilidad de habitación
CREATE PROCEDURE sp_VerificarDisponibilidad
    @HabitacionID INT,
    @FechaInicio DATE,
    @FechaFin DATE,
    @Disponible BIT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    
    IF EXISTS (
        SELECT 1 
        FROM Reservaciones 
        WHERE HabitacionID = @HabitacionID
        AND Estado IN ('Confirmada', 'CheckIn', 'Pendiente')
        AND FechaCheckIn < @FechaFin 
        AND FechaCheckOut > @FechaInicio
    )
        SET @Disponible = 0;
    ELSE
        SET @Disponible = 1;
END;
GO

--Calcular el precio de las habitacioness con tarifas estacionales
CREATE PROCEDURE sp_CalcularPrecioEstancia
    @HabitacionID INT,
    @FechaInicio DATE,
    @FechaFin DATE,
    @PrecioTotal DECIMAL(12,2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @TipoHabitacionID INT;
    DECLARE @PrecioBase DECIMAL(10,2);
    DECLARE @FechaActual DATE = @FechaInicio;
    DECLARE @Multiplicador DECIMAL(3,2);
    
    SET @PrecioTotal = 0;
    
    -- Obtener tipo de habitación y precio base
    SELECT @TipoHabitacionID = h.TipoHabitacionID, @PrecioBase = th.PrecioBase
    FROM Habitaciones h
    INNER JOIN TiposHabitacion th ON h.TipoHabitacionID = th.TipoHabitacionID
    WHERE h.HabitacionID = @HabitacionID;
    
   
    WHILE @FechaActual < @FechaFin
    BEGIN
        -- Buscar multiplicador aplicable
        SELECT TOP 1 @Multiplicador = Multiplicador
        FROM TarifasEstacionales
        WHERE Activo = 1
        AND @FechaActual BETWEEN FechaInicio AND FechaFin
        AND (TipoHabitacionID IS NULL OR TipoHabitacionID = @TipoHabitacionID)
        ORDER BY TipoHabitacionID DESC; -- Priorizar tarifas específicas
        
        IF @Multiplicador IS NULL
            SET @Multiplicador = 1.0;
        
        SET @PrecioTotal = @PrecioTotal + (@PrecioBase * @Multiplicador);
        SET @FechaActual = DATEADD(DAY, 1, @FechaActual);
        SET @Multiplicador = NULL;
    END
END;
GO

--Realizar Check-In
CREATE PROCEDURE sp_RealizarCheckIn
    @ReservacionID INT,
    @Resultado NVARCHAR(100) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @EstadoActual NVARCHAR(20);
    DECLARE @HabitacionID INT;
    
    SELECT @EstadoActual = Estado, @HabitacionID = HabitacionID
    FROM Reservaciones WHERE ReservacionID = @ReservacionID;
    
    IF @EstadoActual IS NULL
    BEGIN
        SET @Resultado = 'Error: Reservación no encontrada';
        RETURN;
    END
    
    IF @EstadoActual NOT IN ('Confirmada', 'Pendiente')
    BEGIN
        SET @Resultado = 'Error: Estado de reservación no permite Check-In';
        RETURN;
    END
    
    BEGIN TRANSACTION;
    
    UPDATE Reservaciones 
    SET Estado = 'CheckIn', FechaModificacion = SYSUTCDATETIME()
    WHERE ReservacionID = @ReservacionID;
    
    UPDATE Habitaciones 
    SET Estado = 'Ocupada'
    WHERE HabitacionID = @HabitacionID;
    
    COMMIT TRANSACTION;
    
    SET @Resultado = 'Check-In realizado exitosamente';
END;
GO

-- Realizar Check-Out
CREATE PROCEDURE sp_RealizarCheckOut
    @ReservacionID INT,
    @Resultado NVARCHAR(100) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @EstadoActual NVARCHAR(20);
    DECLARE @HabitacionID INT;
    
    SELECT @EstadoActual = Estado, @HabitacionID = HabitacionID
    FROM Reservaciones WHERE ReservacionID = @ReservacionID;
    
    IF @EstadoActual IS NULL
    BEGIN
        SET @Resultado = 'Error: Reservación no encontrada';
        RETURN;
    END
    
    IF @EstadoActual <> 'CheckIn'
    BEGIN
        SET @Resultado = 'Error: Solo se puede hacer Check-Out de reservaciones con Check-In activo';
        RETURN;
    END
    
    BEGIN TRANSACTION;
    
    UPDATE Reservaciones 
    SET Estado = 'CheckOut', FechaModificacion = SYSUTCDATETIME()
    WHERE ReservacionID = @ReservacionID;
    
    UPDATE Habitaciones 
    SET Estado = 'Limpieza'
    WHERE HabitacionID = @HabitacionID;
    
    COMMIT TRANSACTION;
    
    SET @Resultado = 'Check-Out realizado exitosamente';
END;
GO


