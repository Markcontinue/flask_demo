import os
import uuid
from flask import current_app
from PIL import Image, ImageDraw


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov', 'avi'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_file_type(filename):
    """根据文件扩展名判断文件类型"""
    ext = filename.rsplit('.', 1)[1].lower()
    image_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
    video_extensions = {'mp4', 'mov', 'avi', 'mkv', 'flv', 'wmv'}

    if ext in image_extensions:
        return 'image'
    elif ext in video_extensions:
        return 'video'
    return 'unknown'


def generate_unique_filename(filename):
    """生成唯一的文件名"""
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    unique_name = uuid.uuid4().hex
    if ext:
        unique_name = f"{unique_name}.{ext}"
    return unique_name


def create_thumbnail(image_path, thumbnail_path, size=(200, 200)):
    """为图片创建缩略图"""
    try:
        img = Image.open(image_path)
        img.thumbnail(size, Image.Resampling.LANCZOS)

        # 确保缩略图目录存在
        os.makedirs(os.path.dirname(thumbnail_path), exist_ok=True)

        img.save(thumbnail_path)
        return True
    except Exception as e:
        print(f"创建缩略图失败: {e}")
        return False


def ensure_upload_folders():
    """确保上传目录存在"""
    upload_folder = current_app.config['UPLOAD_FOLDER']
    thumbnail_folder = os.path.join(upload_folder, 'thumbnails')

    os.makedirs(upload_folder, exist_ok=True)
    os.makedirs(thumbnail_folder, exist_ok=True)


def process_hdr_image(input_path, output_path):
    """
    HDR 图片处理函数
    这里你可以实现自己的 HDR 算法，或者直接复制一张示例图片
    """
    try:
        # 方案1：直接复制一张预设的 HDR 示例图片（最简单）
        # 你需要准备一张示例图片放在 static/sample/ 目录下
        sample_path = os.path.join(os.path.dirname(current_app.instance_path),
                                   'app/static/sample/hdr_sample.jpg')

        if os.path.exists(sample_path):
            import shutil
            shutil.copy2(sample_path, output_path)
            return True

        # 方案2：使用 PIL 进行简单的图像处理（作为示例）
        from PIL import Image, ImageEnhance

        # 打开原图
        img = Image.open(input_path)

        # 简单的增强效果（模拟 HDR）
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.5)  # 增加对比度

        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.2)  # 增加亮度

        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(1.3)  # 增加色彩饱和度

        # 保存处理后的图片
        img.save(output_path)
        return True

    except Exception as e:
        print(f"HDR 处理失败: {e}")
        return False


# 添加示例图片准备函数
def prepare_sample_hdr_image():
    """准备示例 HDR 图片（如果没有的话）"""

    sample_dir = os.path.join(os.path.dirname(current_app.instance_path),
                              'app/static/sample')
    os.makedirs(sample_dir, exist_ok=True)

    sample_path = os.path.join(sample_dir, 'hdr_sample.jpg')

    # 如果示例图片不存在，创建一个简单的示例
    if not os.path.exists(sample_path):
        # 创建一个示例图片
        img = Image.new('RGB', (800, 600), color='darkblue')
        d = ImageDraw.Draw(img)
        d.text((400, 300), "HDR Sample", fill='white')
        img.save(sample_path)