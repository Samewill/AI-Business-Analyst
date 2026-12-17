# Langfuse Setup Script for Windows/PowerShell
# This script helps you set up Langfuse tracing for the Business Assistant AI

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "  Business Assistant AI - Langfuse Setup" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
Write-Host "Checking Docker installation..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "✓ Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker not found. Please install Docker Desktop for Windows." -ForegroundColor Red
    Write-Host "  Download from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

# Check if docker-compose is available
Write-Host "Checking Docker Compose..." -ForegroundColor Yellow
try {
    $composeVersion = docker compose version
    Write-Host "✓ Docker Compose found: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker Compose not found. Please update Docker Desktop." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Choose your Langfuse setup option:" -ForegroundColor Cyan
Write-Host "  1. Self-Hosted (Local Docker - Recommended for privacy)"
Write-Host "  2. Cloud Hosted (Langfuse Cloud)"
Write-Host "  3. Skip setup (I'll configure manually)"
Write-Host ""

$choice = Read-Host "Enter your choice (1, 2, or 3)"

if ($choice -eq "1") {
    Write-Host ""
    Write-Host "Starting Self-Hosted Langfuse..." -ForegroundColor Cyan
    Write-Host ""
    
    # Check if services are already running
    $running = docker ps --filter "name=langfuse" --format "{{.Names}}"
    if ($running) {
        Write-Host "Langfuse containers are already running." -ForegroundColor Yellow
        $restart = Read-Host "Do you want to restart them? (y/n)"
        if ($restart -eq "y") {
            Write-Host "Stopping existing containers..." -ForegroundColor Yellow
            docker compose -f docker-compose.langfuse.yml down
            Start-Sleep -Seconds 2
        } else {
            Write-Host "Keeping existing containers running." -ForegroundColor Green
        }
    }
    
    if (-not $running -or $restart -eq "y") {
        Write-Host "Starting Langfuse services (PostgreSQL, Redis, Langfuse)..." -ForegroundColor Yellow
        docker compose -f docker-compose.langfuse.yml up -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Langfuse services started successfully!" -ForegroundColor Green
            Write-Host ""
            Write-Host "Waiting for Langfuse to be ready (30 seconds)..." -ForegroundColor Yellow
            Start-Sleep -Seconds 30
            
            Write-Host ""
            Write-Host "==================================================" -ForegroundColor Green
            Write-Host "  Langfuse is now running!" -ForegroundColor Green
            Write-Host "==================================================" -ForegroundColor Green
            Write-Host ""
            Write-Host "Next steps:" -ForegroundColor Cyan
            Write-Host "1. Open browser: http://localhost:3000" -ForegroundColor White
            Write-Host "2. Sign up / Create account" -ForegroundColor White
            Write-Host "3. Go to Settings → API Keys" -ForegroundColor White
            Write-Host "4. Create new API key" -ForegroundColor White
            Write-Host "5. Copy the Public Key (pk-lf-...) and Secret Key (sk-lf-...)" -ForegroundColor White
            Write-Host ""
            
            # Ask if user wants to update .env
            $updateEnv = Read-Host "Do you want to update .env with your API keys now? (y/n)"
            if ($updateEnv -eq "y") {
                Write-Host ""
                Write-Host "Please enter your Langfuse API keys:" -ForegroundColor Cyan
                $publicKey = Read-Host "Public Key (pk-lf-...)"
                $secretKey = Read-Host "Secret Key (sk-lf-...)"
                
                # Update .env file
                $envPath = ".env"
                $envContent = Get-Content $envPath -Raw
                
                # Replace placeholder keys
                $envContent = $envContent -replace 'LANGFUSE_PUBLIC_KEY=.*', "LANGFUSE_PUBLIC_KEY=$publicKey"
                $envContent = $envContent -replace 'LANGFUSE_SECRET_KEY=.*', "LANGFUSE_SECRET_KEY=$secretKey"
                $envContent = $envContent -replace 'TRACING_ENABLED=.*', 'TRACING_ENABLED=true'
                $envContent = $envContent -replace 'LANGFUSE_HOST=.*', 'LANGFUSE_HOST=http://localhost:3000'
                
                Set-Content -Path $envPath -Value $envContent
                
                Write-Host "✓ .env file updated successfully!" -ForegroundColor Green
            } else {
                Write-Host ""
                Write-Host "Remember to update these values in .env:" -ForegroundColor Yellow
                Write-Host "  TRACING_ENABLED=true" -ForegroundColor White
                Write-Host "  LANGFUSE_PUBLIC_KEY=your-public-key" -ForegroundColor White
                Write-Host "  LANGFUSE_SECRET_KEY=your-secret-key" -ForegroundColor White
                Write-Host "  LANGFUSE_HOST=http://localhost:3000" -ForegroundColor White
            }
        } else {
            Write-Host "✗ Failed to start Langfuse services." -ForegroundColor Red
            Write-Host "Check Docker logs: docker compose -f docker-compose.langfuse.yml logs" -ForegroundColor Yellow
            exit 1
        }
    }
    
} elseif ($choice -eq "2") {
    Write-Host ""
    Write-Host "Cloud Setup Instructions:" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. Go to https://cloud.langfuse.com" -ForegroundColor White
    Write-Host "2. Sign up for a free account" -ForegroundColor White
    Write-Host "3. Create a new project" -ForegroundColor White
    Write-Host "4. Go to Settings → API Keys" -ForegroundColor White
    Write-Host "5. Create new API key" -ForegroundColor White
    Write-Host ""
    
    $proceed = Read-Host "Have you created your cloud account and API keys? (y/n)"
    if ($proceed -eq "y") {
        Write-Host ""
        Write-Host "Please enter your Langfuse Cloud API keys:" -ForegroundColor Cyan
        $publicKey = Read-Host "Public Key (pk-lf-...)"
        $secretKey = Read-Host "Secret Key (sk-lf-...)"
        
        # Update .env file
        $envPath = ".env"
        $envContent = Get-Content $envPath -Raw
        
        $envContent = $envContent -replace 'LANGFUSE_PUBLIC_KEY=.*', "LANGFUSE_PUBLIC_KEY=$publicKey"
        $envContent = $envContent -replace 'LANGFUSE_SECRET_KEY=.*', "LANGFUSE_SECRET_KEY=$secretKey"
        $envContent = $envContent -replace 'TRACING_ENABLED=.*', 'TRACING_ENABLED=true'
        $envContent = $envContent -replace 'LANGFUSE_HOST=.*', 'LANGFUSE_HOST=https://cloud.langfuse.com'
        
        Set-Content -Path $envPath -Value $envContent
        
        Write-Host "✓ .env file updated for cloud setup!" -ForegroundColor Green
    }
    
} else {
    Write-Host ""
    Write-Host "Setup skipped. Configure manually using LANGFUSE_SETUP.md" -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "  Testing Langfuse Integration" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

# Test if langfuse package is installed
Write-Host "Checking Langfuse Python package..." -ForegroundColor Yellow
try {
    & .\.venv\Scripts\python.exe -c "from langfuse import Langfuse; print('Langfuse package installed')" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Langfuse Python package found" -ForegroundColor Green
    } else {
        Write-Host "⚠ Langfuse package not found. Installing..." -ForegroundColor Yellow
        & .\.venv\Scripts\pip.exe install langfuse==5.1.0
    }
} catch {
    Write-Host "✗ Error checking Langfuse package" -ForegroundColor Red
}

Write-Host ""
Write-Host "==================================================" -ForegroundColor Green
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green
Write-Host ""
Write-Host "You can now run your application with tracing:" -ForegroundColor Cyan
Write-Host ""
Write-Host "  # Test with CLI" -ForegroundColor White
Write-Host '  python -m app.cli "How did revenue change in December 2024?"' -ForegroundColor Yellow
Write-Host ""
Write-Host "  # Start API server" -ForegroundColor White
Write-Host "  python -m uvicorn main:app --reload" -ForegroundColor Yellow
Write-Host ""
Write-Host "  # View traces" -ForegroundColor White
if ($choice -eq "1") {
    Write-Host "  http://localhost:3000" -ForegroundColor Yellow
} else {
    Write-Host "  https://cloud.langfuse.com" -ForegroundColor Yellow
}
Write-Host ""
Write-Host "For more details, see LANGFUSE_SETUP.md" -ForegroundColor Cyan
Write-Host ""

# Offer to open browser
if ($choice -eq "1") {
    $openBrowser = Read-Host "Open Langfuse UI in browser now? (y/n)"
    if ($openBrowser -eq "y") {
        Start-Process "http://localhost:3000"
    }
}
