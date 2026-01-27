from database import db
from sqlalchemy.orm import relationship
from datetime import datetime, date


class TarifaEstacional(db.Model):
    __tablename__ = 'TarifasEstacionales'
    
    # Columnas
    TarifaID = db.Column(db.Integer, primary_key=True)
    NombreTemporada = db.Column(db.String(50), nullable=False)
    FechaInicio = db.Column(db.Date, nullable=False)
    FechaFin = db.Column(db.Date, nullable=False)
    Multiplicador = db.Column(db.Numeric(3, 2), nullable=False, default=1.00)
    TipoHabitacionID = db.Column(db.Integer, db.ForeignKey('TiposHabitacion.TipoHabitacionID'), nullable=True)
    Descripcion = db.Column(db.String(255))
    Activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    tipo_habitacion = relationship('TipoHabitacion', back_populates='tarifas_estacionales')
    
    def __repr__(self):
        return f"<TarifaEstacional {self.NombreTemporada}>"
    
    def __str__(self):
        return f"{self.NombreTemporada} ({self.multiplicador_porcentaje})"
    
    @property
    def multiplicador_porcentaje(self):
        multiplicador = float(self.Multiplicador)
        if multiplicador > 1:
            return f"+{(multiplicador - 1) * 100:.0f}%"
        elif multiplicador < 1:
            return f"-{(1 - multiplicador) * 100:.0f}%"
        return "0%"
    
    @property
    def es_descuento(self):
        return float(self.Multiplicador) < 1.0
    
    @property
    def es_incremento(self):
        return float(self.Multiplicador) > 1.0
    
    @property
    def duracion_dias(self):
        return (self.FechaFin - self.FechaInicio).days + 1
    
    @property
    def esta_vigente(self):
        hoy = date.today()
        return self.Activo and self.FechaInicio <= hoy <= self.FechaFin
    
    @property
    def aplica_a_todos(self):
        return self.TipoHabitacionID is None
    
    @property
    def tipo_aplicacion(self):
        if self.tipo_habitacion:
            return self.tipo_habitacion.NombreTipo
        return "Todos los tipos"
    
    @property
    def clase_multiplicador(self):
        if self.es_descuento:
            return 'success'
        elif self.es_incremento:
            return 'danger'
        return 'secondary'
    
    def aplica_a_fecha(self, fecha):
        return self.Activo and self.FechaInicio <= fecha <= self.FechaFin
    
    def to_dict(self):
        return {
            'id': self.TarifaID,
            'nombre': self.NombreTemporada,
            'fecha_inicio': self.FechaInicio.isoformat(),
            'fecha_fin': self.FechaFin.isoformat(),
            'multiplicador': float(self.Multiplicador),
            'multiplicador_porcentaje': self.multiplicador_porcentaje,
            'tipo_habitacion_id': self.TipoHabitacionID,
            'tipo_aplicacion': self.tipo_aplicacion,
            'descripcion': self.Descripcion,
            'activo': self.Activo,
            'vigente': self.esta_vigente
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
    def get_all(cls, solo_activas=True):
        query = cls.query
        if solo_activas:
            query = query.filter_by(Activo=True)
        return query.order_by(cls.FechaInicio).all()
    
    @classmethod
    def get_vigentes(cls):
        hoy = date.today()
        return cls.query.filter(
            cls.Activo == True,
            cls.FechaInicio <= hoy,
            cls.FechaFin >= hoy
        ).all()
    
    @classmethod
    def get_para_fecha(cls, fecha, tipo_habitacion_id=None):
        query = cls.query.filter(
            cls.Activo == True,
            cls.FechaInicio <= fecha,
            cls.FechaFin >= fecha
        )
        
        if tipo_habitacion_id:
            # Buscar tarifa específica primero
            tarifa_especifica = query.filter(
                cls.TipoHabitacionID == tipo_habitacion_id
            ).first()
            
            if tarifa_especifica:
                return tarifa_especifica
        
        # Si no hay específica, buscar general
        return query.filter(cls.TipoHabitacionID == None).first()
    
    @classmethod
    def get_multiplicador_para_fecha(cls, fecha, tipo_habitacion_id=None):
        tarifa = cls.get_para_fecha(fecha, tipo_habitacion_id)
        if tarifa:
            return float(tarifa.Multiplicador)
        return 1.0
    
    @classmethod
    def get_por_tipo_habitacion(cls, tipo_id):
        return cls.query.filter(
            db.or_(
                cls.TipoHabitacionID == tipo_id,
                cls.TipoHabitacionID == None
            ),
            cls.Activo == True
        ).order_by(cls.FechaInicio).all()
