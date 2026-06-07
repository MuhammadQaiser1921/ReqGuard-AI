param(
    [int]$Port = 8000
)

$python = "c:/Users/hp/Desktop/ai-agents_assingment/.venv/Scripts/python.exe"
if (-not (Test-Path $python)) {
    Write-Error "Python virtual environment not found at .venv/Scripts/python.exe"
    exit 1
}

& $python -m uvicorn app.main:app --host 127.0.0.1 --port $Port --reload
