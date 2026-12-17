# Quick API Test Script for Business Assistant AI

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  Business Assistant AI - API Test" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Test if server is running
Write-Host "Checking if API server is running..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri http://127.0.0.1:8000/docs -Method HEAD -ErrorAction Stop
    Write-Host "✓ Server is running!" -ForegroundColor Green
} catch {
    Write-Host "✗ Server is not running!" -ForegroundColor Red
    Write-Host "  Start it with: python -m uvicorn main:app --reload" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Login
Write-Host "1. Logging in as sales.demo..." -ForegroundColor Yellow
try {
    $loginResponse = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/login `
        -ContentType "application/json" `
        -Body '{"username":"sales.demo","password":"SalesDemo123!"}'

    $token = $loginResponse.access_token
    Write-Host "   ✓ Login successful!" -ForegroundColor Green
    Write-Host "   Token expires in: $($loginResponse.expires_in) seconds" -ForegroundColor Gray
} catch {
    Write-Host "   ✗ Login failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Get user info
Write-Host "2. Getting user information..." -ForegroundColor Yellow
try {
    $userInfo = Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/me `
        -Headers @{ Authorization = "Bearer $token" }
    
    Write-Host "   ✓ User: $($userInfo.name)" -ForegroundColor Green
    Write-Host "   Role: $($userInfo.role)" -ForegroundColor Gray
    Write-Host "   Username: $($userInfo.username)" -ForegroundColor Gray
} catch {
    Write-Host "   ✗ Failed to get user info: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Ask a business question
Write-Host "3. Asking a business question..." -ForegroundColor Yellow
$question = "How did revenue change from November to December 2024?"
Write-Host "   Question: $question" -ForegroundColor White
Write-Host ""

try {
    $response = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask `
        -Headers @{ Authorization = "Bearer $token" } `
        -ContentType "application/json" `
        -Body (@{question = $question} | ConvertTo-Json)

    Write-Host "   ✓ Answer received!" -ForegroundColor Green
    Write-Host ""
    Write-Host "   Answer:" -ForegroundColor Cyan
    Write-Host "   $($response.answer)" -ForegroundColor White
    Write-Host ""
    Write-Host "   Data Points: $($response.figures.Count)" -ForegroundColor Gray
    Write-Host "   Sources: $($response.sources -join ', ')" -ForegroundColor Gray
    Write-Host "   Charts: $($response.charts.Count)" -ForegroundColor Gray
    
    if ($response.caveats.Count -gt 0) {
        Write-Host ""
        Write-Host "   Caveats:" -ForegroundColor Yellow
        foreach ($caveat in $response.caveats) {
            Write-Host "   - $caveat" -ForegroundColor Yellow
        }
    }
} catch {
    Write-Host "   ✗ Failed to get answer: $($_.Exception.Message)" -ForegroundColor Red
    
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $errorBody = $reader.ReadToEnd()
        Write-Host "   Error details: $errorBody" -ForegroundColor Red
    }
    exit 1
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Green
Write-Host "  ✅ All tests passed!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  - Open Swagger UI: http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host "  - Try more questions through the API" -ForegroundColor White
Write-Host "  - Test with different user roles (hr.demo, manager.demo, admin.demo)" -ForegroundColor White
Write-Host ""
