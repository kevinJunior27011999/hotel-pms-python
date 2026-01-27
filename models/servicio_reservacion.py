from database import db
from sqlalchemy.orm import relationship
from datetime import datetime


class ServicioReservacion(db.Model):
    __tablename__ = 'ServiciosReservacion'
    
    # Columnas
    ServicioReservacionID = db.Column(db.Integer, primary_key=True)
    ReservacionID = db.Column(db.Integer, db.ForeignKey('Reservaciones.ReservacionID', ondelete='CASCADE'), nullable=False)
    ServicioID = db.Column(db.Integer, db.ForeignKey('Servicios.ServicioID'), nullable=False)
    Cantidad = db.Column(db.Integer, nullable=False, default=1)
    PrecioUnitario = db.Column(db.Numeric(10, 2), nullable=False)
    Subtotal = db.Column(db.Numeric(12, 2), nullable=False)
    FechaConsumo = db.Column(db.DateTime, default=datetime.utcnow)
    Notas = db.Column(db.String(255))
    
    # Relaciones
    reservacion = relationship('Reservacion', back_populates='servicios_contratados')
    servicio = relationship('Servicio', back_populates='servicios_reservacion')
    
    def __repr__(self):
        return f"<ServicioReservacion {self.ServicioReservacionID}>"
    
    def __str__(self):
        return f"{self.servicio.NombreServicio} x{self.Cantidad}"
    
    @property
    def nombre_servicio(self):
        return self.servicio.NombreServicio if self.servicio else "N/A"
    
    @property
    def precio_formateado(self):
        return f"${self.PrecioUnitario:,.2f}"
    
    @property
    def subtotal_formateado(self):
        return f"${self.Subtotal:,.2f}"
    
    def calcular_subtotal(self):
        self.Subtotal = self.Cantidad * self.PrecioUnitario
        return self.Subtotal
    
    def to_dict(self):
        return {
            'id': self.ServicioReservacionID,
            'reservacion_id': self.ReservacionID,
            'servicio_id': self.ServicioID,
            'servicio_nombre': self.nombre_servicio,
            'cantidad': self.Cantidad,
            'precio_unitario': float(self.PrecioUnitario),
            'subtotal': float(self.Subtotal),
            'fecha_consumo': self.FechaConsumo.isoformat() if self.FechaConsumo else None,
            'notas': self.Notas
        }
    
    # Métodos CRUD
    def save(self):
        if not self.Subtotal:
            self.calcular_subtotal()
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
    def get_por_reservacion(cls, reservacion_id):
        return cls.query.filter_by(ReservacionID=reservacion_id).order_by(cls.FechaConsumo.desc()).all()
    
    @classmethod
    def get_total_por_reservacion(cls, reservacion_id):
        from sqlalchemy import func
        resultado = db.session.query(
            func.sum(cls.Subtotal)
        ).filter(
            cls.ReservacionID == reservacion_id
        ).scalar()
        return float(resultado) if resultado else 0.0
    
    @classmethod
    def agregar_servicio(cls, reservacion_id, servicio_id, cantidad=1, notas=None):
        from models.servicio import Servicio
        
        servicio = Servicio.get_by_id(servicio_id)
        if not servicio:
            raise ValueError("Servicio no encontrado")
        
        nuevo = cls(
            ReservacionID=reservacion_id,
            ServicioID=servicio_id,
            Cantidad=cantidad,
            PrecioUnitario=servicio.PrecioUnitario,
            Notas=notas
        )
        nuevo.calcular_subtotal()
        return nuevo.save()
