$ErrorActionPreference='Stop'
$baseline='3b75acabfef0e00d122a3f82bea7bb74b68670de'
$latest=Invoke-RestMethod -Uri 'https://api.github.com/repos/NotHGM/save-garage/commits/main' -Headers @{'User-Agent'='StoryWorkbench-SourceReview'}
[pscustomobject]@{ReviewedCommit=$baseline;LatestCommit=$latest.sha;Changed=($latest.sha -ne $baseline);Summary=($latest.commit.message -split "`n")[0];Source=$latest.html_url;Policy='Review source diff and tests before integration; no automatic download or installation.'}
