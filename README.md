# Sistema de Gestión Hotelera (PMS)

Sistema completo de gestión de propiedades hoteleras desarrollado con Python, Flask y SQL Server.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![SQL Server](https://img.shields.io/badge/SQL%20Server-2019+-red)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple)

## Descripción

Este sistema permite gestionar todas las operaciones de un hotel, incluyendo:

- **Gestión de Huéspedes**: Registro, búsqueda y historial de clientes
- **Gestión de Habitaciones**: Inventario, tipos y estados
- **Reservaciones**: Creación, check-in/check-out, cancelaciones
- **Servicios Adicionales**: Catálogo y facturación de servicios
- **Tarifas Estacionales**: Precios dinámicos por temporada
- **Reportes**: Ocupación, ingresos y análisis de negocio

## Características Principales

- Arquitectura MVC (Model-View-Controller)
- Patrón Application Factory
- ORM con SQLAlchemy
- Interfaz responsiva con Bootstrap 5
- Validación de disponibilidad en tiempo real
- Cálculo automático de tarifas estacionales
- Sistema de reportes con consultas complejas
- Mensajes flash para feedback al usuario

## Estructura del Proyecto

```
hotel_management_system/
│
├── app.py                      
├── config.py                  
├── database.py                
├── database_script.sql        
├── requirements.txt           
├── README.md                  
│
├── models/                     
│   ├── __init__.py
│   ├── tipo_habitacion.py      
│   ├── habitacion.py          
│   ├── huesped.py              
│   ├── tarifa_estacional.py   
│   ├── reservacion.py          
│   ├── servicio.py             
│   └── servicio_reservacion.py 
│
├── controllers/               
│   ├── __init__.py
│   ├── home_controller.py      
│   ├── huesped_controller.py  
│   ├── habitacion_controller.py 
│   ├── tipo_habitacion_controller.py
│   ├── reservacion_controller.py 
│   ├── servicio_controller.py
│   └── reporte_controller.py   
│
├── templates/                 
│   ├── base.html             
│   ├── index.html              
│   ├── huesped/                
│   ├── habitacion/            
│   ├── reserva/               
│   ├── servicio/
│   ├── tipo_habitacion/
│   └── reportes/              
│
└── static/                    
    ├── css/
    ├── js/
    └── img/
```

## Tecnologías Utilizadas

| Componente | Tecnología |
|------------|------------|
| Backend | Python 3.x, Flask 3.0 |
| ORM | SQLAlchemy |
| Base de Datos | Microsoft SQL Server |
| Frontend | HTML5, CSS3, Bootstrap 5 |
| Templates | Jinja2 |
| Arquitectura | MVC + Blueprints |

## Instalación

### Prerrequisitos

1. **Python 3.8+** instalado
2. **Microsoft SQL Server** (Express o superior)
3. **ODBC Driver 17 for SQL Server** instalado

### Pasos de Instalación

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/tu-usuario/hotel-management-system.git
   cd hotel-management-system
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Crear la base de datos**
   
   Ejecutar el script `database_script.sql` en SQL Server Management Studio (SSMS):
   - Abrir SSMS
   - Conectar al servidor local
   - Abrir el archivo `database_script.sql`
   - Ejecutar (F5)

5. **Configurar la conexión**
   
   Editar `config.py` si es necesario ajustar:
   - Nombre del servidor (`LOCALHOST\SQLEXPRESS`)
   - Nombre de la base de datos (`HotelPMS_DB`)
   - Tipo de autenticación

6. **Ejecutar la aplicación**
   ```bash
   python app.py
   ```

7. **Acceder al sistema**
   
   Abrir navegador en: `http://localhost:5000`

## Base de Datos

### Diagrama Entidad-Relación

```
TiposHabitacion 1───∞ Habitaciones 1───∞ Reservaciones ∞───1 Huespedes
                           │
                           │
TarifasEstacionales ∞───1──┘
                           │
                           │
       Servicios 1───∞ ServiciosReservacion ∞───1 Reservaciones
```

### Tablas Principales

| Tabla | Descripción | Registros de prueba |
|-------|-------------|-------------------|
| TiposHabitacion | Categorías de habitaciones | 15 |
| Habitaciones | Inventario físico | 20 |
| Huespedes | Información de clientes | 15 |
| TarifasEstacionales | Precios por temporada | 12 |
| Reservaciones | Transacciones principales | 12 |
| Servicios | Catálogo de servicios | 15 |
| ServiciosReservacion | Tabla intermedia M:N | 20 |

##  Configuración

### Variables de Entorno (Producción)

```bash
export SECRET_KEY="tu-clave-secreta-muy-segura"
export DB_SERVER="tu-servidor-sql"
export DB_NAME="HotelPMS_DB"
export DB_USER="usuario"
export DB_PASSWORD="contraseña"
```

### Cambiar Configuración

```python
# En app.py, cambiar el entorno:
app = create_app('development')  # Desarrollo
app = create_app('production')   # Producción
app = create_app('testing')      # Pruebas
```

## Reportes Disponibles

1. **Ocupación por Período**: Análisis de ocupación por tipo de habitación
2. **Ingresos por Tipo**: Desglose de ingresos (habitaciones + servicios)
3. **Servicios Más Vendidos**: Top servicios contratados
4. **Huéspedes Frecuentes**: Clientes con más reservaciones
5. **Habitaciones Populares**: Habitaciones más solicitadas

## Lógica de Negocio Implementada

### Validación de Disponibilidad

El sistema verifica conflictos de fechas usando la fórmula:
```
Solapamiento = (CheckInA < CheckOutB) AND (CheckOutA > CheckInB)
```

### Cálculo de Precios Estacionales

El precio se calcula día por día aplicando el multiplicador correspondiente:
```python
for cada_dia in rango_reservacion:
    multiplicador = obtener_tarifa_estacional(dia, tipo_habitacion)
    total += precio_base * multiplicador
```

## Capturas de Pantalla

### Dashboard Principal
- Estadísticas en tiempo real
- Check-ins y check-outs del día
- Últimas reservaciones

### Gestión de Reservaciones
- Formulario con cálculo automático
- Validación de disponibilidad
- Agregar servicios adicionales

### Reportes
- Gráficos de ocupación
- Tablas de ingresos
- Filtros por fecha

## Contribución

1. Fork el proyecto
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abrir Pull Request

## Licencia

Este proyecto fue desarrollado como proyecto final de la Asignatura Python 1 para Spain Business School.

## Autores

1. Anyi Elizabeth Salcedo Mesa
2. ⁠Richard Marcony Rodríguez Sánchez
3. ⁠Kevin Junior Urbáez Céspedes
4. ⁠Wesfalia Pérez Sandoval

- **Curso**: Master en Data Science
- **Profesor**: Lorenzo Martínez
- **Fecha**: Enero 2026

