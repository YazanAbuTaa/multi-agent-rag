# Infrastructure Setup Guide

Complete guide to setting up Redis and PGVector locally for the Genie Multi-Agent System.

## 🎯 Overview

This project uses:
- **PostgreSQL with PGVector** - Vector database for RAG (semantic search)
- **Redis** - Caching and conversation state management
- **Docker Compose** - Easy orchestration of all services

---

## 🚀 Quick Start

### 1. Start All Services

```powershell
# Start everything (PostgreSQL, Redis, Prometheus, Grafana, API)
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 2. Verify Services

```powershell
# Check PostgreSQL
docker exec -it genie-postgres psql -U genie_user -d genie_db -c "\dt"

# Check Redis
docker exec -it genie-redis redis-cli ping
# Expected output: PONG

# Check PGVector extension
docker exec -it genie-postgres psql -U genie_user -d genie_db -c "SELECT * FROM pg_extension WHERE extname='vector';"
```

### 3. Populate Vector Store

```powershell
# Install dependencies first (if not using Docker for this)
pip install -r requirements.txt

# Run population script
python scripts/populate_vector_store.py
```

---

## 📦 PostgreSQL with PGVector

### What is PGVector?

PGVector adds vector similarity search to PostgreSQL, perfect for:
- Semantic search (RAG)
- Embeddings storage
- Similarity queries
- Production-grade reliability

### Configuration

**Connection Details:**
- Host: `localhost` (outside Docker) or `postgres` (inside Docker)
- Port: `5432`
- Database: `genie_db`
- User: `genie_user`
- Password: `genie_password`

**Connection String:**
```
postgresql://genie_user:genie_password@localhost:5432/genie_db
```

### Tables Created

1. **device_embeddings** - Device documentation
   - `id` - Primary key
   - `document_id` - Unique document identifier
   - `content` - Document text
   - `metadata` - JSON metadata
   - `embedding` - 384-dim vector (all-MiniLM-L6-v2)
   - `created_at`, `updated_at` - Timestamps

2. **feature_embeddings** - Feature documentation
   - Same structure as device_embeddings

3. **conversations** - Chat history
   - `conversation_id` - Unique conversation ID
   - `user_id` - User identifier
   - `messages` - JSON array of messages
   - `metadata` - Additional context

### Indexes

- **IVFFlat indexes** on embeddings for fast similarity search
- **GIN indexes** on metadata for JSON queries
- **B-tree indexes** on IDs for fast lookups

### Manual Operations

```powershell
# Connect to PostgreSQL
docker exec -it genie-postgres psql -U genie_user -d genie_db

# List tables
\dt

# Check row counts
SELECT 'device_embeddings' as table_name, COUNT(*) FROM device_embeddings
UNION ALL
SELECT 'feature_embeddings', COUNT(*) FROM feature_embeddings
UNION ALL
SELECT 'conversations', COUNT(*) FROM conversations;

# Sample similarity search (example)
SELECT document_id, content, 
       1 - (embedding <=> '[0.1, 0.2, ...]'::vector) as similarity
FROM device_embeddings
ORDER BY embedding <=> '[0.1, 0.2, ...]'::vector
LIMIT 5;

# Exit
\q
```

### Backup & Restore

```powershell
# Backup
docker exec genie-postgres pg_dump -U genie_user genie_db > backup.sql

# Restore
cat backup.sql | docker exec -i genie-postgres psql -U genie_user -d genie_db
```

---

## 🔴 Redis

### What is Redis?

Redis is used for:
- **Caching** - LLM responses, API results
- **Session Management** - Conversation state
- **Rate Limiting** - API throttling
- **Pub/Sub** - Real-time notifications

### Configuration

**Connection Details:**
- Host: `localhost` (outside Docker) or `redis` (inside Docker)
- Port: `6379`
- Database: `0` (default)
- Max Memory: `256MB`
- Eviction Policy: `allkeys-lru` (remove least recently used)

**Connection String:**
```
redis://localhost:6379/0
```

### Redis Data Persistence

- **AOF (Append-Only File)** enabled for durability
- Data persisted to Docker volume `redis-data`

### Manual Operations

```powershell
# Connect to Redis CLI
docker exec -it genie-redis redis-cli

# Test connection
PING
# Expected: PONG

# Check info
INFO

# List all keys
KEYS *

# Get a value
GET some_key

# Check memory usage
INFO memory

# Clear all data (careful!)
FLUSHALL

# Exit
EXIT
```

### Common Redis Commands

```bash
# Set a value
SET mykey "myvalue"

# Get a value
GET mykey

# Set with expiration (60 seconds)
SETEX tempkey 60 "temporary value"

# Increment a counter
INCR counter

# Hash operations (for objects)
HSET user:1 name "John" email "john@example.com"
HGET user:1 name
HGETALL user:1

# List operations
LPUSH mylist "item1"
LPUSH mylist "item2"
LRANGE mylist 0 -1
```

---

## 🔧 Troubleshooting

### PostgreSQL Issues

**Issue: Can't connect to PostgreSQL**
```powershell
# Check if container is running
docker ps | findstr postgres

# Check logs
docker logs genie-postgres

# Restart PostgreSQL
docker-compose restart postgres

# Verify port is not in use
netstat -ano | findstr :5432
```

**Issue: PGVector extension not found**
```powershell
# Verify extension is installed
docker exec -it genie-postgres psql -U genie_user -d genie_db -c "SELECT * FROM pg_extension;"

# Recreate extension
docker exec -it genie-postgres psql -U genie_user -d genie_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

**Issue: Permission denied**
```powershell
# Grant permissions
docker exec -it genie-postgres psql -U genie_user -d genie_db -c "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO genie_user;"
```

### Redis Issues

**Issue: Can't connect to Redis**
```powershell
# Check if container is running
docker ps | findstr redis

# Check logs
docker logs genie-redis

# Restart Redis
docker-compose restart redis

# Test connection
docker exec -it genie-redis redis-cli PING
```

**Issue: Out of memory**
```powershell
# Check memory usage
docker exec -it genie-redis redis-cli INFO memory

# Flush all data
docker exec -it genie-redis redis-cli FLUSHALL

# Increase max memory (edit docker-compose.yml)
# Change: --maxmemory 512mb
```

**Issue: Connection refused from app**
```powershell
# Check network
docker network inspect genie-multi-agent-rag-tools_genie-network

# Verify Redis is in network
docker inspect genie-redis | findstr NetworkMode
```

---

## 📊 Monitoring

### PostgreSQL Monitoring

```sql
-- Active connections
SELECT count(*) FROM pg_stat_activity;

-- Database size
SELECT pg_size_pretty(pg_database_size('genie_db'));

-- Table sizes
SELECT schemaname, tablename, 
       pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Slow queries
SELECT query, calls, total_time, mean_time
FROM pg_stat_statements
ORDER BY total_time DESC
LIMIT 10;
```

### Redis Monitoring

```bash
# Monitor commands in real-time
redis-cli MONITOR

# Get statistics
redis-cli INFO stats

# Check connected clients
redis-cli CLIENT LIST

# Memory usage
redis-cli INFO memory
```

---

## 🔄 Data Management

### Adding Documents to Vector Store

```python
from src.utils.vector_store import device_vector_store

# Add single document
device_vector_store.add_documents(
    documents=["Your device documentation here"],
    metadatas=[{"type": "device", "name": "Device XYZ"}],
    document_ids=["device-xyz-001"]
)

# Search
results = device_vector_store.similarity_search(
    "How do I connect my device?",
    k=5
)

for result in results:
    print(f"Similarity: {result['similarity']:.4f}")
    print(f"Content: {result['content'][:100]}...")
```

### Clearing Data

```powershell
# Clear PostgreSQL data
docker exec -it genie-postgres psql -U genie_user -d genie_db -c "TRUNCATE device_embeddings, feature_embeddings, conversations CASCADE;"

# Clear Redis data
docker exec -it genie-redis redis-cli FLUSHALL

# Remove volumes (nuclear option - deletes everything)
docker-compose down -v
```

---

## 🎯 Production Considerations

### PostgreSQL

- [ ] Use strong passwords
- [ ] Enable SSL/TLS connections
- [ ] Set up regular backups
- [ ] Monitor disk space
- [ ] Tune connection pool size
- [ ] Set up replication for HA
- [ ] Configure pgBouncer for connection pooling

### Redis

- [ ] Use strong passwords (AUTH)
- [ ] Enable TLS
- [ ] Set up persistence strategy (AOF + RDB)
- [ ] Configure sentinel for HA
- [ ] Monitor memory usage
- [ ] Set appropriate maxmemory
- [ ] Use Redis Cluster for scaling

---

## 📚 Additional Resources

- [PGVector Documentation](https://github.com/pgvector/pgvector)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/docs/)
- [Sentence Transformers](https://www.sbert.net/)

---

## ✅ Verification Checklist

After setup, verify:

- [ ] PostgreSQL is running (`docker ps`)
- [ ] Redis is running (`docker ps`)
- [ ] PGVector extension is installed
- [ ] Tables are created (device_embeddings, feature_embeddings, conversations)
- [ ] Indexes are created
- [ ] Sample data is loaded
- [ ] Can connect from application
- [ ] Similarity search works
- [ ] Redis PING returns PONG

---

**🎉 You're all set! Your infrastructure is ready for the Genie Multi-Agent System.**
