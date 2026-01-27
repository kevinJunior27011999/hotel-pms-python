
import os
import urllib.parse


class Config:
    # Clave secreta para sesiones 
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave-secreta-desarrollo-hotel-pms-2026'
    
    # SQLAlchemy
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False 
    
    # Aplicación 
    HOTEL_NAME = "Hotel Paradise Resort"
    HOTEL_ADDRESS = "Av. Principal #123, Santo Domingo, República Dominicana"
    HOTEL_PHONE = "+1-809-555-0100"
    HOTEL_EMAIL = "info@hotelparadise.com"
    
    # ITBIS
    TAX_RATE = 0.18
    
    # Paginación
    ITEMS_PER_PAGE = 10
    
    @staticmethod
    def init_app(app):
        pass

#Desarrollo

class DevelopmentConfig(Config):
   
    DEBUG = True
    
    params = urllib.parse.quote_plus(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=LOCALHOST\\SQLEXPRESS;"
        "DATABASE=HotelPMS_DB;"
        "Trusted_Connection=yes;"
    )
    SQLALCHEMY_DATABASE_URI = f"mssql+pyodbc:///?odbc_connect={params}"

#Testing

class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    WTF_CSRF_ENABLED = False

#Producción

class ProductionConfig(Config):
   
    DEBUG = False
    
    @staticmethod
    def get_database_uri():
        server = os.environ.get('DB_SERVER', 'localhost')
        database = os.environ.get('DB_NAME', 'HotelPMS_DB')
        username = os.environ.get('DB_USER', '')
        password = os.environ.get('DB_PASSWORD', '')
        
        if username and password:
            params = urllib.parse.quote_plus(
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={server};"
                f"DATABASE={database};"
                f"UID={username};"
                f"PWD={password};"
            )
        else:
            params = urllib.parse.quote_plus(
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={server};"
                f"DATABASE={database};"
                f"Trusted_Connection=yes;"
            )
        return f"mssql+pyodbc:///?odbc_connect={params}"
    
    SQLALCHEMY_DATABASE_URI = property(lambda self: ProductionConfig.get_database_uri())
    
    @staticmethod
    def init_app(app):
        Config.init_app(app)
        
        # Logging para producción
        import logging
        from logging.handlers import RotatingFileHandler
        
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        file_handler = RotatingFileHandler(
            'logs/hotel_pms.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('Hotel PMS startup')


# Configuraciones disponibles
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
