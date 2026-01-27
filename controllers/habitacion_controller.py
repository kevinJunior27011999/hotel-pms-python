
from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import db
from models import Habitacion, TipoHabitacion

# Crear Blueprint
habitacion_bp = Blueprint('habitacion', __name__, url_prefix='/habitaciones')


@habitacion_bp.route('/')
def lista():
   
    # Obtener parámetros de filtro
    estado = request.args.get('estado', '')
    tipo = request.args.get('tipo', '')
    piso = request.args.get('piso', '')
    busqueda = request.args.get('buscar', '')
    
    # Construir query base
    query = Habitacion.query
    
    # Aplicar filtros
    if estado:
        query = query.filter_by(Estado=estado)
    if tipo:
        query = query.filter_by(TipoHabitacionID=int(tipo))
    if piso:
        query = query.filter_by(Piso=int(piso))
    if busqueda:
        query = query.filter(
            db.or_(
                Habitacion.NumeroHabitacion.ilike(f'%{busqueda}%'),
                Habitacion.Notas.ilike(f'%{busqueda}%')
            )
        )
    
    habitaciones = query.order_by(Habitacion.NumeroHabitacion).all()
    
    # Datos para filtros
    tipos = TipoHabitacion.get_all()
    pisos = db.session.query(Habitacion.Piso).distinct().order_by(Habitacion.Piso).all()
    pisos = [p[0] for p in pisos]
    
    return render_template('habitacion/lista.html',
                           habitaciones=habitaciones,
                           tipos=tipos,
                           pisos=pisos,
                           estados=Habitacion.ESTADOS,
                           filtro_estado=estado,
                           filtro_tipo=tipo,
                           filtro_piso=piso,
                           busqueda=busqueda)


@habitacion_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    if request.method == 'POST':
        try:
            # Validar número único
            numero = request.form['numero'].strip()
            if Habitacion.get_by_numero(numero):
                flash('Ya existe una habitación con ese número.', 'danger')
                return redirect(url_for('habitacion.nuevo'))
            
            # Crear nueva habitación
            habitacion = Habitacion(
                NumeroHabitacion=numero,
                TipoHabitacionID=int(request.form['tipo_habitacion']),
                Piso=int(request.form['piso']),
                Vista=request.form.get('vista', '').strip() or None,
                Estado=request.form.get('estado', 'Disponible'),
                Notas=request.form.get('notas', '').strip() or None
            )
            
            habitacion.save()
            flash(f'Habitación {habitacion.NumeroHabitacion} creada exitosamente.', 'success')
            return redirect(url_for('habitacion.detalle', id=habitacion.HabitacionID))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear habitación: {str(e)}', 'danger')
            return redirect(url_for('habitacion.nuevo'))
    
    tipos = TipoHabitacion.get_all()
    return render_template('habitacion/nuevo.html',
                           tipos=tipos,
                           estados=Habitacion.ESTADOS)

#Buscar habitaciones
@habitacion_bp.route('/<int:id>')
def detalle(id):
    habitacion = Habitacion.get_by_id(id)
    if not habitacion:
        flash('Habitación no encontrada.', 'warning')
        return redirect(url_for('habitacion.lista'))
    
    # Obtener reservaciones de la habitación
    from models import Reservacion
    reservaciones = Reservacion.get_por_habitacion(id)[:10]  # Últimas 10
    
    return render_template('habitacion/detalle.html',
                           habitacion=habitacion,
                           reservaciones=reservaciones)

#Editar habitaciones
@habitacion_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    habitacion = Habitacion.get_by_id(id)
    if not habitacion:
        flash('Habitación no encontrada.', 'warning')
        return redirect(url_for('habitacion.lista'))
    
    if request.method == 'POST':
        try:
            # Validar número único sin incluir el actual
            numero = request.form['numero'].strip()
            existente = Habitacion.get_by_numero(numero)
            if existente and existente.HabitacionID != id:
                flash('Ya existe otra habitación con ese número.', 'danger')
                return redirect(url_for('habitacion.editar', id=id))
            
            # Actualizar datos
            habitacion.NumeroHabitacion = numero
            habitacion.TipoHabitacionID = int(request.form['tipo_habitacion'])
            habitacion.Piso = int(request.form['piso'])
            habitacion.Vista = request.form.get('vista', '').strip() or None
            habitacion.Estado = request.form.get('estado', 'Disponible')
            habitacion.Notas = request.form.get('notas', '').strip() or None
            
            db.session.commit()
            flash(f'Habitación {habitacion.NumeroHabitacion} actualizada exitosamente.', 'success')
            return redirect(url_for('habitacion.detalle', id=id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar habitación: {str(e)}', 'danger')
    
    tipos = TipoHabitacion.get_all()
    return render_template('habitacion/editar.html',
                           habitacion=habitacion,
                           tipos=tipos,
                           estados=Habitacion.ESTADOS)


@habitacion_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    habitacion = Habitacion.get_by_id(id)
    if not habitacion:
        flash('Habitación no encontrada.', 'warning')
        return redirect(url_for('habitacion.lista'))
    
    try:
        # Verificar si tiene reservaciones activas
        from models import Reservacion
        reservaciones_activas = Reservacion.query.filter(
            Reservacion.HabitacionID == id,
            Reservacion.Estado.in_(['Pendiente', 'Confirmada', 'CheckIn'])
        ).count()
        
        if reservaciones_activas > 0:
            flash('No se puede eliminar la habitación porque tiene reservaciones activas.', 'danger')
            return redirect(url_for('habitacion.detalle', id=id))
        
        numero = habitacion.NumeroHabitacion
        habitacion.delete()
        flash(f'Habitación {numero} eliminada exitosamente.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar habitación: {str(e)}', 'danger')
    
    return redirect(url_for('habitacion.lista'))


@habitacion_bp.route('/<int:id>/cambiar-estado', methods=['POST'])
def cambiar_estado(id):
    habitacion = Habitacion.get_by_id(id)
    if not habitacion:
        flash('Habitación no encontrada.', 'warning')
        return redirect(url_for('habitacion.lista'))
    
    nuevo_estado = request.form.get('estado')
    if nuevo_estado and nuevo_estado in Habitacion.ESTADOS:
        try:
            habitacion.cambiar_estado(nuevo_estado)
            flash(f'Estado de habitación {habitacion.NumeroHabitacion} cambiado a {nuevo_estado}.', 'success')
        except Exception as e:
            flash(f'Error al cambiar estado: {str(e)}', 'danger')
    else:
        flash('Estado no válido.', 'danger')
    
    return redirect(url_for('habitacion.detalle', id=id))


@habitacion_bp.route('/disponibles')
def disponibles():
    habitaciones = Habitacion.get_disponibles()
    tipos = TipoHabitacion.get_all()
    
    return render_template('habitacion/disponibles.html',
                           habitaciones=habitaciones,
                           tipos=tipos)


@habitacion_bp.route('/mapa')
def mapa():
    habitaciones = Habitacion.get_all()
    
    # Agrupar por piso
    por_piso = {}
    for hab in habitaciones:
        if hab.Piso not in por_piso:
            por_piso[hab.Piso] = []
        por_piso[hab.Piso].append(hab)
    
    # Ordenar por número dentro de cada piso
    for piso in por_piso:
        por_piso[piso].sort(key=lambda h: h.NumeroHabitacion)
    
    return render_template('habitacion/mapa.html',
                           habitaciones_por_piso=por_piso)
