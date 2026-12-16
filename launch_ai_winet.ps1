param([switch]$Legacy)

$ErrorActionPreference = 'Stop'

Push-Location -LiteralPath $PSScriptRoot
try {
    if ($Legacy) {
        python -m streamlit run app/streamlit_app.py --theme.base dark --theme.primaryColor '#38BDF8' `
            --theme.backgroundColor '#0B1120' --theme.secondaryBackgroundColor '#111827' --theme.textColor '#F8FAFC'
    }
    else {
        python -m streamlit run app/ai_winet.py
    }
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
