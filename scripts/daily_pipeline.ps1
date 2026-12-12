
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$Container = "cancel_dwh_db"
$LogDir = Join-Path $ProjectRoot "logs"
$BackupDir = Join-Path $ProjectRoot "backup"
$LogFile = Join-Path $LogDir "daily_pipeline.log"

$ExitCode = 1

New-Item -ItemType Directory -Force -Path $LogDir, $BackupDir | Out-NullZAxszasxwedfs3we3were

function Write-Log {
    param([string]$Message)

    $Line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') | $Message"
    Add-Content -Path $LogFile -Value $Line -Encoding UTF8
    Write-Host $Line
}

function Get-EnvValue {
    param([string]$Key)

    $EnvFile = Join-Path $ProjectRoot ".env"

    if (-not (Test-Path $EnvFile)) {
        throw "File .env tidak ditemukan."
    }

    $Line = Get-Content $EnvFile |
        Where-Object { $_ -match "^\s*$Key=" } |
        Select-Object -First 1

    if (-not $Line) {
        throw "Variabel $Key tidak ditemukan di .env"
    }

    return ($Line -split "=", 2)[1].Trim().Trim('"').Trim("'")
}

Push-Location $ProjectRoot

try {
    Write-Log "=== DAILY PIPELINE DIMULAI ==="

    # Pemeriksaan Python
    if (-not (Test-Path $Python)) {
        throw "Python virtual environment tidak ditemukan."
    }

    # Membaca konfigurasi database
    $DbUser = Get-EnvValue "POSTGRES_USER"
    $DbName = Get-EnvValue "POSTGRES_DB"

    # Memeriksa container database
    $Health = docker inspect --format '{{.State.Health.Status}}' $Container

    if ($LASTEXITCODE -ne 0) {
        throw "Container database tidak dapat diperiksa."
    }

    if ($Health -ne "healthy") {
        throw "Database container tidak healthy: $Health"
    }

    Write-Log "Database container sehat."

    # TAHAP 1: ETL
    Write-Log "Tahap 1: Menjalankan ETL"

    & $Python -m etl.run_etl --triggered-by cron

    if ($LASTEXITCODE -ne 0) {
        throw "ETL gagal dengan exit code $LASTEXITCODE. Validasi dan backup dibatalkan."
    }

    Write-Log "ETL berhasil."

    # TAHAP 2: VALIDASI
    Write-Log "Tahap 2: Menjalankan validasi"

    & $Python -m etl.validate

    if ($LASTEXITCODE -ne 0) {
        throw "Validasi gagal dengan exit code $LASTEXITCODE. Backup dibatalkan."
    }

    Write-Log "Validasi berhasil."

    # TAHAP 3: BACKUP
    Write-Log "Tahap 3: Membuat backup database"

    $Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $ContainerBackup = "/tmp/cancelinsight_$Timestamp.dump"
    $BackupPath = Join-Path $BackupDir "cancel_dwh_$Timestamp.dump"

    docker exec $Container pg_dump -Fc -U $DbUser -d $DbName -f $ContainerBackup

    if ($LASTEXITCODE -ne 0) {
        throw "pg_dump gagal."
    }

    docker cp "${Container}:${ContainerBackup}" $BackupPath

    if ($LASTEXITCODE -ne 0) {
        throw "Penyalinan backup ke folder lokal gagal."
    }

    $BackupInfo = Get-Item $BackupPath

    if ($BackupInfo.Length -le 0) {
        throw "File backup kosong."
    }

    Write-Log "Backup berhasil: $BackupPath ($($BackupInfo.Length) bytes)"

    # Menghapus file sementara di container
    docker exec $Container rm -f $ContainerBackup | Out-Null

    # RETENSI: hanya backup otomatis bertanggal, bukan backup manual
    Get-ChildItem $BackupDir -Filter "cancel_dwh_????????_??????.dump" -File |
        Where-Object {
            $_.LastWriteTime -lt (Get-Date).AddDays(-7)
        } |
        Remove-Item -Force

    Write-Log "Retensi backup otomatis 7 hari selesai."

    Write-Log "=== DAILY PIPELINE BERHASIL ==="
    $ExitCode = 0
}
catch {
    Write-Log "GAGAL: $($_.Exception.Message)"
    Write-Log "=== DAILY PIPELINE GAGAL ==="
    $ExitCode = 1
}
finally {
    Pop-Location
}

exit $ExitCode
