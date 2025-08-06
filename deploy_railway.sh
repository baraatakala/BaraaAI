#!/bin/bash

# Enhanced Railway Deployment Script for DDS Academy Building Defect Detector
# Optimized deployment with comprehensive checks

echo "🚀 DDS Academy Building Defect Detector - Railway Deployment"
echo "============================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Pre-deployment checks
echo "🔍 Running pre-deployment checks..."

# Check if required files exist
required_files=("app.py" "requirements.txt" "Procfile" "runtime.txt")
for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        print_status "Found $file"
    else
        print_error "Missing required file: $file"
        exit 1
    fi
done

# Check Python version
python_version=$(python3 --version 2>&1)
print_info "Python version: $python_version"

# Check if virtual environment is activated
if [[ "$VIRTUAL_ENV" != "" ]]; then
    print_status "Virtual environment is active: $VIRTUAL_ENV"
else
    print_warning "No virtual environment detected - consider using one"
fi

# Install/update dependencies
echo "📦 Installing dependencies..."
if command -v pip3 &> /dev/null; then
    pip3 install -r requirements.txt
    print_status "Dependencies installed"
else
    print_error "pip3 not found"
    exit 1
fi

# Run pre-deployment check script
if [ -f "pre_deployment_check.py" ]; then
    echo "🧪 Running comprehensive pre-deployment checks..."
    python3 pre_deployment_check.py
    if [ $? -eq 0 ]; then
        print_status "Pre-deployment checks passed"
    else
        print_error "Pre-deployment checks failed"
        exit 1
    fi
else
    print_warning "pre_deployment_check.py not found - skipping detailed checks"
fi

# Test application locally
echo "🧪 Testing application locally..."
timeout 10s python3 app.py &
app_pid=$!
sleep 5

# Check if app is running
if kill -0 $app_pid 2>/dev/null; then
    print_status "Application starts successfully"
    kill $app_pid 2>/dev/null
else
    print_error "Application failed to start"
    exit 1
fi

# Check Railway CLI
if command -v railway &> /dev/null; then
    print_status "Railway CLI is installed"
    
    # Check if logged in
    if railway whoami &> /dev/null; then
        print_status "Logged into Railway"
    else
        print_error "Not logged into Railway - run 'railway login'"
        exit 1
    fi
else
    print_error "Railway CLI not found - install with: npm install -g @railway/cli"
    exit 1
fi

# Deploy to Railway
echo "🚀 Deploying to Railway..."
railway up

if [ $? -eq 0 ]; then
    print_status "Deployment successful!"
    
    echo ""
    echo "🎉 Deployment Complete!"
    echo "===================="
    print_info "Your DDS Academy Building Defect Detector is now live on Railway!"
    print_info "Check your Railway dashboard for the live URL"
    print_info "Monitor logs with: railway logs"
    print_info "View metrics at: https://your-app.railway.app/metrics"
    print_info "Health check at: https://your-app.railway.app/health"
    
else
    print_error "Deployment failed"
    print_info "Check Railway logs with: railway logs"
    exit 1
fi

echo ""
echo "📊 Next Steps:"
echo "1. Verify your application is running at the Railway URL"
echo "2. Test file upload functionality"
echo "3. Check analytics dashboard"
echo "4. Monitor application health"
echo "5. Set up custom domain (optional)"
echo ""
echo "🏆 Good luck with the DDS Academy Competition!"
