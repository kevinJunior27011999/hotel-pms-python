
from flask import Blueprint, render_template, request
from sqlalchemy import func, and_
from datetime import date, datetime, timedelta
from database import db
from models import (
    Reservacion, Habitacion, TipoHabitacion, Huesped, 
    Servicio, ServicioReservacion
)

# Crear Blueprint
reporte_bp = Blueprint('reporte', __name__, url_prefix='/reportes')

#Página principal de reportes
@reporte_bp.route('/')
def dashboard():
    hoy = date.today()
    inicio_mes = date(hoy.year, hoy.month, 1)
    
    # Métricas del mes actual
    reservaciones_mes = Reservacion.query.filter(
        Reservacion.FechaCreacion >= inicio_mes,
        Reservacion.Estado != 'Cancelada'
    ).count()
    
    ingresos_mes = db.session.query(
        func.sum(Reservacion.Total)
    ).filter(
        Reservacion.FechaCreacion >= inicio_mes,
        Reservacion.Estado.in_(['CheckOut', 'CheckIn', 'Confirmada'])
    ).scalar() or 0
    
    # Tasa de ocupación actual
    total_habitaciones = Habitacion.query.count()
    habitaciones_ocupadas = Habitacion.query.filter_by(Estado='Ocupada').count()
    tasa_ocupacion = (habitaciones_ocupadas / total_habitaciones * 100) if total_habitaciones > 0 else 0
    
    # Check-ins y check-outs pendientes hoy
    checkins_hoy = Reservacion.query.filter(
        Reservacion.FechaCheckIn == hoy,
        Reservacion.Estado.in_(['Pendiente', 'Confirmada'])
    ).count()
    
    checkouts_hoy = Reservacion.query.filter(
        Reservacion.FechaCheckOut == hoy,
        Reservacion.Estado == 'CheckIn'
    ).count()
    
    return render_template('reportes/dashboard.html',
                           reservaciones_mes=reservaciones_mes,
                           ingresos_mes=float(ingresos_mes),
                           tasa_ocupacion=round(tasa_ocupacion, 1),
                           checkins_hoy=checkins_hoy,
                           checkouts_hoy=checkouts_hoy)

#Ocupación por período y tipo de habitación
@reporte_bp.route('/ocupacion')
def ocupacion():
    fecha_inicio = request.args.get('fecha_inicio', '')
    fecha_fin = request.args.get('fecha_fin', '')
    
    if not fecha_inicio:
        fecha_inicio = (date.today() - timedelta(days=30)).isoformat()
    if not fecha_fin:
        fecha_fin = date.today().isoformat()
    
    fecha_inicio_dt = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
    fecha_fin_dt = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
    
    # Consulta: Ocupación por tipo de habitación
    ocupacion_por_tipo = db.session.query(
        TipoHabitacion.NombreTipo,
        TipoHabitacion.PrecioBase,
        func.count(Reservacion.ReservacionID).label('total_reservaciones'),
        func.sum(Reservacion.CostoHabitacion).label('ingresos_habitacion')
    ).join(
        Habitacion, TipoHabitacion.TipoHabitacionID == Habitacion.TipoHabitacionID
    ).join(
        Reservacion, Habitacion.HabitacionID == Reservacion.HabitacionID
    ).filter(
        Reservacion.FechaCheckIn >= fecha_inicio_dt,
        Reservacion.FechaCheckOut <= fecha_fin_dt,
        Reservacion.Estado.notin_(['Cancelada', 'NoShow'])
    ).group_by(
        TipoHabitacion.TipoHabitacionID,
        TipoHabitacion.NombreTipo,
        TipoHabitacion.PrecioBase
    ).order_by(
        func.sum(Reservacion.CostoHabitacion).desc()
    ).all()
    
    # Calcular totales
    total_reservaciones = sum(r.total_reservaciones for r in ocupacion_por_tipo)
    total_ingresos = sum(float(r.ingresos_habitacion or 0) for r in ocupacion_por_tipo)
    
    return render_template('reportes/ocupacion.html',
                           ocupacion_por_tipo=ocupacion_por_tipo,
                           total_reservaciones=total_reservaciones,
                           total_ingresos=total_ingresos,
                           fecha_inicio=fecha_inicio,
                           fecha_fin=fecha_fin)

#Ingresos por tipo de habitación y servicios
@reporte_bp.route('/ingresos')
def ingresos():
    fecha_inicio = request.args.get('fecha_inicio', '')
    fecha_fin = request.args.get('fecha_fin', '')
    
    if not fecha_inicio:
        fecha_inicio = (date.today() - timedelta(days=30)).isoformat()
    if not fecha_fin:
        fecha_fin = date.today().isoformat()
    
    fecha_inicio_dt = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
    fecha_fin_dt = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
    
    # Ingresos por tipo de habitación
    ingresos_habitacion = db.session.query(
        TipoHabitacion.NombreTipo,
        func.count(Reservacion.ReservacionID).label('num_reservaciones'),
        func.sum(Reservacion.CostoHabitacion).label('ingreso_habitaciones'),
        func.sum(Reservacion.CostoServicios).label('ingreso_servicios'),
        func.sum(Reservacion.Impuestos).label('total_impuestos'),
        func.sum(Reservacion.Total).label('ingreso_total')
    ).join(
        Habitacion, TipoHabitacion.TipoHabitacionID == Habitacion.TipoHabitacionID
    ).join(
        Reservacion, Habitacion.HabitacionID == Reservacion.HabitacionID
    ).filter(
        Reservacion.FechaCreacion >= fecha_inicio_dt,
        Reservacion.FechaCreacion <= fecha_fin_dt,
        Reservacion.Estado.notin_(['Cancelada', 'NoShow'])
    ).group_by(
        TipoHabitacion.TipoHabitacionID,
        TipoHabitacion.NombreTipo
    ).order_by(
        func.sum(Reservacion.Total).desc()
    ).all()
    
    # Calcular totales generales
    totales = {
        'reservaciones': sum(i.num_reservaciones for i in ingresos_habitacion),
        'habitaciones': sum(float(i.ingreso_habitaciones or 0) for i in ingresos_habitacion),
        'servicios': sum(float(i.ingreso_servicios or 0) for i in ingresos_habitacion),
        'impuestos': sum(float(i.total_impuestos or 0) for i in ingresos_habitacion),
        'total': sum(float(i.ingreso_total or 0) for i in ingresos_habitacion)
    }
    
    return render_template('reportes/ingresos.html',
                           ingresos_habitacion=ingresos_habitacion,
                           totales=totales,
                           fecha_inicio=fecha_inicio,
                           fecha_fin=fecha_fin)

#Servicios más solicitados
@reporte_bp.route('/servicios')
def servicios_mas_vendidos():
    fecha_inicio = request.args.get('fecha_inicio', '')
    fecha_fin = request.args.get('fecha_fin', '')
    
    if not fecha_inicio:
        fecha_inicio = (date.today() - timedelta(days=30)).isoformat()
    if not fecha_fin:
        fecha_fin = date.today().isoformat()
    
    fecha_inicio_dt = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
    fecha_fin_dt = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
    
    # Servicios más vendidos
    servicios_top = db.session.query(
        Servicio.NombreServicio,
        Servicio.Categoria,
        Servicio.PrecioUnitario,
        func.count(ServicioReservacion.ServicioReservacionID).label('veces_vendido'),
        func.sum(ServicioReservacion.Cantidad).label('cantidad_total'),
        func.sum(ServicioReservacion.Subtotal).label('ingreso_total')
    ).join(
        ServicioReservacion, Servicio.ServicioID == ServicioReservacion.ServicioID
    ).filter(
        ServicioReservacion.FechaConsumo >= fecha_inicio_dt,
        ServicioReservacion.FechaConsumo <= fecha_fin_dt
    ).group_by(
        Servicio.ServicioID,
        Servicio.NombreServicio,
        Servicio.Categoria,
        Servicio.PrecioUnitario
    ).order_by(
        func.sum(ServicioReservacion.Subtotal).desc()
    ).limit(15).all()
    
    # Servicios por categoría
    servicios_por_categoria = db.session.query(
        Servicio.Categoria,
        func.count(ServicioReservacion.ServicioReservacionID).label('total_ventas'),
        func.sum(ServicioReservacion.Subtotal).label('ingreso_total')
    ).join(
        ServicioReservacion, Servicio.ServicioID == ServicioReservacion.ServicioID
    ).filter(
        ServicioReservacion.FechaConsumo >= fecha_inicio_dt,
        ServicioReservacion.FechaConsumo <= fecha_fin_dt
    ).group_by(
        Servicio.Categoria
    ).order_by(
        func.sum(ServicioReservacion.Subtotal).desc()
    ).all()
    
    return render_template('reportes/servicios.html',
                           servicios_top=servicios_top,
                           servicios_por_categoria=servicios_por_categoria,
                           fecha_inicio=fecha_inicio,
                           fecha_fin=fecha_fin)

#Huespedes  más frecuentes
@reporte_bp.route('/huespedes')
def huespedes_frecuentes():
    # Top 10 huéspedes por número de reservaciones
    huespedes_top = db.session.query(
        Huesped.Nombre,
        Huesped.Apellido,
        Huesped.Email,
        Huesped.Pais,
        func.count(Reservacion.ReservacionID).label('total_reservaciones'),
        func.sum(Reservacion.Total).label('total_gastado')
    ).join(
        Reservacion, Huesped.HuespedID == Reservacion.HuespedID
    ).filter(
        Reservacion.Estado.notin_(['Cancelada', 'NoShow'])
    ).group_by(
        Huesped.HuespedID,
        Huesped.Nombre,
        Huesped.Apellido,
        Huesped.Email,
        Huesped.Pais
    ).order_by(
        func.count(Reservacion.ReservacionID).desc()
    ).limit(10).all()
    
    # Huéspedes por país
    huespedes_por_pais = db.session.query(
        Huesped.Pais,
        func.count(func.distinct(Huesped.HuespedID)).label('total_huespedes'),
        func.count(Reservacion.ReservacionID).label('total_reservaciones')
    ).join(
        Reservacion, Huesped.HuespedID == Reservacion.HuespedID
    ).group_by(
        Huesped.Pais
    ).order_by(
        func.count(Reservacion.ReservacionID).desc()
    ).all()
    
    return render_template('reportes/huespedes.html',
                           huespedes_top=huespedes_top,
                           huespedes_por_pais=huespedes_por_pais)

#Habitaciones más solicitadas
@reporte_bp.route('/habitaciones-populares')
def habitaciones_populares():
    # Top 10 habitaciones más reservadas
    habitaciones_top = db.session.query(
        Habitacion.NumeroHabitacion,
        TipoHabitacion.NombreTipo,
        Habitacion.Vista,
        func.count(Reservacion.ReservacionID).label('total_reservaciones'),
        func.sum(Reservacion.CostoHabitacion).label('ingreso_total')
    ).join(
        TipoHabitacion, Habitacion.TipoHabitacionID == TipoHabitacion.TipoHabitacionID
    ).join(
        Reservacion, Habitacion.HabitacionID == Reservacion.HabitacionID
    ).filter(
        Reservacion.Estado.notin_(['Cancelada', 'NoShow'])
    ).group_by(
        Habitacion.HabitacionID,
        Habitacion.NumeroHabitacion,
        TipoHabitacion.NombreTipo,
        Habitacion.Vista
    ).order_by(
        func.count(Reservacion.ReservacionID).desc()
    ).limit(10).all()
    
    return render_template('reportes/habitaciones_populares.html',
                           habitaciones_top=habitaciones_top)
