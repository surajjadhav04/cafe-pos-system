"""
Database connection and session management
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import StaticPool
from config.settings import Settings
from core.models import Base
import os

class Database:
    """Database connection manager"""
    
    _engine = None
    _session_factory = None
    
    @classmethod
    def initialize(cls):
        """Initialize database connection and create tables"""
        Settings.ensure_data_directory()
        
        # Create engine with connection pooling
        cls._engine = create_engine(
            Settings.DATABASE_URL,
            connect_args={'check_same_thread': False},
            poolclass=StaticPool,
            echo=False  # Set to True for SQL debugging
        )
        
        # Create session factory
        cls._session_factory = scoped_session(
            sessionmaker(bind=cls._engine, autocommit=False, autoflush=False)
        )
        
        # Create all tables
        Base.metadata.create_all(cls._engine)
        
        # Create default admin user if not exists
        cls._create_default_admin()
    
    @classmethod
    def get_session(cls):
        """Get database session"""
        if cls._session_factory is None:
            cls.initialize()
        return cls._session_factory()
    
    @classmethod
    def close_session(cls):
        """Close current session"""
        if cls._session_factory:
            cls._session_factory.remove()
    
    @classmethod
    def _create_default_admin(cls):
        """Create default admin user if no users exist"""
        from core.models import User, UserRole
        import hashlib
        
        session = cls.get_session()
        try:
            # Check if any users exist
            user_count = session.query(User).count()
            if user_count == 0:
                # Create default admin user (username: admin, password: admin123)
                password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
                admin_user = User(
                    username='admin',
                    password_hash=password_hash,
                    full_name='Administrator',
                    role=UserRole.ADMIN,
                    active=True
                )
                session.add(admin_user)
                session.commit()
        except Exception as e:
            session.rollback()
            print(f"Error creating default admin: {e}")
        finally:
            session.close()
    
    @classmethod
    def close(cls):
        """Close database connection"""
        if cls._session_factory:
            cls._session_factory.remove()
        if cls._engine:
            cls._engine.dispose()
