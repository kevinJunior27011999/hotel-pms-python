
from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import db
from models import Huesped, Reservacion

# Blueprint
huesped_bp = Blueprint('huesped', __name__, url_prefix='/huespedes')


@huesped_bp.route('/')
def lista():
    busqueda = request.args.get('buscar', '')
    
    if busqueda:
        huespedes = Huesped.buscar(busqueda)
        flash(f'Se encontraron {len(huespedes)} resultados para "{busqueda}"', 'info')
    else:
        huespedes = Huesped.get_all()
    
    return render_template('huesped/lista.html', 
                           huespedes=huespedes, 
                           busqueda=busqueda)


@huesped_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    if request.method == 'POST':
        try:
            # Validar email único
            email = request.form['email'].strip()
            if Huesped.existe_email(email):
                flash('Ya existe un huésped con ese email.', 'danger')
                return redirect(url_for('huesped.nuevo'))
            
            # Crear nuevo huésped
            huesped = Huesped(
                Nombre=request.form['nombre'].strip(),
                Apellido=request.form['apellido'].strip(),
                Email=email,
                Telefono=request.form.get('telefono', '').strip() or None,
                DocumentoIdentidad=request.form['documento'].strip(),
                TipoDocumento=request.form.get('tipo_documento', 'Cédula'),
                Direccion=request.form.get('direccion', '').strip() or None,
                Ciudad=request.form.get('ciudad', '').strip() or None,
                Pais=request.form.get('pais', 'República Dominicana').strip(),
                FechaNacimiento=request.form.get('fecha_nacimiento') or None,
                Notas=request.form.get('notas', '').strip() or None
            )
            
            huesped.save()
            flash(f'Huésped {huesped.nombre_completo} creado exitosamente.', 'success')
            return redirect(url_for('huesped.detalle', id=huesped.HuespedID))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear huésped: {str(e)}', 'danger')
            return redirect(url_for('huesped.nuevo'))
    
    return render_template('huesped/nuevo.html', 
                           tipos_documento=Huesped.TIPOS_DOCUMENTO)

#Buscar huesped
@huesped_bp.route('/<int:id>')
def detalle(id):
    huesped = Huesped.get_by_id(id)
    if not huesped:
        flash('Huésped no encontrado.', 'warning')
        return redirect(url_for('huesped.lista'))

    # Obtendremos las últimas 10 reservaciones
    reservaciones = huesped.reservaciones.order_by(Reservacion.FechaCheckIn.desc()).limit(10).all()

    return render_template(
        'huesped/detalle.html',
        huesped=huesped,
        reservaciones=reservaciones  
    )


#Editar huesped
@huesped_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    huesped = Huesped.get_by_id(id)
    if not huesped:
        flash('Huésped no encontrado.', 'warning')
        return redirect(url_for('huesped.lista'))
    
    if request.method == 'POST':
        try:
            # Validar email único (excluyendo el actual)
            email = request.form['email'].strip()
            if Huesped.existe_email(email, excluir_id=id):
                flash('Ya existe otro huésped con ese email.', 'danger')
                return redirect(url_for('huesped.editar', id=id))
            
            # Actualizar datos
            huesped.Nombre = request.form['nombre'].strip()
            huesped.Apellido = request.form['apellido'].strip()
            huesped.Email = email
            huesped.Telefono = request.form.get('telefono', '').strip() or None
            huesped.DocumentoIdentidad = request.form['documento'].strip()
            huesped.TipoDocumento = request.form.get('tipo_documento', 'Cédula')
            huesped.Direccion = request.form.get('direccion', '').strip() or None
            huesped.Ciudad = request.form.get('ciudad', '').strip() or None
            huesped.Pais = request.form.get('pais', 'República Dominicana').strip()
            huesped.FechaNacimiento = request.form.get('fecha_nacimiento') or None
            huesped.Notas = request.form.get('notas', '').strip() or None
            
            db.session.commit()
            flash(f'Huésped {huesped.nombre_completo} actualizado exitosamente.', 'success')
            return redirect(url_for('huesped.detalle', id=id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar huésped: {str(e)}', 'danger')
    
    return render_template('huesped/editar.html', 
                           huesped=huesped,
                           tipos_documento=Huesped.TIPOS_DOCUMENTO)

#Eliminar huésped 
@huesped_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    huesped = Huesped.get_by_id(id)
    if not huesped:
        flash('Huésped no encontrado.', 'warning')
        return redirect(url_for('huesped.lista'))
    
    try:
        # Verificar si tiene reservaciones activas
        if huesped.reservaciones_activas:
            flash('No se puede eliminar el huésped porque tiene reservaciones activas.', 'danger')
            return redirect(url_for('huesped.detalle', id=id))
        
        nombre = huesped.nombre_completo
        huesped.delete()  # Soft delete
        flash(f'Huésped {nombre} eliminado exitosamente.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar huésped: {str(e)}', 'danger')
    
    return redirect(url_for('huesped.lista'))

#Historial de reservaciones de los huespedes
@huesped_bp.route('/<int:id>/reservaciones')
def reservaciones(id):
    huesped = Huesped.get_by_id(id)
    if not huesped:
        flash('Huésped no encontrado.', 'warning')
        return redirect(url_for('huesped.lista'))
    
    from models import Reservacion
    reservaciones = Reservacion.get_por_huesped(id)
    
    return render_template('huesped/reservaciones.html', 
                           huesped=huesped,
                           reservaciones=reservaciones)
