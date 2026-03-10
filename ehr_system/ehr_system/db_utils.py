"""
Database utilities for PostgreSQL connection pooling and safe query execution
"""
import os
import logging
from contextlib import contextmanager
from django.db import connections
from psycopg2 import pool, extras

logger = logging.getLogger(__name__)


class DatabaseConfig:
    """Database configuration manager with connection pooling"""

    @staticmethod
    def get_connection_pool():
        """Get or create a connection pool for PostgreSQL"""
        try:
            connection_pool = pool.SimpleConnectionPool(
                int(os.getenv('DB_POOL_SIZE', 2)),
                int(os.getenv('DB_MAX_OVERFLOW', 10)),
                host=os.getenv('DB_HOST', 'localhost'),
                port=int(os.getenv('DB_PORT', 5432)),
                database=os.getenv('DB_NAME', 'ehr_system'),
                user=os.getenv('DB_USER', 'postgres'),
                password=os.getenv('DB_PASSWORD', 'postgres'),
                connect_timeout=int(os.getenv('DB_POOL_TIMEOUT', 10))
            )
            logger.info("Connection pool created successfully")
            return connection_pool
        except Exception as e:
            logger.error(f"Failed to create connection pool: {str(e)}")
            raise

    @staticmethod
    @contextmanager
    def get_db_connection():
        """Context manager for database connections"""
        conn = connections['default'].get_connection()
        try:
            yield conn
        except Exception as e:
            logger.error(f"Database connection error: {str(e)}")
            conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    @staticmethod
    def execute_query(query, params=None, fetch_one=False, fetch_all=True):
        """
        Safely execute parameterized queries
        
        Args:
            query (str): SQL query with %s placeholders
            params (tuple/list): Query parameters
            fetch_one (bool): Return single row
            fetch_all (bool): Return all rows
            
        Returns:
            Query result or None
        """
        from django.db import connection
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                
                if fetch_one:
                    return cursor.fetchone()
                elif fetch_all:
                    return cursor.fetchall()
                else:
                    return cursor.rowcount
        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise

    @staticmethod
    def execute_many(query, params_list):
        """
        Execute multiple parameterized queries (batch insert/update)
        
        Args:
            query (str): SQL query with %s placeholders
            params_list (list): List of parameter tuples
            
        Returns:
            Number of affected rows
        """
        from django.db import connection
        
        try:
            with connection.cursor() as cursor:
                cursor.executemany(query, params_list)
                return cursor.rowcount
        except Exception as e:
            logger.error(f"Batch query execution failed: {str(e)}")
            raise

    @staticmethod
    def execute_transaction(operations):
        """
        Execute multiple operations in a transaction
        
        Args:
            operations (list): List of (query, params) tuples
            
        Returns:
            List of results
        """
        from django.db import connection, transaction
        
        results = []
        try:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    for query, params in operations:
                        cursor.execute(query, params or ())
                        results.append(cursor.fetchall() if 'SELECT' in query.upper() else cursor.rowcount)
            return results
        except Exception as e:
            logger.error(f"Transaction execution failed: {str(e)}")
            raise

    @staticmethod
    def health_check():
        """Check database connection health"""
        try:
            from django.db import connection
            connection.ensure_connection()
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {str(e)}")
            return False


class QueryBuilder:
    """Safe SQL query builder with parameterized queries"""

    @staticmethod
    def build_select(table, columns=None, where=None, order_by=None, limit=None):
        """Build safe SELECT query"""
        query = "SELECT "
        query += ", ".join(columns) if columns else "*"
        query += f" FROM {table}"
        
        if where:
            query += f" WHERE {where['condition']}"
            return query, where.get('params', ())
        
        if order_by:
            query += f" ORDER BY {order_by}"
        
        if limit:
            query += f" LIMIT %s"
            return query, (limit,)
        
        return query, ()

    @staticmethod
    def build_insert(table, columns, values):
        """Build safe INSERT query"""
        placeholders = ", ".join(["%s"] * len(columns))
        query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
        return query, values

    @staticmethod
    def build_update(table, updates, where):
        """Build safe UPDATE query"""
        set_clause = ", ".join([f"{col} = %s" for col in updates.keys()])
        query = f"UPDATE {table} SET {set_clause} WHERE {where['condition']}"
        
        params = list(updates.values()) + where.get('params', [])
        return query, tuple(params)

    @staticmethod
    def build_delete(table, where):
        """Build safe DELETE query"""
        query = f"DELETE FROM {table} WHERE {where['condition']}"
        return query, where.get('params', ())


class PostgreSQLConnectionPool:
    """PostgreSQL connection pool manager"""
    
    _pool = None

    @classmethod
    def initialize(cls):
        """Initialize the connection pool"""
        if cls._pool is None:
            cls._pool = DatabaseConfig.get_connection_pool()

    @classmethod
    def get_connection(cls):
        """Get connection from pool"""
        if cls._pool is None:
            cls.initialize()
        return cls._pool.getconn()

    @classmethod
    def return_connection(cls, conn):
        """Return connection to pool"""
        if cls._pool and conn:
            cls._pool.putconn(conn)

    @classmethod
    def close_all(cls):
        """Close all connections in pool"""
        if cls._pool:
            cls._pool.closeall()
            cls._pool = None
