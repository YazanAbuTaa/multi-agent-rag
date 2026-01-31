"""Vector store utilities for PGVector."""

from typing import List, Dict, Any, Optional
import psycopg2
from psycopg2.extras import Json, RealDictCursor
from sentence_transformers import SentenceTransformer
import numpy as np

from src.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class PGVectorStore:
    """PostgreSQL with PGVector for semantic search."""

    def __init__(self, table_name: str = "device_embeddings"):
        """
        Initialize PGVector store.
        
        Args:
            table_name: Name of the embeddings table to use
        """
        self.table_name = table_name
        self.embedding_model = None
        self.conn = None
        logger.info(f"Initializing PGVectorStore with table: {table_name}")

    def _get_connection(self):
        """Get database connection."""
        if self.conn is None or self.conn.closed:
            self.conn = psycopg2.connect(settings.postgres_url)
        return self.conn

    def _get_embedding_model(self):
        """Lazy load embedding model."""
        if self.embedding_model is None:
            logger.info(f"Loading embedding model: {settings.embeddings_model}")
            self.embedding_model = SentenceTransformer(settings.embeddings_model)
        return self.embedding_model

    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        document_ids: Optional[List[str]] = None
    ) -> List[str]:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of document texts
            metadatas: Optional list of metadata dicts
            document_ids: Optional list of document IDs
            
        Returns:
            List of document IDs
        """
        if not documents:
            return []

        model = self._get_embedding_model()
        conn = self._get_connection()
        
        # Generate embeddings
        embeddings = model.encode(documents, show_progress_bar=True)
        
        # Generate IDs if not provided
        if document_ids is None:
            import uuid
            document_ids = [str(uuid.uuid4()) for _ in documents]
        
        # Prepare metadata
        if metadatas is None:
            metadatas = [{}] * len(documents)
        
        # Insert into database
        inserted_ids = []
        with conn.cursor() as cur:
            for doc_id, content, metadata, embedding in zip(
                document_ids, documents, metadatas, embeddings
            ):
                try:
                    cur.execute(
                        f"""
                        INSERT INTO {self.table_name} 
                        (document_id, content, metadata, embedding)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (document_id) DO UPDATE
                        SET content = EXCLUDED.content,
                            metadata = EXCLUDED.metadata,
                            embedding = EXCLUDED.embedding,
                            updated_at = CURRENT_TIMESTAMP
                        RETURNING document_id
                        """,
                        (doc_id, content, Json(metadata), embedding.tolist())
                    )
                    result = cur.fetchone()
                    if result:
                        inserted_ids.append(result[0])
                except Exception as e:
                    logger.error(f"Error inserting document {doc_id}: {e}")
                    conn.rollback()
                    raise
            
            conn.commit()
        
        logger.info(f"Inserted {len(inserted_ids)} documents into {self.table_name}")
        return inserted_ids

    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents.
        
        Args:
            query: Query text
            k: Number of results to return
            filter_metadata: Optional metadata filter
            
        Returns:
            List of documents with similarity scores
        """
        model = self._get_embedding_model()
        conn = self._get_connection()
        
        # Generate query embedding
        query_embedding = model.encode([query])[0]
        
        # Build query
        sql = f"""
            SELECT 
                document_id,
                content,
                metadata,
                1 - (embedding <=> %s::vector) AS similarity
            FROM {self.table_name}
        """
        
        params = [query_embedding.tolist()]
        
        # Add metadata filter if provided
        if filter_metadata:
            conditions = []
            for key, value in filter_metadata.items():
                conditions.append(f"metadata @> %s")
                params.append(Json({key: value}))
            sql += " WHERE " + " AND ".join(conditions)
        
        sql += " ORDER BY embedding <=> %s::vector LIMIT %s"
        params.extend([query_embedding.tolist(), k])
        
        # Execute query
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            results = cur.fetchall()
        
        logger.info(f"Found {len(results)} similar documents for query: {query[:50]}...")
        
        return [
            {
                "document_id": row["document_id"],
                "content": row["content"],
                "metadata": row["metadata"],
                "similarity": float(row["similarity"])
            }
            for row in results
        ]

    def delete_documents(self, document_ids: List[str]) -> int:
        """
        Delete documents by IDs.
        
        Args:
            document_ids: List of document IDs to delete
            
        Returns:
            Number of documents deleted
        """
        conn = self._get_connection()
        
        with conn.cursor() as cur:
            cur.execute(
                f"DELETE FROM {self.table_name} WHERE document_id = ANY(%s)",
                (document_ids,)
            )
            deleted_count = cur.rowcount
            conn.commit()
        
        logger.info(f"Deleted {deleted_count} documents from {self.table_name}")
        return deleted_count

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a document by ID.
        
        Args:
            document_id: Document ID
            
        Returns:
            Document dict or None
        """
        conn = self._get_connection()
        
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                f"""
                SELECT document_id, content, metadata, created_at, updated_at
                FROM {self.table_name}
                WHERE document_id = %s
                """,
                (document_id,)
            )
            row = cur.fetchone()
        
        if row:
            return dict(row)
        return None

    def count_documents(self) -> int:
        """Get total number of documents."""
        conn = self._get_connection()
        
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM {self.table_name}")
            count = cur.fetchone()[0]
        
        return count

    def close(self):
        """Close database connection."""
        if self.conn and not self.conn.closed:
            self.conn.close()
            logger.info("Closed database connection")


# Singleton instances
device_vector_store = PGVectorStore("device_embeddings")
feature_vector_store = PGVectorStore("feature_embeddings")
