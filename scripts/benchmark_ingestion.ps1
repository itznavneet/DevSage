param(
  [Parameter(Mandatory=$true)][string]$RepositoryId,
  [Parameter(Mandatory=$true)][string]$SessionCookie,
  [string]$ApiBase = "http://localhost:4000",
  [int]$PollSeconds = 5
)

# Measures the real API-triggered ingestion wall clock. It does not fabricate
# a baseline: run this against two checked-out implementations with the same
# repository commit and record each JSON result separately.
$started = Get-Date
$headers = @{ Cookie = "devsage_session=$SessionCookie" }
$response = Invoke-RestMethod -Method Post -Uri "$ApiBase/api/repositories/$RepositoryId/reindex" -Headers $headers
do {
  Start-Sleep -Seconds $PollSeconds
  $state = Invoke-RestMethod -Method Get -Uri "$ApiBase/api/repositories" -Headers $headers
  $repository = $state.repositories | Where-Object id -eq $RepositoryId
} while ($repository.status -in @("CLONING", "INDEXING"))

[pscustomobject]@{
  repository_id = $RepositoryId
  status = $repository.status
  duration_seconds = ((Get-Date) - $started).TotalSeconds
  file_count = "reported in worker completion logs"
  chunk_count = "reported in worker completion logs"
  note = "Run baseline and optimized commits under identical conditions; do not compare different commits or datasets."
} | ConvertTo-Json
