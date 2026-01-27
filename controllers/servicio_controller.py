from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import db
from models import Servicio

# Crear Blueprint
servicio_bp = Blueprint('servicio', __name__, url_prefix='/servicios')

#Lista de los servicios
@servicio_bp.route('/')
def lista():
    categoria = request.args.get('categoria', '')
    busqueda = request.args.get('buscar', '')
    
    query = Servicio.query
    
    if categoria:
        query = query.filter_by(Categoria=categoria)
    
    if busqueda:
        query = query.filter(
            db.or_(
                Servicio.NombreServicio.ilike(f'%{busqueda}%'),
                Servicio.Descripcion.ilike(f'%{busqueda}%')
            )
        )
    
    servicios = query.order_by(Servicio.Categoria, Servicio.NombreServicio).all()
    
    return render_template('servicio/lista.html',
                           servicios=servicios,
                           categorias=Servicio.CATEGORIAS,
                           filtro_categoria=categoria,
                           busqueda=busqueda)

#Crear un nuevo servicio
@servicio_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    if request.method == 'POST':
        try:
            servicio = Servicio(
                NombreServicio=request.form['nombre'].strip(),
                Descripcion=request.form.get('descripcion', '').strip() or None,
                PrecioUnitario=float(request.form['precio']),
                Categoria=request.form['categoria'],
                Disponible='disponible' in request.form
            )
            
            servicio.save()
            flash(f'Servicio "{servicio.NombreServicio}" creado exitosamente.', 'success')
            return redirect(url_for('servicio.detalle', id=servicio.ServicioID))
            
        except ValueError as e:
            flash(f'Error en los datos: {str(e)}', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear servicio: {str(e)}', 'danger')
    
    return render_template('servicio/nuevo.html',
                           categorias=Servicio.CATEGORIAS)

#Detalle de un servicio
@servicio_bp.route('/<int:id>')
def detalle(id):
    servicio = Servicio.get_by_id(id)
    if not servicio:
        flash('Servicio no encontrado.', 'warning')
        return redirect(url_for('servicio.lista'))
    
    return render_template('servicio/detalle.html', servicio=servicio)

#Editar un servicio
@servicio_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    servicio = Servicio.get_by_id(id)
    if not servicio:
        flash('Servicio no encontrado.', 'warning')
        return redirect(url_for('servicio.lista'))
    
    if request.method == 'POST':
        try:
            servicio.NombreServicio = request.form['nombre'].strip()
            servicio.Descripcion = request.form.get('descripcion', '').strip() or None
            servicio.PrecioUnitario = float(request.form['precio'])
            servicio.Categoria = request.form['categoria']
            servicio.Disponible = 'disponible' in request.form
            
            db.session.commit()
            flash(f'Servicio "{servicio.NombreServicio}" actualizado exitosamente.', 'success')
            return redirect(url_for('servicio.detalle', id=id))
            
        except ValueError as e:
            flash(f'Error en los datos: {str(e)}', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar: {str(e)}', 'danger')
    
    return render_template('servicio/editar.html',
                           servicio=servicio,
                           categorias=Servicio.CATEGORIAS)

#Eliminar el servicio
@servicio_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    servicio = Servicio.get_by_id(id)
    if not servicio:
        flash('Servicio no encontrado.', 'warning')
        return redirect(url_for('servicio.lista'))
    
    try:
        # Verificar si tiene consumos asociados
        if servicio.veces_contratado > 0:
            flash('No se puede eliminar el servicio porque tiene consumos registrados. '
                  'Considere marcarlo como no disponible.', 'danger')
            return redirect(url_for('servicio.detalle', id=id))
        
        nombre = servicio.NombreServicio
        servicio.delete()
        flash(f'Servicio "{nombre}" eliminado exitosamente.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar: {str(e)}', 'danger')
    
    return redirect(url_for('servicio.lista'))

#Ver catalogo de servicios
@servicio_bp.route('/catalogo')
def catalogo():
    servicios_por_categoria = Servicio.get_agrupados_por_categoria(solo_disponibles=True)
    
    return render_template('servicio/catalogo.html',
                           servicios_por_categoria=servicios_por_categoria)
