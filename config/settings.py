import os
from dotenv import load_dotenv


load_dotenv()


class Config:
    # Notion API
    NOTION_API_KEY = os.getenv('NOTION_API_KEY', '')
    NOTION_TOKEN = os.getenv('NOTION_TOKEN', '')
    NOTION_SCHEDULE_DATABASE_ID = os.getenv('NOTION_SCHEDULE_DATABASE_ID', '')
    NOTION_TIME_SCHEDULE_DATABASE_ID = os.getenv('NOTION_TIME_SCHEDULE_DATABASE_ID', '')
    NOTION_TODO_DATABASE_ID = os.getenv('NOTION_TODO_DATABASE_ID', '')
    NOTION_ALBA_DATABASE_ID = os.getenv('NOTION_ALBA_DATABASE_ID', '')
    NOTION_ROUTINE_DATABASE_ID = os.getenv('NOTION_ROUTINE_DATABASE_ID', '')

    # Flask
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_PORT = int(os.getenv('FLASK_PORT', 8080))

    # notion API header
    @staticmethod
    def get_notion_headers():
        return {
            'Authorization': f'Bearer {Config.NOTION_TOKEN or Config.NOTION_API_KEY}',
            'Content-Type': 'application/json',
            'Notion-Version': '2022-06-28'
        }
