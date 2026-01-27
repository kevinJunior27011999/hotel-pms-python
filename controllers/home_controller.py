#Controller para página de inicio

from flask import Blueprint, render_template
from datetime import date
from sqlalchemy import func
from database import db
from models import Reservacion, Habitacion, Huesped, TipoHabitacion

# Crear Blueprint
home_bp = Blueprint('home', __name__)


@home_bp.route('/')
def index():
    hoy = date.today()
    
    # Estadísticas generales
    stats = {
        'total_habitaciones': Habitacion.query.count(),
        'habitaciones_disponibles': Habitacion.query.filter_by(Estado='Disponible').count(),
        'habitaciones_ocupadas': Habitacion.query.filter_by(Estado='Ocupada').count(),
        'total_huespedes': Huesped.query.filter_by(Activo=True).count(),
        'reservaciones_activas': Reservacion.query.filter(
            Reservacion.Estado.in_(['Pendiente', 'Confirmada', 'CheckIn'])
        ).count(),
        'checkins_hoy': Reservacion.query.filter(
            Reservacion.FechaCheckIn == hoy,
            Reservacion.Estado.in_(['Pendiente', 'Confirmada'])
        ).count(),
        'checkouts_hoy': Reservacion.query.filter(
            Reservacion.FechaCheckOut == hoy,
            Reservacion.Estado == 'CheckIn'
        ).count()
    }
    
    # Calcular porcentaje de ocupación
    if stats['total_habitaciones'] > 0:
        stats['porcentaje_ocupacion'] = round(
            (stats['habitaciones_ocupadas'] / stats['total_habitaciones']) * 100, 1
        )
    else:
        stats['porcentaje_ocupacion'] = 0
    
    # Obtener reservaciones para hoy
    checkins_pendientes = Reservacion.query.filter(
        Reservacion.FechaCheckIn == hoy,
        Reservacion.Estado.in_(['Pendiente', 'Confirmada'])
    ).all()
    
    checkouts_pendientes = Reservacion.query.filter(
        Reservacion.FechaCheckOut == hoy,
        Reservacion.Estado == 'CheckIn'
    ).all()
    
    # Últimas reservaciones
    ultimas_reservaciones = Reservacion.query.order_by(
        Reservacion.FechaCreacion.desc()
    ).limit(5).all()
    
    # Distribución de habitaciones por estado
    estados_habitaciones = db.session.query(
        Habitacion.Estado,
        func.count(Habitacion.HabitacionID)
    ).group_by(Habitacion.Estado).all()
    
    return render_template('index.html',
                           stats=stats,
                           checkins_pendientes=checkins_pendientes,
                           checkouts_pendientes=checkouts_pendientes,
                           ultimas_reservaciones=ultimas_reservaciones,
                           estados_habitaciones=dict(estados_habitaciones),
                           fecha_hoy=hoy)


@home_bp.route('/about')
def about():
    return render_template('about.html')
