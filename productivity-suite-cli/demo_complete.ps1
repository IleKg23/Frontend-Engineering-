Write-Host "=== PRODUCTIVITY SUITE COMPLETE DEMO ===" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1] System Info" -ForegroundColor Yellow
python launch.py info
Write-Host ""

Write-Host "[2] Creating Notes..." -ForegroundColor Yellow
python launch.py notes add "Welcome" --content "Hello **World**!" --tags "demo,welcome"
python launch.py notes add "Ideas" --content "## Ideas`n- Build awesome things`n- Share with the world" --tags "ideas,planning"
python launch.py notes list
Write-Host ""

Write-Host "[3] Creating Tasks..." -ForegroundColor Yellow
python launch.py tasks add "Complete Documentation" --priority high --due 2024-12-31
python launch.py tasks add "Write Tests" --priority medium
python launch.py tasks list
Write-Host ""

Write-Host "[4] Creating Projects..." -ForegroundColor Yellow
python launch.py projects add "Productivity Suite" --status active --color "#3498db"
python launch.py projects list
Write-Host ""

Write-Host "[5] Timer Stats..." -ForegroundColor Yellow
python launch.py timer stats
Write-Host ""

Write-Host "[6] Demo Complete!" -ForegroundColor Green