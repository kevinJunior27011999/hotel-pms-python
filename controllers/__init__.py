
#Controladores

from .home_controller import home_bp
from .huesped_controller import huesped_bp
from .habitacion_controller import habitacion_bp
from .tipo_habitacion_controller import tipo_habitacion_bp
from .reservacion_controller import reservacion_bp
from .servicio_controller import servicio_bp
from .reporte_controller import reporte_bp

# Blueprints

all_blueprints = [
    home_bp,
    huesped_bp,
    habitacion_bp,
    tipo_habitacion_bp,
    reservacion_bp,
    servicio_bp,
    reporte_bp
]

__all__ = [
    'home_bp',
    'huesped_bp',
    'habitacion_bp',
    'tipo_habitacion_bp',
    'reservacion_bp',
    'servicio_bp',
    'reporte_bp',
    'all_blueprints'
]
