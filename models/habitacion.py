from database import db
from sqlalchemy.orm import relationship
from datetime import datetime


class Habitacion(db.Model):
    __tablename__ = 'Habitaciones'
    
    # Columnas
    HabitacionID = db.Column(db.Integer, primary_key=True)
    NumeroHabitacion = db.Column(db.String(10), nullable=False, unique=True)
    TipoHabitacionID = db.Column(db.Integer, db.ForeignKey('TiposHabitacion.TipoHabitacionID'), nullable=False)
    Piso = db.Column(db.Integer, nullable=False)
    Vista = db.Column(db.String(50))
    Estado = db.Column(db.String(20), default='Disponible')
    Notas = db.Column(db.String(255))
    FechaCreacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    tipo_habitacion = relationship('TipoHabitacion', back_populates='habitaciones')
    reservaciones = relationship('Reservacion', back_populates='habitacion', lazy='dynamic')
    
    # Estados válidos
    ESTADOS = ['Disponible', 'Ocupada', 'Mantenimiento', 'Limpieza']
    
    def __repr__(self):
        return f"<Habitacion {self.NumeroHabitacion}>"
    
    def __str__(self):
        return f"Hab. {self.NumeroHabitacion} - {self.tipo_habitacion.NombreTipo if self.tipo_habitacion else 'Sin tipo'}"
    
    @property
    def nombre_completo(self):
        return f"{self.NumeroHabitacion} - {self.tipo_habitacion.NombreTipo}"
    
    @property
    def precio_base(self):
        if self.tipo_habitacion:
            return float(self.tipo_habitacion.PrecioBase)
        return 0.0
    
    @property
    def capacidad(self):
        if self.tipo_habitacion:
            return self.tipo_habitacion.CapacidadMaxima
        return 0
    
    @property
    def esta_disponible(self):
        return self.Estado == 'Disponible'
    
    @property
    def clase_estado(self):
        clases = {
            'Disponible': 'success',
            'Ocupada': 'danger',
            'Mantenimiento': 'warning',
            'Limpieza': 'info'
        }
        return clases.get(self.Estado, 'secondary')
    
    def to_dict(self):
        return {
            'id': self.HabitacionID,
            'numero': self.NumeroHabitacion,
            'tipo_id': self.TipoHabitacionID,
            'tipo_nombre': self.tipo_habitacion.NombreTipo if self.tipo_habitacion else None,
            'piso': self.Piso,
            'vista': self.Vista,
            'estado': self.Estado,
            'precio_base': self.precio_base,
            'capacidad': self.capacidad,
            'notas': self.Notas
        }
    
    def cambiar_estado(self, nuevo_estado):
        if nuevo_estado in self.ESTADOS:
            self.Estado = nuevo_estado
            db.session.commit()
            return True
        return False
    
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
    def get_by_numero(cls, numero):
        return cls.query.filter_by(NumeroHabitacion=numero).first()
    
    @classmethod
    def get_all(cls):
        return cls.query.order_by(cls.NumeroHabitacion).all()
    
    @classmethod
    def get_disponibles(cls):
        return cls.query.filter_by(Estado='Disponible').order_by(cls.NumeroHabitacion).all()
    
    @classmethod
    def get_por_tipo(cls, tipo_id):
        return cls.query.filter_by(TipoHabitacionID=tipo_id).order_by(cls.NumeroHabitacion).all()
    
    @classmethod
    def get_por_piso(cls, piso):
        return cls.query.filter_by(Piso=piso).order_by(cls.NumeroHabitacion).all()
    
    @classmethod
    def get_por_estado(cls, estado):
        return cls.query.filter_by(Estado=estado).order_by(cls.NumeroHabitacion).all()
    
    @classmethod
    def buscar(cls, termino):
        return cls.query.filter(
            db.or_(
                cls.NumeroHabitacion.ilike(f'%{termino}%'),
                cls.Notas.ilike(f'%{termino}%')
            )
        ).order_by(cls.NumeroHabitacion).all()
