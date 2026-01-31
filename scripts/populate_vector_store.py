"""Script to populate vector store with sample data."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.vector_store import device_vector_store, feature_vector_store
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def populate_device_docs():
    """Populate device documentation."""
    logger.info("Populating device documentation...")
    
    documents = [
        "Device X is a smart IoT sensor that supports WiFi (802.11ac) and Bluetooth 5.0 connectivity. It requires firmware version 2.0 or higher for full functionality.",
        "To integrate Device X, configure the API endpoint using the device management console. The device communicates via MQTT protocol on port 1883.",
        "Device Y is compatible with all major IoT platforms including AWS IoT, Azure IoT Hub, and Google Cloud IoT. It supports OTA firmware updates.",
        "The Device Manager API allows programmatic control of all connected devices. Authentication requires an API key with device:manage permissions.",
        "Device Z features advanced analytics capabilities including real-time monitoring, predictive maintenance alerts, and energy consumption tracking.",
        "For troubleshooting connection issues, check that the device firmware is up to date and verify network firewall rules allow MQTT traffic.",
        "Bulk device provisioning is available through the CSV import feature. Each device requires a unique serial number and activation key.",
        "Device security uses TLS 1.3 encryption for all communications. Certificates must be renewed annually through the device portal.",
    ]
    
    metadatas = [
        {"type": "device", "category": "connectivity", "device": "Device X"},
        {"type": "device", "category": "integration", "device": "Device X"},
        {"type": "device", "category": "compatibility", "device": "Device Y"},
        {"type": "device", "category": "api", "device": "all"},
        {"type": "device", "category": "features", "device": "Device Z"},
        {"type": "device", "category": "troubleshooting", "device": "all"},
        {"type": "device", "category": "provisioning", "device": "all"},
        {"type": "device", "category": "security", "device": "all"},
    ]
    
    document_ids = [f"device-doc-{i:03d}" for i in range(len(documents))]
    
    device_vector_store.add_documents(
        documents=documents,
        metadatas=metadatas,
        document_ids=document_ids
    )
    
    logger.info(f"Added {len(documents)} device documents")


def populate_feature_docs():
    """Populate feature documentation."""
    logger.info("Populating feature documentation...")
    
    documents = [
        "The Analytics Dashboard provides real-time insights into device performance, uptime metrics, alert notifications, and historical trends.",
        "User Management features include role-based access control (RBAC), single sign-on (SSO) support, and multi-factor authentication (MFA).",
        "The Alert System can be configured to send notifications via email, SMS, Slack, or webhook. Custom alert rules support complex conditions.",
        "Data Export functionality supports CSV, JSON, and API endpoints. Historical data can be exported for up to 2 years.",
        "The Mobile App is available for iOS and Android, providing full device management capabilities on the go.",
        "Automation Rules allow you to create triggers and actions based on device states, sensor readings, or time schedules.",
        "The Reporting Engine generates customizable reports with charts, tables, and KPIs. Reports can be scheduled for automatic delivery.",
        "API Rate Limits: Free tier allows 1000 requests/hour, Pro tier allows 10,000 requests/hour, Enterprise tier has no limits.",
    ]
    
    metadatas = [
        {"type": "feature", "category": "analytics", "tier": "all"},
        {"type": "feature", "category": "security", "tier": "pro"},
        {"type": "feature", "category": "notifications", "tier": "all"},
        {"type": "feature", "category": "data", "tier": "pro"},
        {"type": "feature", "category": "mobile", "tier": "all"},
        {"type": "feature", "category": "automation", "tier": "pro"},
        {"type": "feature", "category": "reporting", "tier": "enterprise"},
        {"type": "feature", "category": "api", "tier": "all"},
    ]
    
    document_ids = [f"feature-doc-{i:03d}" for i in range(len(documents))]
    
    feature_vector_store.add_documents(
        documents=documents,
        metadatas=metadatas,
        document_ids=document_ids
    )
    
    logger.info(f"Added {len(documents)} feature documents")


def main():
    """Main function."""
    try:
        logger.info("Starting vector store population...")
        
        # Populate both stores
        populate_device_docs()
        populate_feature_docs()
        
        # Print stats
        device_count = device_vector_store.count_documents()
        feature_count = feature_vector_store.count_documents()
        
        logger.info(f"✅ Vector store populated successfully!")
        logger.info(f"Device documents: {device_count}")
        logger.info(f"Feature documents: {feature_count}")
        
        # Test similarity search
        logger.info("\n🔍 Testing similarity search...")
        results = device_vector_store.similarity_search("How do I connect Device X?", k=3)
        
        logger.info(f"Found {len(results)} similar documents:")
        for i, result in enumerate(results, 1):
            logger.info(f"\n{i}. Similarity: {result['similarity']:.4f}")
            logger.info(f"   Content: {result['content'][:100]}...")
        
    except Exception as e:
        logger.error(f"Error populating vector store: {e}", exc_info=True)
        sys.exit(1)
    finally:
        # Clean up connections
        device_vector_store.close()
        feature_vector_store.close()


if __name__ == "__main__":
    main()
