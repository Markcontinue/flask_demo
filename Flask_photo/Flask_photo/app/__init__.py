import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from config import Config

# 初始化扩展
db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()


def create_app():
    # 获取当前文件（__init__.py）所在的目录，即 app 目录
    app_dir = os.path.abspath(os.path.dirname(__file__))

    # 模板文件夹在 app 目录下的 templates
    template_dir = os.path.join(app_dir, 'templates')
    # 静态文件夹在 app 目录下的 static
    static_dir = os.path.join(app_dir, 'static')

    print(f"app_dir: {app_dir}")  # 调试用
    print(f"template_dir: {template_dir}")  # 调试用
    print(f"template_dir exists: {os.path.exists(template_dir)}")  # 调试用

    app = Flask(__name__,
                template_folder=template_dir,
                static_folder=static_dir)
    app.config.from_object(Config)

    # 初始化扩展
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)

    # 配置login_view
    login_manager.login_view = 'login'
    login_manager.login_message = '请先登录才能访问此页面'
    login_manager.login_message_category = 'info'

    # 用户加载函数
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # 注册路由
    from app import routes
    routes.init_app(app)

    # 创建上传目录（如果不存在）
    with app.app_context():
        from app.utils import ensure_upload_folders
        ensure_upload_folders()

    return app