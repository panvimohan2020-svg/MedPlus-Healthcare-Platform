from flask import Flask,render_template,request,redirect,session,url_for
import os
from flask_mail import Mail,Message
from myenv.instance import config
mail=Mail()

def create_app():
    app=Flask(__name__,template_folder=os.path.join(os.path.dirname(__file__),'templates'),static_folder=os.path.join(os.path.dirname(__file__),'static'))
    app.secret_key="medplus@2025"
    
    # Import all blueprints
    from .routes.index_routes import index_bp
    from .routes.user_routes import user_bp
    from .routes.doctor_routes import doctor_bp
    from .routes.dashboard import dashboard_bp
    from .routes.otp_handling import otp_bp
    from .routes.cards.chatbot import chatbot_bp
    from .routes.cards.consultation import consult_bp
    from .routes.cards.health_records import health_records_bp
    from .routes.cards.heart_predictor import heart_bp
    from .routes.cards.government_schemes import schemes_bp
    
    # Register all blueprints
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(index_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(otp_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(consult_bp)
    app.register_blueprint(health_records_bp)
    app.register_blueprint(heart_bp)
    app.register_blueprint(schemes_bp)
    
    # Mail configuration
    app.config['MAIL_SERVER']='smtp.gmail.com'
    app.config['MAIL_PORT']=465
    app.config['MAIL_USE_SSL']=True
    app.config['MAIL_USERNAME']='Medplus550@gmail.com'
    app.config['MAIL_PASSWORD']='huwbhagawszdduui'
    app.config['MAIL_DEFAULT_SENDER']="Medplus550@gmail.com"
    mail.init_app(app)
    
    return app