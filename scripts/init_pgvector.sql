-- Initialize PGVector extension and create tables
-- This script runs automatically when PostgreSQL container starts

-- Enable the pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create embeddings table for device documentation
CREATE TABLE IF NOT EXISTS device_embeddings (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR(255) UNIQUE NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB,
    embedding vector(384),  -- 384 dimensions for all-MiniLM-L6-v2
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create embeddings table for feature documentation
CREATE TABLE IF NOT EXISTS feature_embeddings (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR(255) UNIQUE NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB,
    embedding vector(384),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create conversations table for chat history
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(255) UNIQUE NOT NULL,
    user_id VARCHAR(255),
    messages JSONB,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for faster similarity search
CREATE INDEX IF NOT EXISTS device_embedding_idx ON device_embeddings 
USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

CREATE INDEX IF NOT EXISTS feature_embedding_idx ON feature_embeddings 
USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Create indexes for metadata queries
CREATE INDEX IF NOT EXISTS device_metadata_idx ON device_embeddings USING gin(metadata);
CREATE INDEX IF NOT EXISTS feature_metadata_idx ON feature_embeddings USING gin(metadata);

-- Create index for conversation lookups
CREATE INDEX IF NOT EXISTS conversation_id_idx ON conversations(conversation_id);
CREATE INDEX IF NOT EXISTS user_id_idx ON conversations(user_id);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_device_embeddings_updated_at BEFORE UPDATE ON device_embeddings
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_feature_embeddings_updated_at BEFORE UPDATE ON feature_embeddings
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_conversations_updated_at BEFORE UPDATE ON conversations
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO genie_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO genie_user;

-- Insert sample data (optional - for testing)
-- Device documentation sample
INSERT INTO device_embeddings (document_id, content, metadata) VALUES
('device-x-001', 'Device X is a smart IoT sensor that supports WiFi and Bluetooth connectivity. It requires firmware version 2.0 or higher.', 
 '{"type": "device", "category": "sensor", "name": "Device X"}'::jsonb)
ON CONFLICT (document_id) DO NOTHING;

-- Feature documentation sample
INSERT INTO feature_embeddings (document_id, content, metadata) VALUES
('feature-analytics-001', 'The Analytics Dashboard provides real-time insights into device performance, uptime metrics, and alert notifications.',
 '{"type": "feature", "category": "analytics", "name": "Analytics Dashboard"}'::jsonb)
ON CONFLICT (document_id) DO NOTHING;

-- Success message
DO $$
BEGIN
    RAISE NOTICE 'PGVector initialization complete!';
    RAISE NOTICE 'Created tables: device_embeddings, feature_embeddings, conversations';
    RAISE NOTICE 'Indexes created for fast similarity search';
END $$;
