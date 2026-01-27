from database import db
from sqlalchemy.orm import relationship
from datetime import datetime


class Servicio(db.Model):
    __tablename__ = 'Servicios'
    
    # Columnas
    ServicioID = db.Column(db.Integer, primary_key=True)
    NombreServicio = db.Column(db.String(100), nullable=False)
    Descripcion = db.Column(db.String(255))
    PrecioUnitario = db.Column(db.Numeric(10, 2), nullable=False)
    Categoria = db.Column(db.String(50), nullable=False)
    Disponible = db.Column(db.Boolean, default=True)
    FechaCreacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    servicios_reservacion = relationship('ServicioReservacion', back_populates='servicio', lazy='dynamic')
    
    # Categorías válidas
    CATEGORIAS = ['Alimentos', 'Bebidas', 'Spa', 'Lavandería', 'Transporte', 'Tours', 'Otros']
    
    def __repr__(self):
        return f"<Servicio {self.NombreServicio}>"
    
    def __str__(self):
        return self.NombreServicio
    
    @property
    def precio_formateado(self):
        return f"${self.PrecioUnitario:,.2f}"
    
    @property
    def icono_categoria(self):
        iconos = {
            'Alimentos': 'bi-egg-fried',
            'Bebidas': 'bi-cup-straw',
            'Spa': 'bi-flower1',
            'Lavandería': 'bi-basket3',
            'Transporte': 'bi-car-front',
            'Tours': 'bi-map',
            'Otros': 'bi-grid'
        }
        return iconos.get(self.Categoria, 'bi-grid')
    
    @property
    def clase_categoria(self):
        clases = {
            'Alimentos': 'warning',
            'Bebidas': 'info',
            'Spa': 'success',
            'Lavandería': 'primary',
            'Transporte': 'secondary',
            'Tours': 'danger',
            'Otros': 'dark'
        }
        return clases.get(self.Categoria, 'secondary')
    
    @property
    def veces_contratado(self):
        return self.servicios_reservacion.count()
    
    @property
    def ingreso_total(self):
        from sqlalchemy import func
        resultado = db.session.query(
            func.sum(ServicioReservacion.Subtotal)
        ).filter(
            ServicioReservacion.ServicioID == self.ServicioID
        ).scalar()
        return float(resultado) if resultado else 0.0
    
    def to_dict(self):
        return {
            'id': self.ServicioID,
            'nombre': self.NombreServicio,
            'descripcion': self.Descripcion,
            'precio': float(self.PrecioUnitario),
            'precio_formateado': self.precio_formateado,
            'categoria': self.Categoria,
            'disponible': self.Disponible,
            'icono': self.icono_categoria
        }
    
    # Métodos CRUD
    def save(self):
        db.session.add(self)
        db.session.commit()
        return self
    
    def delete(self):
        db.session.delete(self)
        db.session.commit()
    
    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)
    
    @classmethod
    def get_all(cls, solo_disponibles=False):
        query = cls.query
        if solo_disponibles:
            query = query.filter_by(Disponible=True)
        return query.order_by(cls.Categoria, cls.NombreServicio).all()
    
    @classmethod
    def get_por_categoria(cls, categoria, solo_disponibles=True):
        query = cls.query.filter_by(Categoria=categoria)
        if solo_disponibles:
            query = query.filter_by(Disponible=True)
        return query.order_by(cls.NombreServicio).all()
    
    @classmethod
    def get_disponibles(cls):
        return cls.query.filter_by(Disponible=True).order_by(cls.Categoria, cls.NombreServicio).all()
    
    @classmethod
    def buscar(cls, termino):
        return cls.query.filter(
            db.or_(
                cls.NombreServicio.ilike(f'%{termino}%'),
                cls.Descripcion.ilike(f'%{termino}%')
            )
        ).order_by(cls.NombreServicio).all()
    
    @classmethod
    def get_agrupados_por_categoria(cls, solo_disponibles=True):
        servicios = cls.get_all(solo_disponibles)
        agrupados = {}
        for servicio in servicios:
            if servicio.Categoria not in agrupados:
                agrupados[servicio.Categoria] = []
            agrupados[servicio.Categoria].append(servicio)
        return agrupados


# Importar para evitar errores de importación circular
from models.servicio_reservacion import ServicioReservacion
