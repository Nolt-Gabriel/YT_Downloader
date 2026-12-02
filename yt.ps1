param(
    [string]$link,
    [string]$opcao,
    [string]$acao = "baixar"
)

$pastamusic = Join-Path $env:USERPROFILE "Music\yt-dlp"
$pastavideo = Join-Path $env:USERPROFILE "Videos\yt-dlp"

New-Item -ItemType Directory -Force -Path $pastamusic | Out-Null
New-Item -ItemType Directory -Force -Path $pastavideo | Out-Null

# Procura os programas instalados no PATH
$ytDlp = Get-Command "yt-dlp.exe" -ErrorAction SilentlyContinue
$ffmpeg = Get-Command "ffmpeg.exe" -ErrorAction SilentlyContinue
$ffprobe = Get-Command "ffprobe.exe" -ErrorAction SilentlyContinue

if (-not $ytDlp) {
    Write-Output "ERRO_YTDLP_NAO_ENCONTRADO"
    exit 1
}

# Consulta apenas o título do vídeo
if ($acao -eq "titulo") {

    $titulo = & $ytDlp.Source --no-warnings --get-title --no-playlist $link
    $codigo = $LASTEXITCODE

    if ($codigo -eq 0 -and $titulo) {
        $titulo = ($titulo | Select-Object -First 1).Trim()
        Write-Output "TITULO|$titulo"
        exit 0
    }
    else {
        Write-Output "ERRO_CONSULTA_TITULO"
        exit 1
    }
}

# A partir daqui, são necessários FFmpeg e FFprobe
if (-not $ffmpeg -or -not $ffprobe) {
    Write-Output "ERRO_FFMPEG_NAO_ENCONTRADO"
    exit 1
}

Write-Output "INICIANDO"

switch ($opcao) {

    "1" {
        Write-Output "BAIXANDO_AUDIO"
        Write-Output "PASTA_DESTINO|$pastamusic"

        & $ytDlp.Source `
            --newline `
            --progress `
            --progress-template "download:PROGRESSO|%(progress._percent_str)s|%(progress._speed_str)s|%(progress._downloaded_bytes_str)s|%(progress._total_bytes_str)s|%(progress._eta_str)s" `
            -P $pastamusic `
            -x `
            --audio-format mp3 `
            $link
    }

    "2" {
        Write-Output "BAIXANDO_VIDEO"
        Write-Output "PASTA_DESTINO|$pastavideo"

        & $ytDlp.Source `
            --newline `
            --progress `
            --progress-template "download:PROGRESSO|%(progress._percent_str)s|%(progress._speed_str)s|%(progress._downloaded_bytes_str)s|%(progress._total_bytes_str)s|%(progress._eta_str)s" `
            -P $pastavideo `
            -f "bv*+ba/b" `
            --merge-output-format mp4 `
            $link
    }

    default {
        Write-Output "OPCAO_INVALIDA"
        exit 1
    }
}

$codigo = $LASTEXITCODE

if ($codigo -eq 0) {
    Write-Output "DOWNLOAD_CONCLUIDO"
    exit 0
}
else {
    Write-Output "DOWNLOAD_ERRO"
    exit $codigo
}