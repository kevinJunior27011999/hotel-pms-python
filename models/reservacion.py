from database import db
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy import and_, or_
from datetime import datetime, date, timedelta


class Reservacion(db.Model):
    __tablename__ = 'Reservaciones'
    
    # Columnas
    ReservacionID = db.Column(db.Integer, primary_key=True)
    HuespedID = db.Column(db.Integer, db.ForeignKey('Huespedes.HuespedID'), nullable=False)
    HabitacionID = db.Column(db.Integer, db.ForeignKey('Habitaciones.HabitacionID'), nullable=False)
    FechaCheckIn = db.Column(db.Date, nullable=False)
    FechaCheckOut = db.Column(db.Date, nullable=False)
    NumeroAdultos = db.Column(db.Integer, nullable=False, default=1)
    NumeroNinos = db.Column(db.Integer, default=0)
    CostoHabitacion = db.Column(db.Numeric(12, 2), nullable=False, default=0.00)
    CostoServicios = db.Column(db.Numeric(12, 2), default=0.00)
    Impuestos = db.Column(db.Numeric(12, 2), default=0.00)
    Total = db.Column(db.Numeric(12, 2), default=0.00)
    Estado = db.Column(db.String(20), nullable=False, default='Confirmada')
    MetodoPago = db.Column(db.String(50))
    Notas = db.Column(db.String(500))
    FechaCreacion = db.Column(db.DateTime, default=datetime.utcnow)
    FechaModificacion = db.Column(db.DateTime)
    
    # Relaciones
    huesped = relationship('Huesped', back_populates='reservaciones')
    habitacion = relationship('Habitacion', back_populates='reservaciones')
    servicios_contratados = relationship('ServicioReservacion', back_populates='reservacion', 
                                         cascade='all, delete-orphan', lazy='dynamic')
    
    # Estados válidos
    ESTADOS = ['Pendiente', 'Confirmada', 'CheckIn', 'CheckOut', 'Cancelada', 'NoShow']
    
    # Métodos de pago válidos
    METODOS_PAGO = ['Efectivo', 'Tarjeta de Crédito', 'Tarjeta de Débito', 'Transferencia', 'Cheque']
    
    # Tasa de impuesto (ITBIS 18%)
    TASA_IMPUESTO = 0.18
    
    def __repr__(self):
        return f"<Reservacion {self.ReservacionID}>"
    
    def __str__(self):
        """Representación legible del objeto."""
        return f"Reservación #{self.ReservacionID} - {self.huesped.nombre_completo if self.huesped else 'N/A'}"
    
    # Propiedades calculadas
    @property
    def numero_noches(self):
        return (self.FechaCheckOut - self.FechaCheckIn).days
    
    @property
    def total_ocupantes(self):
        return self.NumeroAdultos + (self.NumeroNinos or 0)
    
    @property
    def costo_habitacion_float(self):
        return float(self.CostoHabitacion) if self.CostoHabitacion else 0.0
    
    @property
    def costo_servicios_float(self):
        return float(self.CostoServicios) if self.CostoServicios else 0.0
    
    @property
    def impuestos_float(self):
        return float(self.Impuestos) if self.Impuestos else 0.0
    
    @property
    def total_float(self):
        return float(self.Total) if self.Total else 0.0
    
    @hybrid_property
    def total_servicios_calculado(self):
        return sum(float(s.Subtotal) for s in self.servicios_contratados.all())
    
    @property
    def precio_promedio_noche(self):
        if self.numero_noches > 0:
            return self.costo_habitacion_float / self.numero_noches
        return 0.0
    
    @property
    def esta_activa(self):
        return self.Estado in ['Pendiente', 'Confirmada', 'CheckIn']
    
    @property
    def puede_hacer_checkin(self):
        return self.Estado in ['Pendiente', 'Confirmada']
    
    @property
    def puede_hacer_checkout(self):
        return self.Estado == 'CheckIn'
    
    @property
    def puede_cancelar(self):
        return self.Estado in ['Pendiente', 'Confirmada']
    
    @property
    def clase_estado(self):
        clases = {
            'Pendiente': 'warning',
            'Confirmada': 'primary',
            'CheckIn': 'success',
            'CheckOut': 'secondary',
            'Cancelada': 'danger',
            'NoShow': 'dark'
        }
        return clases.get(self.Estado, 'secondary')
    
    @property
    def icono_estado(self):
        iconos = {
            'Pendiente': 'bi-clock',
            'Confirmada': 'bi-check-circle',
            'CheckIn': 'bi-door-open',
            'CheckOut': 'bi-door-closed',
            'Cancelada': 'bi-x-circle',
            'NoShow': 'bi-person-x'
        }
        return iconos.get(self.Estado, 'bi-question-circle')
    
    # Formateo de valores
    def formato_moneda(self, valor):
        return f"${valor:,.2f}"
    
    @property
    def costo_habitacion_formateado(self):
        return self.formato_moneda(self.costo_habitacion_float)
    
    @property
    def costo_servicios_formateado(self):
        return self.formato_moneda(self.costo_servicios_float)
    
    @property
    def impuestos_formateado(self):
        return self.formato_moneda(self.impuestos_float)
    
    @property
    def total_formateado(self):
        return self.formato_moneda(self.total_float)
    
    def calcular_costo_habitacion(self):
        from models.tarifa_estacional import TarifaEstacional
        
        if not self.habitacion:
            return 0.0
        
        precio_base = float(self.habitacion.tipo_habitacion.PrecioBase)
        tipo_habitacion_id = self.habitacion.TipoHabitacionID
        
        total = 0.0
        fecha_actual = self.FechaCheckIn
        
        while fecha_actual < self.FechaCheckOut:
            multiplicador = TarifaEstacional.get_multiplicador_para_fecha(
                fecha_actual, tipo_habitacion_id
            )
            total += precio_base * multiplicador
            fecha_actual += timedelta(days=1)
        
        self.CostoHabitacion = total
        return total
    
    def calcular_totales(self):
        # Calcular costo de habitación
        self.calcular_costo_habitacion()
        
        # Calcular costo de servicios
        self.CostoServicios = self.total_servicios_calculado
        
        # Calcular impuestos (ITBIS)
        subtotal = self.costo_habitacion_float + self.costo_servicios_float
        self.Impuestos = subtotal * self.TASA_IMPUESTO
        
        # Calcular total
        self.Total = subtotal + self.impuestos_float
        
        self.FechaModificacion = datetime.utcnow()
        return self.total_float
    
    def realizar_checkin(self):
        if not self.puede_hacer_checkin:
            raise ValueError(f"No se puede hacer check-in en estado: {self.Estado}")
        
        self.Estado = 'CheckIn'
        self.habitacion.Estado = 'Ocupada'
        self.FechaModificacion = datetime.utcnow()
        db.session.commit()
        return True
    
    def realizar_checkout(self):
        if not self.puede_hacer_checkout:
            raise ValueError(f"No se puede hacer check-out en estado: {self.Estado}")
        
        # Recalcular totales antes de cerrar
        self.calcular_totales()
        
        self.Estado = 'CheckOut'
        self.habitacion.Estado = 'Limpieza'
        self.FechaModificacion = datetime.utcnow()
        db.session.commit()
        return True
    
    def cancelar(self, motivo=None):
        if not self.puede_cancelar:
            raise ValueError(f"No se puede cancelar en estado: {self.Estado}")
        
        self.Estado = 'Cancelada'
        if motivo:
            self.Notas = f"{self.Notas or ''}\n[CANCELADA] {motivo}".strip()
        self.FechaModificacion = datetime.utcnow()
        db.session.commit()
        return True
    
    def agregar_servicio(self, servicio_id, cantidad=1, notas=None):
        from models.servicio_reservacion import ServicioReservacion
        
        nuevo_servicio = ServicioReservacion.agregar_servicio(
            self.ReservacionID, servicio_id, cantidad, notas
        )
        self.calcular_totales()
        db.session.commit()
        return nuevo_servicio
    
    def to_dict(self):
        return {
            'id': self.ReservacionID,
            'huesped_id': self.HuespedID,
            'huesped_nombre': self.huesped.nombre_completo if self.huesped else None,
            'habitacion_id': self.HabitacionID,
            'habitacion_numero': self.habitacion.NumeroHabitacion if self.habitacion else None,
            'fecha_checkin': self.FechaCheckIn.isoformat(),
            'fecha_checkout': self.FechaCheckOut.isoformat(),
            'numero_noches': self.numero_noches,
            'adultos': self.NumeroAdultos,
            'ninos': self.NumeroNinos,
            'costo_habitacion': self.costo_habitacion_float,
            'costo_servicios': self.costo_servicios_float,
            'impuestos': self.impuestos_float,
            'total': self.total_float,
            'estado': self.Estado,
            'metodo_pago': self.MetodoPago,
            'notas': self.Notas
        }
    
    # Métodos CRUD
    def save(self):
        self.FechaModificacion = datetime.utcnow()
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
    def get_all(cls):
        return cls.query.order_by(cls.FechaCheckIn.desc()).all()
    
    @classmethod
    def get_activas(cls):
        return cls.query.filter(
            cls.Estado.in_(['Pendiente', 'Confirmada', 'CheckIn'])
        ).order_by(cls.FechaCheckIn).all()
    
    @classmethod
    def get_por_estado(cls, estado):
        return cls.query.filter_by(Estado=estado).order_by(cls.FechaCheckIn).all()
    
    @classmethod
    def get_por_huesped(cls, huesped_id):
        return cls.query.filter_by(HuespedID=huesped_id).order_by(cls.FechaCheckIn.desc()).all()
    
    @classmethod
    def get_por_habitacion(cls, habitacion_id):
        return cls.query.filter_by(HabitacionID=habitacion_id).order_by(cls.FechaCheckIn.desc()).all()
    
    @classmethod
    def get_por_fechas(cls, fecha_inicio, fecha_fin):
        return cls.query.filter(
            and_(
                cls.FechaCheckIn <= fecha_fin,
                cls.FechaCheckOut >= fecha_inicio
            )
        ).order_by(cls.FechaCheckIn).all()
    
    @classmethod
    def verificar_disponibilidad(cls, habitacion_id, fecha_inicio, fecha_fin, excluir_reservacion_id=None):
        query = cls.query.filter(
            cls.HabitacionID == habitacion_id,
            cls.Estado.in_(['Confirmada', 'CheckIn', 'Pendiente']),
            cls.FechaCheckIn < fecha_fin,
            cls.FechaCheckOut > fecha_inicio
        )
        
        if excluir_reservacion_id:
            query = query.filter(cls.ReservacionID != excluir_reservacion_id)
        
        conflicto = query.first()
        return conflicto is None
    
    @classmethod
    def buscar(cls, termino):
        from models.huesped import Huesped
        
        return cls.query.join(Huesped).filter(
            or_(
                cls.ReservacionID == termino if termino.isdigit() else False,
                Huesped.Nombre.ilike(f'%{termino}%'),
                Huesped.Apellido.ilike(f'%{termino}%')
            )
        ).order_by(cls.FechaCheckIn.desc()).all()
    
    @classmethod
    def get_checkins_hoy(cls):
        hoy = date.today()
        return cls.query.filter(
            cls.FechaCheckIn == hoy,
            cls.Estado.in_(['Pendiente', 'Confirmada'])
        ).all()
    
    @classmethod
    def get_checkouts_hoy(cls):
        hoy = date.today()
        return cls.query.filter(
            cls.FechaCheckOut == hoy,
            cls.Estado == 'CheckIn'
        ).all()
