from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import db
from models import TipoHabitacion

# Crear Blueprint
tipo_habitacion_bp = Blueprint('tipo_habitacion', __name__, url_prefix='/tipos-habitacion')

#Lista tipos de habitación
@tipo_habitacion_bp.route('/')
def lista():
    tipos = TipoHabitacion.get_all(solo_activos=False)
    return render_template('tipo_habitacion/lista.html', tipos=tipos)

#Crear tipo de habitación
@tipo_habitacion_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    if request.method == 'POST':
        try:
            # Validar nombre único
            nombre = request.form['nombre'].strip()
            if TipoHabitacion.get_by_nombre(nombre):
                flash('Ya existe un tipo de habitación con ese nombre.', 'danger')
                return redirect(url_for('tipo_habitacion.nuevo'))
            
            # Crear nuevo tipo
            tipo = TipoHabitacion(
                NombreTipo=nombre,
                Descripcion=request.form.get('descripcion', '').strip() or None,
                PrecioBase=float(request.form['precio_base']),
                CapacidadMaxima=int(request.form['capacidad']),
                Amenidades=request.form.get('amenidades', '').strip() or None,
                Activo=True
            )
            
            tipo.save()
            flash(f'Tipo de habitación "{tipo.NombreTipo}" creado exitosamente.', 'success')
            return redirect(url_for('tipo_habitacion.detalle', id=tipo.TipoHabitacionID))
            
        except ValueError as e:
            flash(f'Error en los datos: {str(e)}', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear tipo de habitación: {str(e)}', 'danger')
    
    return render_template('tipo_habitacion/nuevo.html')

#Detalle del tipo de habitación
@tipo_habitacion_bp.route('/<int:id>')
def detalle(id):
    tipo = TipoHabitacion.get_by_id(id)
    if not tipo:
        flash('Tipo de habitación no encontrado.', 'warning')
        return redirect(url_for('tipo_habitacion.lista'))
    
    return render_template('tipo_habitacion/detalle.html', tipo=tipo)

#Editar tipos de habitación
@tipo_habitacion_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    tipo = TipoHabitacion.get_by_id(id)
    if not tipo:
        flash('Tipo de habitación no encontrado.', 'warning')
        return redirect(url_for('tipo_habitacion.lista'))
    
    if request.method == 'POST':
        try:
            # Validar nombre único
            nombre = request.form['nombre'].strip()
            existente = TipoHabitacion.get_by_nombre(nombre)
            if existente and existente.TipoHabitacionID != id:
                flash('Ya existe otro tipo de habitación con ese nombre.', 'danger')
                return redirect(url_for('tipo_habitacion.editar', id=id))
            
            # Actualizar datos
            tipo.NombreTipo = nombre
            tipo.Descripcion = request.form.get('descripcion', '').strip() or None
            tipo.PrecioBase = float(request.form['precio_base'])
            tipo.CapacidadMaxima = int(request.form['capacidad'])
            tipo.Amenidades = request.form.get('amenidades', '').strip() or None
            tipo.Activo = 'activo' in request.form
            
            db.session.commit()
            flash(f'Tipo de habitación "{tipo.NombreTipo}" actualizado exitosamente.', 'success')
            return redirect(url_for('tipo_habitacion.detalle', id=id))
            
        except ValueError as e:
            flash(f'Error en los datos: {str(e)}', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar: {str(e)}', 'danger')
    
    return render_template('tipo_habitacion/editar.html', tipo=tipo)

#Elimina un tipo de habitación
@tipo_habitacion_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    tipo = TipoHabitacion.get_by_id(id)
    if not tipo:
        flash('Tipo de habitación no encontrado.', 'warning')
        return redirect(url_for('tipo_habitacion.lista'))
    
    try:
        # Verificar si tiene habitaciones asociadas
        if tipo.total_habitaciones > 0:
            flash('No se puede eliminar el tipo porque tiene habitaciones asociadas.', 'danger')
            return redirect(url_for('tipo_habitacion.detalle', id=id))
        
        nombre = tipo.NombreTipo
        tipo.delete()
        flash(f'Tipo de habitación "{nombre}" eliminado exitosamente.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar: {str(e)}', 'danger')
    
    return redirect(url_for('tipo_habitacion.lista'))
