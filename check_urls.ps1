$inputCsv = (Get-ChildItem -Filter "*1000*.csv")[0].FullName
$outputCsv = (Split-Path $inputCsv) + "\output.csv"

Write-Host "Reading from $inputCsv"

$data = Import-Csv -Path $inputCsv -Encoding UTF8
$validData = New-Object System.Collections.Generic.List[System.Object]

[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

foreach ($row in $data) {
    if ($null -eq $row) { continue }
    $url = $row.URL
    if ([string]::IsNullOrWhiteSpace($url)) { continue }
    
    try {
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 10 -ErrorAction Stop
        
        $html = $response.Content
        if ($html -match 'channel does not exist' -or $html -match '<title>404 Not Found') {
            Write-Host "INVALID: $url"
        } else {
            Write-Host "VALID:   $url"
            $validData.Add($row)
        }
    } catch {
        if ($_.Exception.Response) {
            $statusCode = $_.Exception.Response.StatusCode.value__
            if ($statusCode -eq 404) {
                Write-Host "INVALID: $url (404)"
            } elseif ($statusCode -eq 429) {
                Write-Host "VALID:   $url (429 Rate Limit)"
                $validData.Add($row)
            } else {
                Write-Host "INVALID: $url ($statusCode)"
            }
        } else {
            Write-Host "INVALID: $url ($($_.Exception.Message))"
        }
    }
}

$validData | Export-Csv -Path $outputCsv -Encoding UTF8 -NoTypeInformation

$newName = ($inputCsv | Split-Path -Leaf) -replace "1000", "Valid"
Rename-Item -Path $outputCsv -NewName $newName -Force

Write-Host "Finished checking. Kept $($validData.Count) out of $($data.Count) channels. Saved to $newName"
