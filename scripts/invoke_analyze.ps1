$uri = "http://127.0.0.1:8000/analyze"
$body = Get-Content -Path "scripts/sample_request.json" -Raw

Invoke-RestMethod -Uri $uri -Method Post -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 8
