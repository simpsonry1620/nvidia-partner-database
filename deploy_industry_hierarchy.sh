#!/bin/bash

# Industry Hierarchy Deployment Script
# This script implements the new industry hierarchy system

set -e

echo "=== NVIDIA Partner Database - Industry Hierarchy Deployment ==="
echo

# Check if we're in the right directory
if [ ! -f "docker-compose.yml" ]; then
    echo "Error: Please run this script from the project root directory"
    exit 1
fi

# Function to check if Docker containers are running
check_containers() {
    if ! docker-compose ps | grep -q "Up"; then
        echo "Starting Docker containers..."
        docker-compose up -d
        echo "Waiting for containers to be ready..."
        sleep 10
    fi
}

# Function to run database migration
run_migration() {
    echo "Running database migration..."
    docker exec -it nvidia-partner-app alembic upgrade head
    echo "Migration completed successfully!"
}

# Function to seed industry hierarchy data
seed_data() {
    echo "Seeding industry hierarchy data..."
    python scripts/seed_industry_hierarchy.py
    echo "Data seeding completed!"
}

# Function to test the API
test_api() {
    echo "Testing industry hierarchy API endpoints..."
    
    # Test basic endpoint
    echo "Testing GET /api/v1/industry-hierarchies/?level=0..."
    curl -s "http://localhost:8000/api/v1/industry-hierarchies/?level=0" | jq '.[0:3] | .[].name' || echo "API test failed - check if server is running"
    
    echo "Testing GET /api/v1/industry-hierarchies/us-public-sector..."
    curl -s "http://localhost:8000/api/v1/industry-hierarchies/us-public-sector" | jq '.name' || echo "API test failed - check if server is running"
    
    echo "API tests completed!"
}

# Function to show next steps
show_next_steps() {
    echo
    echo "=== Deployment Complete! ==="
    echo
    echo "Next steps:"
    echo "1. Review the API documentation at: http://localhost:8000/docs"
    echo "2. Test the industry hierarchy endpoints"
    echo "3. Update your frontend applications to use the new API"
    echo "4. Migrate existing customers to the new industry classification system"
    echo
    echo "Key API endpoints:"
    echo "- GET /api/v1/industry-hierarchies/ - List all hierarchies"
    echo "- GET /api/v1/industry-hierarchies/tree - Get hierarchical tree"
    echo "- GET /api/v1/industry-hierarchies/search?q=term - Search hierarchies"
    echo "- GET /api/v1/industry-hierarchies/us-public-sector - US Public Sector tree"
    echo
    echo "Documentation:"
    echo "- See INDUSTRY_HIERARCHY_IMPLEMENTATION.md for detailed usage"
    echo "- API schema available at /docs endpoint"
}

# Main deployment process
main() {
    echo "Starting deployment process..."
    echo
    
    # Step 1: Check and start containers
    check_containers
    
    # Step 2: Run migration
    run_migration
    
    # Step 3: Seed data
    seed_data
    
    # Step 4: Test API
    test_api
    
    # Step 5: Show next steps
    show_next_steps
}

# Run main function
main "$@"
