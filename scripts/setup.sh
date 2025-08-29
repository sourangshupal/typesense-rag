#!/bin/bash

# PDF RAG Assistant - Setup Script
# This script sets up the complete environment for the PDF RAG Assistant

set -e

echo "🚀 Setting up PDF RAG Assistant with Typesense..."

# Check if Python 3.12+ is available
check_python() {
    if command -v python3.12 &> /dev/null; then
        PYTHON_CMD=python3.12
    elif command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
        if (( $(echo "$PYTHON_VERSION >= 3.12" | bc -l) )); then
            PYTHON_CMD=python3
        else
            echo "❌ Python 3.12+ is required. Found Python $PYTHON_VERSION"
            exit 1
        fi
    else
        echo "❌ Python 3.12+ is required but not found"
        exit 1
    fi
    echo "✅ Using Python: $($PYTHON_CMD --version)"
}

# Check if Docker is available
check_docker() {
    if ! command -v docker &> /dev/null; then
        echo "❌ Docker is required but not installed"
        echo "Please install Docker: https://docs.docker.com/get-docker/"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        echo "❌ Docker Compose is required but not installed"
        echo "Please install Docker Compose: https://docs.docker.com/compose/install/"
        exit 1
    fi
    
    echo "✅ Docker: $(docker --version)"
    echo "✅ Docker Compose: $(docker-compose --version)"
}

# Create virtual environment
setup_python_env() {
    echo "📦 Setting up Python virtual environment..."
    
    if [ -d "venv" ]; then
        echo "⚠️  Virtual environment already exists. Removing..."
        rm -rf venv
    fi
    
    $PYTHON_CMD -m venv venv
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    echo "✅ Virtual environment created and activated"
}

# Install Python dependencies
install_dependencies() {
    echo "📦 Installing Python dependencies..."
    
    if [ ! -f "requirements.txt" ]; then
        echo "❌ requirements.txt not found"
        exit 1
    fi
    
    pip install -r requirements.txt
    echo "✅ Dependencies installed successfully"
}

# Setup environment file
setup_env_file() {
    echo "⚙️  Setting up environment configuration..."
    
    if [ ! -f ".env" ]; then
        if [ -f ".env.example" ]; then
            cp .env.example .env
            echo "✅ Created .env file from template"
            echo "⚠️  Please edit .env file and add your Google API Key"
        else
            echo "❌ .env.example not found"
            exit 1
        fi
    else
        echo "⚠️  .env file already exists, skipping..."
    fi
}

# Setup Typesense
setup_typesense() {
    echo "🗄️  Setting up Typesense..."
    
    # Create data directory
    mkdir -p data/typesense-data
    
    # Stop any existing containers
    docker-compose down 2>/dev/null || true
    
    # Pull and start Typesense
    echo "🐳 Starting Typesense container..."
    docker-compose up -d
    
    # Wait for Typesense to be ready
    echo "⏳ Waiting for Typesense to start..."
    for i in {1..30}; do
        if curl -s http://localhost:8108/health > /dev/null 2>&1; then
            echo "✅ Typesense is running and healthy"
            break
        fi
        if [ $i -eq 30 ]; then
            echo "❌ Typesense failed to start within 30 seconds"
            echo "Check logs with: docker-compose logs typesense"
            exit 1
        fi
        sleep 1
    done
}

# Verify installation
verify_installation() {
    echo "🔍 Verifying installation..."
    
    # Check Python environment
    if [ ! -d "venv" ]; then
        echo "❌ Virtual environment not found"
        return 1
    fi
    
    source venv/bin/activate
    
    # Check key packages
    python -c "import langchain; print('✅ LangChain:', langchain.__version__)" || echo "❌ LangChain not installed"
    python -c "import streamlit; print('✅ Streamlit:', streamlit.__version__)" || echo "❌ Streamlit not installed"
    python -c "import typesense; print('✅ Typesense client installed')" || echo "❌ Typesense client not installed"
    python -c "import docling; print('✅ Docling installed')" || echo "❌ Docling not installed"
    
    # Check Typesense health
    if curl -s http://localhost:8108/health > /dev/null; then
        echo "✅ Typesense server is healthy"
    else
        echo "❌ Typesense server is not responding"
        return 1
    fi
    
    # Check environment file
    if [ -f ".env" ]; then
        echo "✅ Environment file exists"
        if grep -q "GOOGLE_API_KEY=your_google_api_key_here" .env; then
            echo "⚠️  Please update your Google API Key in .env file"
        fi
    else
        echo "❌ Environment file missing"
        return 1
    fi
    
    echo "✅ Installation verification completed"
}

# Print next steps
print_next_steps() {
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "📋 Next steps:"
    echo "1. Edit .env file and add your Google API Key:"
    echo "   GOOGLE_API_KEY=your_actual_api_key_here"
    echo ""
    echo "2. Activate the virtual environment:"
    echo "   source venv/bin/activate"
    echo ""
    echo "3. Start the application:"
    echo "   streamlit run src/app.py"
    echo ""
    echo "4. Open your browser and go to:"
    echo "   http://localhost:8501"
    echo ""
    echo "🔧 Useful commands:"
    echo "   - Start Typesense: docker-compose up -d"
    echo "   - Stop Typesense: docker-compose down"
    echo "   - View logs: docker-compose logs typesense"
    echo "   - Health check: curl http://localhost:8108/health"
    echo ""
    echo "📚 For more information, see README.md"
}

# Main execution
main() {
    echo "Starting setup process..."
    
    check_python
    check_docker
    setup_python_env
    install_dependencies
    setup_env_file
    setup_typesense
    verify_installation
    print_next_steps
}

# Run main function
main "$@"