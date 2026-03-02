from flask_wtf import FlaskForm
from wtforms import PasswordField,  BooleanField
from wtforms.validators import Email, EqualTo, ValidationError
from app.models import User
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, SubmitField, SelectField
from wtforms.validators import DataRequired, Length, Optional

class RegistrationForm(FlaskForm):
    """注册表单"""
    username = StringField('用户名',
                           validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('邮箱',
                        validators=[DataRequired(), Email()])
    password = PasswordField('密码',
                             validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('确认密码',
                                     validators=[DataRequired(), EqualTo('password', message='两次输入的密码不一致')])
    submit = SubmitField('注册')

    def validate_username(self, username):
        """验证用户名是否已存在"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('用户名已被使用，请选择其他用户名')

    def validate_email(self, email):
        """验证邮箱是否已注册"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('邮箱已被注册，请使用其他邮箱或登录')


class LoginForm(FlaskForm):
    """登录表单"""
    email = StringField('邮箱',
                        validators=[DataRequired(), Email()])
    password = PasswordField('密码',
                             validators=[DataRequired()])
    remember = BooleanField('记住我')
    submit = SubmitField('登录')



class UploadFileForm(FlaskForm):
    """文件上传表单"""
    file = FileField('选择文件', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'mp4', 'mov', 'avi'],
                   '只支持图片（jpg/png/gif）和视频（mp4/mov/avi）文件！')
    ])
    description = StringField('文件描述', validators=[Optional(), Length(max=500)])
    file_type = SelectField('文件类型', choices=[('auto', '自动检测'), ('image', '图片'), ('video', '视频')])
    submit = SubmitField('上传')

class DeleteFileForm(FlaskForm):
    """删除文件表单"""
    submit = SubmitField('删除')