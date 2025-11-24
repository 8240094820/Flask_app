from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker, Session
#from sqlalchemy.engine import Engine
from application.conf import config
from application.conf.config import Config


CONFIG_PROP: Config = config.get_config()
CONNECTION_STRING: str = CONFIG_PROP.SQLALCHEMY_DATABASE_URI

# Create SQLAlchemy Engine
ENGINE = create_engine(CONNECTION_STRING,
                      # convert_unicode=True,
                       echo=CONFIG_PROP.DEBUG,
                       pool_recycle=900,
                       pool_pre_ping=True)

# Create scoped DB Session
'''
    scoped_session is a SQLAlchemy utility that provides thread-safe DB sessions.
'''
DB_SESSION: scoped_session[Session] = scoped_session(
                                    sessionmaker(
                                        autocommit=False,
                                         autoflush=False,
                                         bind=ENGINE
                                    )
                                )
