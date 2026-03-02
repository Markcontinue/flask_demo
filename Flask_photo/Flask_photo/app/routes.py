from flask import render_template, redirect, url_for, flash, current_app  # 添加 current_app
from flask_login import login_user, current_user, logout_user, login_required
from app import db
from app.forms import RegistrationForm, LoginForm, UploadFileForm, DeleteFileForm  # 添加新表单
from app.models import User, MediaFile  # 添加 MediaFile
from app.utils import allowed_file, get_file_type, generate_unique_filename, create_thumbnail, ensure_upload_folders,process_hdr_image
import os
from werkzeug.utils import secure_filename


def init_app(app):
    @app.route('/')
    @app.route('/index')
    def index():
        return render_template('index.html', title='首页')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        form = RegistrationForm()
        if form.validate_on_submit():
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash(f'恭喜 {form.username.data}，注册成功！请登录', 'success')
            return redirect(url_for('login'))

        return render_template('register.html', title='注册', form=form)

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))

        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data).first()
            if user and user.check_password(form.password.data):
                login_user(user, remember=form.remember.data)
                flash(f'欢迎回来，{user.username}！', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('登录失败，请检查邮箱和密码', 'danger')

        return render_template('login.html', title='登录', form=form)



    @app.route('/dashboard', methods=['GET', 'POST'])
    @login_required
    def dashboard():
        """功能界面 - 文件上传和展示"""
        # 确保上传目录存在
        ensure_upload_folders()

        # 创建表单实例
        upload_form = UploadFileForm()
        delete_form = DeleteFileForm()

        # 获取当前用户的所有文件
        user_files = MediaFile.query.filter_by(user_id=current_user.id) \
            .order_by(MediaFile.created_at.desc()) \
            .all()

        # 处理文件上传
        if upload_form.validate_on_submit():
            file = upload_form.file.data
            description = upload_form.description.data
            selected_type = upload_form.file_type.data

            if file and allowed_file(file.filename):
                # 获取安全的文件名并生成唯一名称
                original_filename = secure_filename(file.filename)
                saved_filename = generate_unique_filename(original_filename)
                file_type = get_file_type(original_filename)

                # 如果用户指定了文件类型，使用指定的类型
                if selected_type != 'auto':
                    file_type = selected_type

                # 保存文件
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], saved_filename)
                file.save(file_path)

                # 获取文件大小
                file_size = os.path.getsize(file_path)

                # 创建 MediaFile 记录
                media_file = MediaFile(
                    filename=original_filename,
                    saved_filename=saved_filename,
                    file_type=file_type,
                    mime_type=file.mimetype,
                    file_size=file_size,
                    file_path=f'uploads/{saved_filename}',
                    description=description,
                    user_id=current_user.id
                )

                # 如果是图片，创建缩略图
                if file_type == 'image':
                    thumbnail_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'thumbnails', saved_filename)
                    if create_thumbnail(file_path, thumbnail_path):
                        media_file.thumbnail_path = f'uploads/thumbnails/{saved_filename}'

                # 保存到数据库
                db.session.add(media_file)
                db.session.commit()

                flash(f'文件 {original_filename} 上传成功！', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('不支持的文件类型！', 'danger')

        return render_template('dashboard.html',
                               title='功能界面',
                               upload_form=upload_form,
                               delete_form=delete_form,
                               files=user_files)

    @app.route('/3d_reconstruction/<int:file_id>')
    @login_required
    def show_3d_reconstruction(file_id):
        """显示三维重建效果"""
        file = MediaFile.query.get_or_404(file_id)

        # 确保文件属于当前用户
        if file.user_id != current_user.id:
            flash('你没有权限查看此文件！', 'danger')
            return redirect(url_for('dashboard'))

        # 确保是视频文件
        if not file.is_video:
            flash('只能对视频进行三维重建！', 'danger')
            return redirect(url_for('dashboard'))

        return render_template('3d_reconstruction.html',
                               title='三维重建效果',
                               original_file=file)

    @app.route('/play_demo_video/<int:file_id>')
    @login_required
    def play_demo_video(file_id):
        """播放开发者指定的演示视频"""
        file = MediaFile.query.get_or_404(file_id)

        # 确保文件属于当前用户
        if file.user_id != current_user.id:
            flash('你没有权限查看此文件！', 'danger')
            return redirect(url_for('dashboard'))

        return render_template('play_demo.html',
                               title='演示视频',
                               original_file=file)

    @app.route('/delete_file/<int:file_id>', methods=['POST'])
    @login_required
    def delete_file(file_id):
        """删除文件"""
        file = MediaFile.query.get_or_404(file_id)

        # 确保只有文件所有者可以删除
        if file.user_id != current_user.id:
            flash('你没有权限删除此文件！', 'danger')
            return redirect(url_for('dashboard'))

        # 删除物理文件
        try:
            file_full_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.saved_filename)
            if os.path.exists(file_full_path):
                os.remove(file_full_path)

            # 如果存在缩略图，也删除
            if file.thumbnail_path:
                thumbnail_full_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'thumbnails',
                                                   file.saved_filename)
                if os.path.exists(thumbnail_full_path):
                    os.remove(thumbnail_full_path)
        except Exception as e:
            print(f"删除文件失败: {e}")

        # 删除数据库记录
        db.session.delete(file)
        db.session.commit()

        flash('文件删除成功！', 'success')
        return redirect(url_for('dashboard'))

    @app.route('/logout')
    def logout():
        logout_user()
        flash('您已成功登出', 'info')
        return redirect(url_for('index'))

    @app.route('/profile')
    @login_required
    def profile():
        """个人资料页面"""
        return render_template('profile.html', title='个人资料')

    @app.route('/hdr_process/<int:file_id>', methods=['POST'])
    @login_required
    def hdr_process(file_id):
        """HDR 图片处理"""
        file = MediaFile.query.get_or_404(file_id)

        # 确保文件属于当前用户
        if file.user_id != current_user.id:
            flash('你没有权限处理此文件！', 'danger')
            return redirect(url_for('dashboard'))

        # 确保是图片文件
        if not file.is_image:
            flash('只能对图片进行 HDR 重建！', 'danger')
            return redirect(url_for('dashboard'))

        try:
            # 生成处理后的图片文件名
            processed_filename = f"hdr_{file.saved_filename}"
            processed_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'processed', processed_filename)

            # 确保处理后的目录存在
            processed_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'processed')
            os.makedirs(processed_dir, exist_ok=True)

            # 这里调用你的 HDR 处理函数
            result = process_hdr_image(
                input_path=os.path.join(current_app.config['UPLOAD_FOLDER'], file.saved_filename),
                output_path=processed_path
            )

            if result:
                # 将处理后的图片信息保存到 session 或返回给模板
                flash('HDR 重建完成！', 'success')
                return redirect(url_for('show_hdr_result', filename=processed_filename, original_id=file.id))
            else:
                flash('HDR 处理失败！', 'danger')

        except Exception as e:
            flash(f'HDR 处理出错：{str(e)}', 'danger')

        return redirect(url_for('dashboard'))

    @app.route('/hdr_result/<filename>/<int:original_id>')
    @login_required
    def show_hdr_result(filename, original_id):
        """显示 HDR 处理结果"""
        original_file = MediaFile.query.get_or_404(original_id)

        # 确保文件属于当前用户
        if original_file.user_id != current_user.id:
            flash('你没有权限查看此文件！', 'danger')
            return redirect(url_for('dashboard'))

        return render_template('hdr_result.html',
                               title='HDR 重建结果',
                               original_file=original_file,
                               processed_filename=filename)