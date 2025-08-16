#!/usr/bin/env python3
"""
LearnGPT Lightweight - Quick Start Script
Get up and running in minutes with your GTX 1050 Ti
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

def print_banner():
    """Print the welcome banner"""
    print("=" * 60)
    print("🚀 LearnGPT Lightweight - Quick Start")
    print("   Optimized for GTX 1050 Ti (4GB VRAM)")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("📋 Checking Python version...")
    
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required. Current version:", sys.version)
        return False
    
    print(f"✅ Python {sys.version.split()[0]} - Compatible")
    return True

def check_cuda():
    """Check CUDA availability"""
    print("\n🔧 Checking CUDA availability...")
    
    try:
        import torch
        if torch.cuda.is_available():
            device_name = torch.cuda.get_device_name()
            memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            print(f"✅ CUDA available: {device_name} ({memory:.1f}GB)")
            return True
        else:
            print("⚠️  CUDA not available - will use CPU (slower)")
            return False
    except ImportError:
        print("⚠️  PyTorch not installed - will install during setup")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print("Try running: pip install -r requirements.txt manually")
        return False

def setup_database():
    """Setup the database and sample data"""
    print("\n🗄️  Setting up database...")
    
    try:
        subprocess.run([sys.executable, "setup_db.py"], check=True, capture_output=True, text=True)
        print("✅ Database setup completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Database setup failed: {e}")
        return False

def start_server():
    """Start the FastAPI server"""
    print("\n🚀 Starting LearnGPT server...")
    print("   This may take a few moments to load the models...")
    
    try:
        # Start server in background
        process = subprocess.Popen([sys.executable, "app.py"], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        
        # Wait for server to start
        time.sleep(10)
        
        # Check if server is responding
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("✅ Server started successfully!")
                print("   API running at: http://localhost:8000")
                print("   Docs available at: http://localhost:8000/docs")
                return process
            else:
                print("❌ Server not responding properly")
                process.terminate()
                return None
        except requests.exceptions.RequestException:
            print("❌ Server not responding")
            process.terminate()
            return None
            
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return None

def run_tests():
    """Run system tests"""
    print("\n🧪 Running system tests...")
    
    try:
        subprocess.run([sys.executable, "test_system.py"], check=True)
        print("✅ All tests passed!")
        return True
    except subprocess.CalledProcessError:
        print("⚠️  Some tests failed - check the output above")
        return False

def show_next_steps():
    """Show next steps for the user"""
    print("\n" + "=" * 60)
    print("🎉 LearnGPT Lightweight is ready!")
    print("=" * 60)
    print()
    print("📚 What you can do now:")
    print()
    print("1. 🌐 Access the API:")
    print("   • Interactive docs: http://localhost:8000/docs")
    print("   • Health check: http://localhost:8000/health")
    print()
    print("2. 🧪 Test the system:")
    print("   • Run: python test_system.py")
    print()
    print("3. 📖 Learn the API:")
    print("   • Check DEPLOYMENT_GUIDE.md for examples")
    print("   • Use the interactive docs for testing")
    print()
    print("4. 🎯 Try these examples:")
    print("   • Ask: 'Solve x² - 5x + 6 = 0'")
    print("   • Ask: 'What is Newton's second law?'")
    print("   • Ask: 'How do I balance chemical equations?'")
    print()
    print("5. ⚙️  Customize:")
    print("   • Edit config.py for your preferences")
    print("   • Add your own CBSE content")
    print("   • Train custom LoRA adapters")
    print()
    print("🔧 Performance Tips:")
    print("   • Keep concurrent requests under 10")
    print("   • Monitor GPU memory usage")
    print("   • Restart server if memory exceeds 90%")
    print()
    print("📞 Need help? Check DEPLOYMENT_GUIDE.md for troubleshooting")
    print()

def main():
    """Main quick start function"""
    print_banner()
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    check_cuda()
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed at dependency installation")
        sys.exit(1)
    
    # Setup database
    if not setup_database():
        print("\n❌ Setup failed at database setup")
        sys.exit(1)
    
    # Start server
    server_process = start_server()
    if not server_process:
        print("\n❌ Setup failed at server startup")
        sys.exit(1)
    
    # Run tests
    run_tests()
    
    # Show next steps
    show_next_steps()
    
    # Keep server running
    try:
        print("🔄 Server is running. Press Ctrl+C to stop...")
        server_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Stopping server...")
        server_process.terminate()
        print("✅ Server stopped")

if __name__ == "__main__":
    main()
