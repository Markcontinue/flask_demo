from app import create_app
import os

app = create_app()

with app.app_context():
    print("=" * 60)
    print("当前工作目录:", os.getcwd())
    print("=" * 60)

    # 列出项目根目录的内容
    print("\n项目根目录内容:")
    for item in os.listdir('.'):
        print(f"  - {item}")

    # 列出 app 目录的内容
    print("\napp 目录内容:")
    if os.path.exists('app'):
        for item in os.listdir('app'):
            print(f"  - {item}")

    # 列出 app/templates 目录的内容
    print("\napp/templates 目录内容:")
    if os.path.exists('app/templates'):
        for item in os.listdir('app/templates'):
            print(f"  - {item}")