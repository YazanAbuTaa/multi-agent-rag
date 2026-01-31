# GitHub Push Script
# Run this after creating the repository on GitHub

Write-Host "`n🚀 GitHub Push Script`n" -ForegroundColor Cyan

# Repository details
$repoName = "genie-multi-agent-rag"
$username = "YazanAbuTaa"
$repoUrl = "https://github.com/$username/$repoName.git"

Write-Host "📦 Repository: $repoName" -ForegroundColor Yellow
Write-Host "👤 Owner: $username" -ForegroundColor Yellow
Write-Host "🔗 URL: $repoUrl`n" -ForegroundColor Yellow

# Check if remote already exists
$remotes = git remote
if ($remotes -contains "origin") {
    Write-Host "⚠️  Remote 'origin' already exists. Removing..." -ForegroundColor Yellow
    git remote remove origin
}

# Add remote
Write-Host "➕ Adding remote origin..." -ForegroundColor Green
git remote add origin $repoUrl

# Verify remote
Write-Host "✅ Remote added:" -ForegroundColor Green
git remote -v

# Instructions
Write-Host "`n" -NoNewline
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "📋 NEXT STEPS:" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan

Write-Host "`n1️⃣  Create repository on GitHub:" -ForegroundColor White
Write-Host "   Go to: https://github.com/new" -ForegroundColor Gray
Write-Host "   Name: genie-multi-agent-rag" -ForegroundColor Gray
Write-Host "   Description: Production-ready multi-agent RAG system with LangGraph" -ForegroundColor Gray
Write-Host "   Visibility: Public (recommended for portfolio)" -ForegroundColor Gray
Write-Host "   ⚠️  DO NOT initialize with README/LICENSE (we have them)" -ForegroundColor Yellow

Write-Host "`n2️⃣  Push your code:" -ForegroundColor White
Write-Host "   Run: git push -u origin main" -ForegroundColor Green

Write-Host "`n3️⃣  Your repo will be live at:" -ForegroundColor White
Write-Host "   $repoUrl".Replace(".git", "") -ForegroundColor Blue

Write-Host "`n💡 Tip: See GITHUB_SETUP.md for portfolio presentation tips" -ForegroundColor Yellow
Write-Host ""
