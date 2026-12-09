# Start a private MySQL 8 instance using the installed Windows server binaries.
param([string]$MySqlBin = "$env:ProgramFiles\MySQL\MySQL Server 8.0\bin", [switch]$Stop)
$ErrorActionPreference = 'Stop'
$app = Split-Path $PSScriptRoot
$local = Join-Path $app '.course-local'
$data = Join-Path $local 'mysql'
$envFile = Join-Path $app '.env'
$initFile = Join-Path $local 'bootstrap.sql'
$server = Join-Path $MySqlBin 'mysqld.exe'
$port = 33417
$pidFile = Join-Path $local 'mysql.pid'
if ($Stop) {
    if (!(Test-Path -LiteralPath $pidFile)) { Write-Output 'Course server is not running.'; return }
    $mysqldId = [int](Get-Content -LiteralPath $pidFile -First 1)
    $process = Get-CimInstance Win32_Process -Filter "ProcessId=$mysqldId"
    if (!$process -or $process.Name -ne 'mysqld.exe' -or !$process.CommandLine.Contains($data)) {
        throw 'PID does not identify this checkout''s course database.'
    }
    $event = [Threading.EventWaitHandle]::OpenExisting("mysqld$($process.ParentProcessId)_shutdown")
    try { [void]$event.Set() } finally { $event.Dispose() }
    Wait-Process -Id $mysqldId -Timeout 45
    Write-Output 'Course MySQL stopped. Its data is retained.'
    return
}
if (!(Test-Path -LiteralPath $server)) { throw "Install MySQL Server 8, or pass its bin directory with -MySqlBin." }
function New-Secret {
    $bytes = New-Object byte[] 32
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return [BitConverter]::ToString($bytes).Replace('-', '').ToLowerInvariant()
}
function Test-CoursePort {
    $tcp = [Net.Sockets.TcpClient]::new()
    try { $tcp.Connect('127.0.0.1', $port); return $true } catch { return $false } finally { $tcp.Dispose() }
}
function Clear-Bootstrap {
    # The listener can open before MySQL releases its startup SQL file on Windows.
    for ($i=0; $i -lt 120 -and (Test-Path -LiteralPath $initFile); $i++) {
        try { Remove-Item -LiteralPath $initFile; return } catch [System.IO.IOException] { Start-Sleep -Milliseconds 500 }
    }
    if (Test-Path -LiteralPath $initFile) { throw 'MySQL has not finished consuming its bootstrap file.' }
}
if (!(Test-Path -LiteralPath $data)) {
    if (Test-Path -LiteralPath $envFile) { throw 'An existing .env is present. Use a fresh checkout for this private demo.' }
    if (Test-CoursePort) { throw "Port $port is already occupied." }
    New-Item -ItemType Directory -Force -Path $local | Out-Null
    & $server --no-defaults --initialize-insecure "--datadir=$data"
    if ($LASTEXITCODE) { throw 'MySQL initialization failed.' }
    $secret = New-Secret
    $adminSecret = New-Secret
    Set-Content -LiteralPath $initFile -Encoding ASCII -Value @(
        "ALTER USER 'root'@'localhost' IDENTIFIED BY '$adminSecret';",
        "CREATE DATABASE fleetops_course_test CHARACTER SET utf8mb4;",
        "CREATE USER 'fleet_course'@'127.0.0.1' IDENTIFIED BY '$secret';",
        "GRANT ALL ON fleetops_course_test.* TO 'fleet_course'@'127.0.0.1';"
    )
    Set-Content -LiteralPath $envFile -Encoding ASCII -Value @(
        "DATABASE_URL=mysql://fleet_course:${secret}@127.0.0.1:${port}/fleetops_course_test",
        "JWT_SECRET=$(New-Secret)"
    )
}
if (Test-Path -LiteralPath $pidFile) {
    $process = Get-Process -Id (Get-Content -LiteralPath $pidFile -First 1) -ErrorAction SilentlyContinue
    if ($process -and $process.ProcessName -eq 'mysqld' -and (Test-CoursePort)) {
        Clear-Bootstrap
        Write-Output "Course MySQL is running on localhost:$port."; return
    }
}
$serverArgs = @('--no-defaults', "--datadir=`"$data`"", "--port=$port", '--bind-address=127.0.0.1', '--mysqlx=OFF', "--pid-file=`"$pidFile`"")
if (Test-Path -LiteralPath $initFile) { $serverArgs += "--init-file=`"$initFile`"" }
$serverProcess = Start-Process -FilePath $server -ArgumentList $serverArgs -WindowStyle Hidden -PassThru
for ($attempt = 0; $attempt -lt 90; $attempt++) {
    if ($serverProcess.HasExited) { throw "Course MySQL exited. See the .err file under $data." }
    if ((Test-Path -LiteralPath $pidFile) -and (Test-CoursePort)) {
        Clear-Bootstrap
        Write-Output "Course MySQL is ready on localhost:$port. Run npm.cmd run db:setup."
        return
    }
    Start-Sleep -Seconds 1
}
throw "Timed out waiting for course MySQL."
