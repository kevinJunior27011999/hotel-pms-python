
from flask import Flask
from config import config
from database import db, init_db


def create_app(config_name='default'):
    
    # Crear instancia de Flask
    app = Flask(__name__)
    
    #Configuración
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # Inicializar extensiones
    db.init_app(app)
    
    # Registrar Blueprints
    from controllers import all_blueprints
    for blueprint in all_blueprints:
        app.register_blueprint(blueprint)
    
    # Configurar contexto de plantillas
    @app.context_processor
    def utility_processor():
        from datetime import date, datetime
        return {
            'now': datetime.now(),
            'today': date.today(),
            'hotel_name': app.config.get('HOTEL_NAME', 'Hotel PMS'),
            'hotel_phone': app.config.get('HOTEL_PHONE', ''),
            'hotel_email': app.config.get('HOTEL_EMAIL', '')
        }
    
    # Filtros personalizados para Jinja2
    @app.template_filter('currency')
    def currency_filter(value):
        try:
            return f"${float(value):,.2f}"
        except (ValueError, TypeError):
            return "$0.00"
    
    @app.template_filter('date_format')
    def date_format_filter(value, format='%d/%m/%Y'):
        if value:
            return value.strftime(format)
        return ''
    
    @app.template_filter('datetime_format')
    def datetime_format_filter(value, format='%d/%m/%Y %H:%M'):
        if value:
            return value.strftime(format)
        return ''
    
    # Manejadores de errores
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        from flask import render_template
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    return app


# Crear la aplicación
app = create_app('development')


if __name__ == '__main__':
    # Ejecutar servidor de desarrollo
    app.run(debug=True, host='0.0.0.0', port=5000)
