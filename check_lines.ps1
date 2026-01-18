Get-ChildItem "measurements\hwinfo-logs\*.CSV" | ForEach-Object {
    $lines = (Get-Content $_.FullName | Measure-Object -Line).Lines
    "$($_.Name): $lines lines"
}
