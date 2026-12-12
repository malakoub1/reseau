$ErrorActionPreference = 'Stop'

Push-Location -LiteralPath $PSScriptRoot
try {
    python -m streamlit run app/streamlit_app.py
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
