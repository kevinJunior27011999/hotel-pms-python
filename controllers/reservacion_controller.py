
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from database import db
from models import Reservacion, Huesped, Habitacion, TipoHabitacion, Servicio, ServicioReservacion
from datetime import datetime, date

# Crear Blueprint
reservacion_bp = Blueprint('reservacion', __name__, url_prefix='/reservaciones')

#Lista de reservaciones
@reservacion_bp.route('/')
def lista():
    estado = request.args.get('estado', '')
    busqueda = request.args.get('buscar', '')
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    
    query = Reservacion.query
    
    if estado:
        query = query.filter_by(Estado=estado)
    
    if busqueda:
        query = query.join(Huesped).filter(
            db.or_(
                Huesped.Nombre.ilike(f'%{busqueda}%'),
                Huesped.Apellido.ilike(f'%{busqueda}%')
            )
        )
    
    if fecha_desde:
        query = query.filter(Reservacion.FechaCheckIn >= fecha_desde)
    
    if fecha_hasta:
        query = query.filter(Reservacion.FechaCheckOut <= fecha_hasta)
    
    reservaciones = query.order_by(Reservacion.FechaCheckIn.desc()).all()
    
    return render_template('reserva/lista.html',
                           reservaciones=reservaciones,
                           estados=Reservacion.ESTADOS,
                           filtro_estado=estado,
                           busqueda=busqueda,
                           fecha_desde=fecha_desde,
                           fecha_hasta=fecha_hasta)

#Crear una nueva reservación
@reservacion_bp.route('/crear', methods=['GET', 'POST'])
def crear():
    if request.method == 'POST':
        try:
            # Recolectar datos del formulario
            huesped_id = int(request.form['huesped_id'])
            habitacion_id = int(request.form['habitacion_id'])
            fecha_checkin = datetime.strptime(request.form['fecha_checkin'], '%Y-%m-%d').date()
            fecha_checkout = datetime.strptime(request.form['fecha_checkout'], '%Y-%m-%d').date()
            num_adultos = int(request.form.get('num_adultos', 1))
            num_ninos = int(request.form.get('num_ninos', 0))
            metodo_pago = request.form.get('metodo_pago', '')
            notas = request.form.get('notas', '').strip()
            
            # Validación 1: Fechas lógicas
            if fecha_checkin >= fecha_checkout:
                flash('La fecha de salida debe ser posterior a la fecha de entrada.', 'danger')
                return redirect(url_for('reservacion.crear'))
            
            # Validación 2: Fecha no en el pasado
            if fecha_checkin < date.today():
                flash('La fecha de entrada no puede ser en el pasado.', 'danger')
                return redirect(url_for('reservacion.crear'))
            
            # Validación 3: Disponibilidad de la habitación
            if not Reservacion.verificar_disponibilidad(habitacion_id, fecha_checkin, fecha_checkout):
                flash('La habitación no está disponible en las fechas seleccionadas.', 'warning')
                return redirect(url_for('reservacion.crear'))
            
            # Validación 4: Capacidad
            habitacion = Habitacion.get_by_id(habitacion_id)
            total_personas = num_adultos + num_ninos
            if total_personas > habitacion.capacidad:
                flash(f'La habitación solo tiene capacidad para {habitacion.capacidad} personas.', 'warning')
                return redirect(url_for('reservacion.crear'))
            
            # Crear reservación
            reservacion = Reservacion(
                HuespedID=huesped_id,
                HabitacionID=habitacion_id,
                FechaCheckIn=fecha_checkin,
                FechaCheckOut=fecha_checkout,
                NumeroAdultos=num_adultos,
                NumeroNinos=num_ninos,
                MetodoPago=metodo_pago or None,
                Notas=notas or None,
                Estado='Confirmada'
            )
            
            # Calcular costos (incluye tarifas estacionales)
            reservacion.habitacion = habitacion
            reservacion.calcular_totales()
            
            db.session.add(reservacion)
            db.session.commit()
            db.session.refresh(reservacion)
            
            flash(f'Reservación #{reservacion.ReservacionID} creada exitosamente. '
                  f'Total: {reservacion.total_formateado}', 'success')
            return redirect(url_for('reservacion.detalle', id=reservacion.ReservacionID))
            
        except ValueError as e:
            flash(f'Error en los datos: {str(e)}', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear reservación: {str(e)}', 'danger')
    
    # GET: Cargar datos para el formulario
    huespedes = Huesped.get_all()
    habitaciones = Habitacion.get_disponibles()
    
    return render_template('reserva/crear.html',
                           huespedes=huespedes,
                           habitaciones=habitaciones,
                           metodos_pago=Reservacion.METODOS_PAGO,
                           fecha_minima=date.today().isoformat())

#Detalle de la reservación
@reservacion_bp.route('/<int:id>')
def detalle(id):
    reservacion = Reservacion.get_by_id(id)
    if not reservacion:
        flash('Reservación no encontrada.', 'warning')
        return redirect(url_for('reservacion.lista'))
    
    # Obtener servicios disponibles para agregar
    servicios_disponibles = Servicio.get_disponibles()
    
    return render_template('reserva/detalle.html',
                           reservacion=reservacion,
                           servicios_disponibles=servicios_disponibles)

#Editar una reserva
@reservacion_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    reservacion = Reservacion.get_by_id(id)
    if not reservacion:
        flash('Reservación no encontrada.', 'warning')
        return redirect(url_for('reservacion.lista'))
    
    # Solo se pueden editar reservaciones pendientes o confirmadas
    if reservacion.Estado not in ['Pendiente', 'Confirmada']:
        flash('Solo se pueden editar reservaciones pendientes o confirmadas.', 'warning')
        return redirect(url_for('reservacion.detalle', id=id))
    
    if request.method == 'POST':
        try:
            habitacion_id = int(request.form['habitacion_id'])
            fecha_checkin = datetime.strptime(request.form['fecha_checkin'], '%Y-%m-%d').date()
            fecha_checkout = datetime.strptime(request.form['fecha_checkout'], '%Y-%m-%d').date()
            
            # Validaciones
            if fecha_checkin >= fecha_checkout:
                flash('La fecha de salida debe ser posterior a la entrada.', 'danger')
                return redirect(url_for('reservacion.editar', id=id))
            
            # Verificar disponibilidad (excluyendo esta reservación)
            if not Reservacion.verificar_disponibilidad(
                habitacion_id, fecha_checkin, fecha_checkout, excluir_reservacion_id=id
            ):
                flash('La habitación no está disponible en las fechas seleccionadas.', 'warning')
                return redirect(url_for('reservacion.editar', id=id))
            
            # Actualizar datos
            reservacion.HabitacionID = habitacion_id
            reservacion.FechaCheckIn = fecha_checkin
            reservacion.FechaCheckOut = fecha_checkout
            reservacion.NumeroAdultos = int(request.form.get('num_adultos', 1))
            reservacion.NumeroNinos = int(request.form.get('num_ninos', 0))
            reservacion.MetodoPago = request.form.get('metodo_pago', '') or None
            reservacion.Notas = request.form.get('notas', '').strip() or None
            
            # Recalcular costos
            reservacion.calcular_totales()
            
            db.session.commit()
            flash('Reservación actualizada exitosamente.', 'success')
            return redirect(url_for('reservacion.detalle', id=id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar: {str(e)}', 'danger')
    
    huespedes = Huesped.get_all()
    habitaciones = Habitacion.get_all()
    
    return render_template('reserva/editar.html',
                           reservacion=reservacion,
                           huespedes=huespedes,
                           habitaciones=habitaciones,
                           metodos_pago=Reservacion.METODOS_PAGO)

#Hacer el check in
@reservacion_bp.route('/<int:id>/checkin', methods=['POST'])
def checkin(id):
    reservacion = Reservacion.get_by_id(id)
    if not reservacion:
        flash('Reservación no encontrada.', 'warning')
        return redirect(url_for('reservacion.lista'))
    
    try:
        reservacion.realizar_checkin()
        flash(f'Check-in realizado exitosamente para la reservación #{id}.', 'success')
    except ValueError as e:
        flash(str(e), 'danger')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al realizar check-in: {str(e)}', 'danger')
    
    return redirect(url_for('reservacion.detalle', id=id))

#Hacer el check out
@reservacion_bp.route('/<int:id>/checkout', methods=['POST'])
def checkout(id):
    reservacion = Reservacion.get_by_id(id)
    if not reservacion:
        flash('Reservación no encontrada.', 'warning')
        return redirect(url_for('reservacion.lista'))
    
    try:
        reservacion.realizar_checkout()
        flash(f'Check-out realizado exitosamente. Total final: {reservacion.total_formateado}', 'success')
    except ValueError as e:
        flash(str(e), 'danger')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al realizar check-out: {str(e)}', 'danger')
    
    return redirect(url_for('reservacion.detalle', id=id))

#Cancelar reserva
@reservacion_bp.route('/<int:id>/cancelar', methods=['POST'])
def cancelar(id):
    reservacion = Reservacion.get_by_id(id)
    if not reservacion:
        flash('Reservación no encontrada.', 'warning')
        return redirect(url_for('reservacion.lista'))
    
    try:
        motivo = request.form.get('motivo', '')
        reservacion.cancelar(motivo)
        flash(f'Reservación #{id} cancelada exitosamente.', 'success')
    except ValueError as e:
        flash(str(e), 'danger')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al cancelar: {str(e)}', 'danger')
    
    return redirect(url_for('reservacion.detalle', id=id))

#Agregar servicio a la reserva
@reservacion_bp.route('/<int:id>/agregar-servicio', methods=['POST'])
def agregar_servicio(id):
    reservacion = Reservacion.get_by_id(id)
    if not reservacion:
        flash('Reservación no encontrada.', 'warning')
        return redirect(url_for('reservacion.lista'))
    
    if reservacion.Estado not in ['CheckIn', 'Confirmada']:
        flash('Solo se pueden agregar servicios a reservaciones activas.', 'warning')
        return redirect(url_for('reservacion.detalle', id=id))
    
    try:
        servicio_id = int(request.form['servicio_id'])
        cantidad = int(request.form.get('cantidad', 1))
        notas = request.form.get('notas', '').strip()
        
        reservacion.agregar_servicio(servicio_id, cantidad, notas or None)
        flash('Servicio agregado exitosamente.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al agregar servicio: {str(e)}', 'danger')
    
    return redirect(url_for('reservacion.detalle', id=id))

#Elimina los servicios de una reserva
@reservacion_bp.route('/<int:id>/eliminar-servicio/<int:servicio_id>', methods=['POST'])
def eliminar_servicio(id, servicio_id):
    servicio_reservacion = ServicioReservacion.get_by_id(servicio_id)
    if not servicio_reservacion or servicio_reservacion.ReservacionID != id:
        flash('Servicio no encontrado.', 'warning')
        return redirect(url_for('reservacion.detalle', id=id))
    
    try:
        servicio_reservacion.delete()
        
        # Recalcular totales
        reservacion = Reservacion.get_by_id(id)
        reservacion.calcular_totales()
        db.session.commit()
        
        flash('Servicio eliminado exitosamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar servicio: {str(e)}', 'danger')
    
    return redirect(url_for('reservacion.detalle', id=id))

#Generar factura
@reservacion_bp.route('/<int:id>/factura')
def factura(id):
    reservacion = Reservacion.get_by_id(id)
    if not reservacion:
        flash('Reservación no encontrada.', 'warning')
        return redirect(url_for('reservacion.lista'))
    
    return render_template('reserva/factura.html', reservacion=reservacion)

#Ver
# Verificar disponibilidad de una habitación
@reservacion_bp.route('/api/verificar-disponibilidad', methods=['POST'])
def api_verificar_disponibilidad():
    try:
        data = request.get_json()
        habitacion_id = int(data['habitacion_id'])
        fecha_inicio = datetime.strptime(data['fecha_inicio'], '%Y-%m-%d').date()
        fecha_fin = datetime.strptime(data['fecha_fin'], '%Y-%m-%d').date()
        excluir_id = data.get('excluir_id')
        
        disponible = Reservacion.verificar_disponibilidad(
            habitacion_id, fecha_inicio, fecha_fin, excluir_id
        )
        
        return jsonify({'disponible': disponible})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

#Precio estimado de la reserva
@reservacion_bp.route('/api/calcular-precio', methods=['POST'])
def api_calcular_precio():
    try:
        data = request.get_json()
        habitacion_id = int(data['habitacion_id'])
        fecha_inicio = datetime.strptime(data['fecha_inicio'], '%Y-%m-%d').date()
        fecha_fin = datetime.strptime(data['fecha_fin'], '%Y-%m-%d').date()
        
        # Crear reservación temporal para cálculo
        habitacion = Habitacion.get_by_id(habitacion_id)
        if not habitacion:
            return jsonify({'error': 'Habitación no encontrada'}), 404
        
        temp_reservacion = Reservacion(
            HabitacionID=habitacion_id,
            FechaCheckIn=fecha_inicio,
            FechaCheckOut=fecha_fin
        )
        temp_reservacion.habitacion = habitacion
        
        costo = temp_reservacion.calcular_costo_habitacion()
        noches = temp_reservacion.numero_noches
        
        return jsonify({
            'costo_habitacion': float(costo),
            'noches': noches,
            'precio_promedio_noche': float(costo / noches) if noches > 0 else 0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400
