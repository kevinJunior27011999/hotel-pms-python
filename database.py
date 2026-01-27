
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

#Inicializar base de datos con Flask

def init_db(app):
   
    db.init_app(app)
    
    with app.app_context():
       
        from models import (
            TipoHabitacion, Habitacion, Huesped, 
            TarifaEstacional, Reservacion, Servicio, 
            ServicioReservacion
        )
        


def get_db_session():
    return db.session
