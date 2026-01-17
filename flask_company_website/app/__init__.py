from flask import Flask
from flask_login import LoginManager
from config import Config
from app.models import db, User

login_manager = LoginManager()
login_manager.login_view = 'admin.login'
login_manager.login_message = '请先登录'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    
    from app import routes, admin_routes
    app.register_blueprint(routes.bp)
    app.register_blueprint(admin_routes.bp, url_prefix='/admin')
    
    with app.app_context():
        db.create_all()
        
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', email='admin@company.com')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
        
        if not ContactInfo.query.first():
            contact = ContactInfo(
                company_name='示例科技有限公司',
                address='中国 北京市 朝阳区 科技园区88号',
                phone='+86 10 8888 8888',
                email='info@example.com',
                website='http://www.example.com',
                description='致力于为客户提供最优质的产品和服务'
            )
            db.session.add(contact)
            db.session.commit()
    
    return app

from app.models import ContactInfo
