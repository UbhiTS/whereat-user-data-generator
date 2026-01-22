"""Script to explore CosmosDB structure."""
import os
from azure.cosmos import CosmosClient
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# CosmosDB connection details from environment
ENDPOINT = os.getenv("COSMOS_ENDPOINT")
KEY = os.getenv("COSMOS_KEY")

if not ENDPOINT or not KEY:
    raise ValueError("Missing required environment variables. Please set COSMOS_ENDPOINT and COSMOS_KEY in .env file.")

# Initialize the Cosmos client
client = CosmosClient(ENDPOINT, KEY)

# List all databases
print("=== Databases ===")
databases = list(client.list_databases())
for db in databases:
    print(f"\nDatabase: {db['id']}")
    database = client.get_database_client(db['id'])
    
    # List all containers in each database
    print("  Containers:")
    containers = list(database.list_containers())
    for container in containers:
        print(f"    - {container['id']}")
        print(f"      Partition Key: {container.get('partitionKey', {})}")
        
        # Get a sample document from each container
        container_client = database.get_container_client(container['id'])
        try:
            items = list(container_client.query_items(
                query="SELECT * FROM c OFFSET 0 LIMIT 2",
                enable_cross_partition_query=True
            ))
            if items:
                print(f"      Sample document structure:")
                for item in items:
                    # Remove system properties for cleaner output
                    clean_item = {k: v for k, v in item.items() if not k.startswith('_')}
                    print(f"        {json.dumps(clean_item, indent=8, default=str)}")
        except Exception as e:
            print(f"      Could not fetch sample: {e}")
