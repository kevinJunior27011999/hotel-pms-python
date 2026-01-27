from database import db
from sqlalchemy.orm import relationship
from datetime import datetime


class TipoHabitacion(db.Model):
    __tablename__ = 'TiposHabitacion'
    
    # Columnas
    TipoHabitacionID = db.Column(db.Integer, primary_key=True)
    NombreTipo = db.Column(db.String(50), nullable=False, unique=True)
    Descripcion = db.Column(db.String(255))
    PrecioBase = db.Column(db.Numeric(10, 2), nullable=False)
    CapacidadMaxima = db.Column(db.Integer, nullable=False)
    Amenidades = db.Column(db.String(500))
    FechaCreacion = db.Column(db.DateTime, default=datetime.utcnow)
    Activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    habitaciones = relationship('Habitacion', back_populates='tipo_habitacion', lazy='dynamic')
    tarifas_estacionales = relationship('TarifaEstacional', back_populates='tipo_habitacion', lazy='dynamic')
    
    def __repr__(self):
        return f"<TipoHabitacion {self.NombreTipo}>"
    
    def __str__(self):
        return self.NombreTipo
    
    @property
    def precio_formateado(self):
        return f"${self.PrecioBase:,.2f}"
    
    @property
    def amenidades_lista(self):
        if self.Amenidades:
            return [a.strip() for a in self.Amenidades.split(',')]
        return []
    
    @property
    def total_habitaciones(self):
        return self.habitaciones.count()
    
    @property
    def habitaciones_disponibles(self):
        return self.habitaciones.filter_by(Estado='Disponible').count()
    
    def to_dict(self):
        return {
            'id': self.TipoHabitacionID,
            'nombre': self.NombreTipo,
            'descripcion': self.Descripcion,
            'precio_base': float(self.PrecioBase),
            'capacidad_maxima': self.CapacidadMaxima,
            'amenidades': self.amenidades_lista,
            'activo': self.Activo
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
    def get_all(cls, solo_activos=True):
        query = cls.query
        if solo_activos:
            query = query.filter_by(Activo=True)
        return query.order_by(cls.PrecioBase).all()
    
    @classmethod
    def get_by_nombre(cls, nombre):
        return cls.query.filter_by(NombreTipo=nombre).first()
