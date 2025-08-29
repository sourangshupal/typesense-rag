#!/bin/bash

# PDF RAG Assistant - Start Services Script
# This script starts all required services for the application

set -e

echo "🚀 Starting PDF RAG Assistant services..."

# Check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        echo "❌ Docker is not running. Please start Docker first."
        exit 1
    fi
    echo "✅ Docker is running"
}

# Start Typesense
start_typesense() {
    echo "🗄️  Starting Typesense..."
    
    # Check if already running
    if docker-compose ps | grep -q "typesense.*Up"; then
        echo "✅ Typesense is already running"
    else
        docker-compose up -d
        
        # Wait for health check
        echo "⏳ Waiting for Typesense to be ready..."
        for i in {1..30}; do
            if curl -s http://localhost:8108/health > /dev/null 2>&1; then
                echo "✅ Typesense is healthy"
                break
            fi
            if [ $i -eq 30 ]; then
                echo "❌ Typesense failed to start"
                docker-compose logs typesense
                exit 1
            fi
            sleep 1
        done
    fi
}

# Check Python environment
check_python_env() {
    if [ ! -d "venv" ]; then
        echo "❌ Virtual environment not found. Please run setup.sh first."
        exit 1
    fi
    
    source venv/bin/activate
    echo "✅ Virtual environment activated"
    
    # Check key dependencies
    python -c "import streamlit, langchain, typesense" 2>/dev/null || {
        echo "❌ Required dependencies not found. Please run:"
        echo "   pip install -r requirements.txt"
        exit 1
    }
    echo "✅ Dependencies verified"
}

# Check environment configuration
check_env_config() {
    if [ ! -f ".env" ]; then
        echo "❌ .env file not found. Please copy .env.example to .env and configure."
        exit 1
    fi
    
    if grep -q "your_google_api_key_here" .env; then
        echo "⚠️  Warning: Please update your Google API Key in .env file"
    fi
    
    echo "✅ Environment configuration found"
}

# Display service status
show_service_status() {
    echo ""
    echo "📊 Service Status:"
    echo "=================="
    
    # Typesense status
    if curl -s http://localhost:8108/health > /dev/null 2>&1; then
        echo "✅ Typesense: Running (http://localhost:8108)"
    else
        echo "❌ Typesense: Not responding"
    fi
    
    # Docker containers
    echo ""
    echo "🐳 Docker Containers:"
    docker-compose ps
}

# Start Streamlit app
start_streamlit() {
    echo ""
    echo "🌟 Starting Streamlit application..."
    echo "📝 The app will open in your browser at: http://localhost:8501"
    echo ""
    echo "Press Ctrl+C to stop the application"
    echo ""
    
    source venv/bin/activate
    python run_app.py
}

# Main execution
main() {
    check_docker
    start_typesense
    check_python_env
    check_env_config
    show_service_status
    
    # Ask user if they want to start Streamlit
    echo ""
    read -p "🚀 Start Streamlit application? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        start_streamlit
    else
        echo ""
        echo "✅ Services are ready. Start the app manually with:"
        echo "   source venv/bin/activate"
        echo "   streamlit run src/app.py"
    fi
}

# Run main function
main "$@"