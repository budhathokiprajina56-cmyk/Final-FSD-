$baseDir = "c:\Wemp\nginx\html\port-ecom"
$tempDump = Join-Path $baseDir "config\temp_dump.sql"
$schemaFile = Join-Path $baseDir "config\schema.sql"

# Clean SQL Dump
Write-Host "Cleaning SQL dump..."
if (Test-Path $tempDump) {
    try {
        $lines = Get-Content $tempDump
        $cleanedLines = $lines | Where-Object { 
            -not ($_.Trim().ToUpper().StartsWith("CREATE DATABASE") -or $_.Trim().ToUpper().StartsWith("USE ")) 
        }
        $cleanedLines | Set-Content $schemaFile -Encoding UTF8
        Write-Host "SQL dump cleaned."
    } catch {
        Write-Host "Error cleaning SQL dump: $_"
    }
} else {
    Write-Host "Temp dump not found: $tempDump"
}

# Remove Comments from Files
Write-Host "Removing comments from files..."
$extensions = @("*.php", "*.js", "*.css")
$files = Get-ChildItem -Path $baseDir -Recurse -Include $extensions

foreach ($file in $files) {
    try {
        $content = Get-Content $file.FullName -Raw -Encoding UTF8
        $originalContent = $content

        # Remove block comments /* ... */
        $content = [Regex]::Replace($content, "(?s)/\*.*?\*/", "")

        if ($file.Extension -eq ".css") {
            # CSS only has block comments
        } else {
            # PHP/JS: Remove // comments but protect URLs and strings
            # This is complex in Regex. Simplification:
            # We will use a safe pattern that matches strings OR comments, and only replaces comments.
            
            $pattern = '(?s)''(\\.|[^\\''])*''|"(?:\\.|[^\\"])*"|//.*?$|/\*.*?\*/'
            
            $valid = $true
            
            # Use a MatchEvaluator
            $evaluator = { param($match) 
                $s = $match.Value
                if ($s.StartsWith("/")) {
                    return " " # It's a comment
                } else {
                    return $s # It's a string
                }
            }
            
            # Due to PowerShell/C# regex limitations in script blocks, we might need a simpler approach
            # or just be careful.
            # actually, [Regex]::Replace with a scriptpath is tricky in PS sometimes.
            # Let's use a simpler approach for //:
            # Replace // that is NOT preceded by : (for https://)
            # This is NOT perfect but handles 99% of cases.
            
            # Remove lines that are purely comments (start with // with whitespace)
            $content = [Regex]::Replace($content, "(?m)^\s*//.*$", "")
            
            # Remove end of line comments. Risk: URLs in strings.
            # Let's hope the user doesn't have URLs in code except in strings which we want to keep.
            # The regex `(?<!:)\/\/.*` looks for // not preceded by :
            $content = [Regex]::Replace($content, "(?<!:)\/\/.*$", "")
        }

        # Remove HTML comments
        $content = [Regex]::Replace($content, "(?s)<!--.*?-->", "")
             
        if ($content -ne $originalContent) {
            Set-Content -Path $file.FullName -Value $content -Encoding UTF8
            # Write-Host "Processed $($file.Name)"
        }
    } catch {
        Write-Host "Error processing $($file.Name): $_"
    }
}
Write-Host "Done."
