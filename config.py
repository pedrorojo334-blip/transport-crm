import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, 'crm.db')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png', 'docx', 'xlsx'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
SECRET_KEY = os.environ.get('SECRET_KEY', 'transport-crm-dev-key-change-in-prod')
HOST = '0.0.0.0'
PORT = 5000
DEBUG = False
