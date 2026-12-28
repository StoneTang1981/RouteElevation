# Install a private interpreter when Windows has no compatible Python with pip.
$ErrorActionPreference = 'Stop'
if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -and $env:PROCESSOR_ARCHITEW6432 -ne 'AMD64') {
    throw 'Automatic Python installation requires Windows x64.'
}
$root = (Get-Item -LiteralPath $PSScriptRoot).Parent.Parent.FullName
foreach ($dir in 'tools','temp','temp\research','temp\research\runtime') {
    $path = Join-Path $root $dir
    if (!(Test-Path -LiteralPath $path)) { [void][IO.Directory]::CreateDirectory($path) }
    if ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "Refusing redirected install directory $path"
    }
}
$target = Join-Path $root 'tools\python'
if (Test-Path -LiteralPath $target) { throw "Incomplete installation at $target. Preserve it before reinstalling." }
$stage = Join-Path $path ("python-" + [guid]::NewGuid())
[void][IO.Directory]::CreateDirectory($stage)
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Add-Type -AssemblyName System.IO.Compression.FileSystem

function Get-VerifiedPackage($name, $url, $hash) {
    $file = Join-Path $stage $name
    if ($env:ROUTE_WHEELS) {
        Copy-Item -LiteralPath (Join-Path $env:ROUTE_WHEELS $name) -Destination $file
    } else {
        Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $file -TimeoutSec 180
    }
    $sha = [Security.Cryptography.SHA256]::Create()
    $stream = [IO.File]::OpenRead($file)
    try {
        $actual = [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-', '')
    } finally {
        $stream.Dispose()
        $sha.Dispose()
    }
    if ($actual -ne $hash) {
        throw "Checksum mismatch for $name"
    }
    return $file
}

Write-Host 'Preparing local CPython 3.14.3 and pip 26.0.1 in tools/python'
$zip = Get-VerifiedPackage 'python-3.14.3-embed-amd64.zip' 'https://www.python.org/ftp/python/3.14.3/python-3.14.3-embed-amd64.zip' 'AD4961A479DEDBEB7C7D113253F8DB1B1935586B73C27488712BEEC4F2C894E6'
$wheel = Get-VerifiedPackage 'pip-26.0.1-py3-none-any.whl' 'https://files.pythonhosted.org/packages/de/f0/c81e05b613866b76d2d1066490adf1a3dbc4ee9d9c839961c3fc8a6997af/pip-26.0.1-py3-none-any.whl' 'BDB1B08F4274833D62C1AA29E20907365A2CEB950410DF15FC9521BAD440122B'
$python = Join-Path $stage 'python'
[IO.Compression.ZipFile]::ExtractToDirectory($zip, $python)
[IO.Compression.ZipFile]::ExtractToDirectory($wheel, $python)
& (Join-Path $python 'python.exe') -B -m pip --version
if ($LASTEXITCODE) { throw 'Local pip verification failed' }
[IO.Directory]::Move($python, $target)
