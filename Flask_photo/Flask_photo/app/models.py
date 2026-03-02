from app import db
from flask_login import UserMixin
from datetime import datetime


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    # 关联用户上传的文件
    files = db.relationship('MediaFile', backref='uploader', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        from app import bcrypt
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        from app import bcrypt
        return bcrypt.check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class MediaFile(db.Model):
    """媒体文件模型"""
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)  # 原始文件名
    saved_filename = db.Column(db.String(255), nullable=False)  # 保存的文件名
    file_type = db.Column(db.String(50), nullable=False)  # image/video
    mime_type = db.Column(db.String(100))  # MIME类型
    file_size = db.Column(db.Integer)  # 文件大小（字节）
    file_path = db.Column(db.String(500), nullable=False)  # 文件相对路径
    thumbnail_path = db.Column(db.String(500))  # 缩略图路径

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    description = db.Column(db.String(500))


    def __repr__(self):
        return f'<MediaFile {self.filename}>'

    @property
    def is_image(self):
        return self.file_type == 'image'

    @property
    def is_video(self):
        return self.file_type == 'video'

    @property
    def url(self):
        """获取文件的访问URL"""
        return f'/static/uploads/{self.saved_filename}'