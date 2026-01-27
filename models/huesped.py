from database import db
from sqlalchemy.orm import relationship
from datetime import datetime, date


class Huesped(db.Model):
    __tablename__ = 'Huespedes'
    
    # Columnas
    HuespedID = db.Column(db.Integer, primary_key=True)
    Nombre = db.Column(db.String(100), nullable=False)
    Apellido = db.Column(db.String(100), nullable=False)
    Email = db.Column(db.String(150), nullable=False, unique=True)
    Telefono = db.Column(db.String(20))
    DocumentoIdentidad = db.Column(db.String(50), nullable=False)
    TipoDocumento = db.Column(db.String(30), default='Cédula')
    Direccion = db.Column(db.String(200))
    Ciudad = db.Column(db.String(100))
    Pais = db.Column(db.String(100), default='República Dominicana')
    FechaNacimiento = db.Column(db.Date)
    Notas = db.Column(db.String(500))
    FechaRegistro = db.Column(db.DateTime, default=datetime.utcnow)
    Activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    reservaciones = relationship('Reservacion', back_populates='huesped', lazy='dynamic')
    
    # Tipos de documento válidos
    TIPOS_DOCUMENTO = ['Cédula', 'Pasaporte', 'Licencia', 'Otro']
    
    def __repr__(self):
        return f"<Huesped {self.nombre_completo}>"
    
    def __str__(self):
        return self.nombre_completo
    
    @property
    def nombre_completo(self):
        return f"{self.Nombre} {self.Apellido}"
    
    @property
    def nombre_formal(self):
        return f"{self.Apellido}, {self.Nombre}"
    
    @property
    def edad(self):
        if self.FechaNacimiento:
            hoy = date.today()
            edad = hoy.year - self.FechaNacimiento.year
            if (hoy.month, hoy.day) < (self.FechaNacimiento.month, self.FechaNacimiento.day):
                edad -= 1
            return edad
        return None
    
    @property
    def es_mayor_edad(self):
        edad = self.edad
        return edad >= 18 if edad else True
    
    @property
    def total_reservaciones(self):
        return self.reservaciones.count()
    
    @property
    def reservaciones_activas(self):
        return self.reservaciones.filter(
            Reservacion.Estado.in_(['Pendiente', 'Confirmada', 'CheckIn'])
        ).all()
    
    def to_dict(self):
        return {
            'id': self.HuespedID,
            'nombre': self.Nombre,
            'apellido': self.Apellido,
            'nombre_completo': self.nombre_completo,
            'email': self.Email,
            'telefono': self.Telefono,
            'documento': self.DocumentoIdentidad,
            'tipo_documento': self.TipoDocumento,
            'direccion': self.Direccion,
            'ciudad': self.Ciudad,
            'pais': self.Pais,
            'fecha_nacimiento': self.FechaNacimiento.isoformat() if self.FechaNacimiento else None,
            'edad': self.edad,
            'notas': self.Notas,
            'activo': self.Activo,
            'total_reservaciones': self.total_reservaciones
        }
    
    # Métodos CRUD
    def save(self):
        db.session.add(self)
        db.session.commit()
        return self
    
    def delete(self):
        self.Activo = False
        db.session.commit()
    
    def hard_delete(self):
        db.session.delete(self)
        db.session.commit()
    
    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)
    
    @classmethod
    def get_by_email(cls, email):
        return cls.query.filter_by(Email=email).first()
    
    @classmethod
    def get_by_documento(cls, documento):
        return cls.query.filter_by(DocumentoIdentidad=documento).first()
    
    @classmethod
    def get_all(cls, solo_activos=True):
        query = cls.query
        if solo_activos:
            query = query.filter_by(Activo=True)
        return query.order_by(cls.Apellido, cls.Nombre).all()
    
    @classmethod
    def buscar(cls, termino, solo_activos=True):
        query = cls.query.filter(
            db.or_(
                cls.Nombre.ilike(f'%{termino}%'),
                cls.Apellido.ilike(f'%{termino}%'),
                cls.Email.ilike(f'%{termino}%'),
                cls.DocumentoIdentidad.ilike(f'%{termino}%')
            )
        )
        if solo_activos:
            query = query.filter_by(Activo=True)
        return query.order_by(cls.Apellido, cls.Nombre).all()
    
    @classmethod
    def get_por_pais(cls, pais):
        return cls.query.filter_by(Pais=pais, Activo=True).order_by(cls.Apellido).all()
    
    @classmethod
    def existe_email(cls, email, excluir_id=None):
        query = cls.query.filter_by(Email=email)
        if excluir_id:
            query = query.filter(cls.HuespedID != excluir_id)
        return query.first() is not None


# Importar Reservacion para evitar errores de importación circular
from models.reservacion import Reservacion
