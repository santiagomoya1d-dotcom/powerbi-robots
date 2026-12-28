# Carga un modelo TMDL en el motor de Power BI (arrancado suelto en local, ver arranca_motor.ps1), lo refresca y lanza consultas DAX.
# No abre Power BI Desktop ni toca el proyecto: lee la carpeta definition del modelo y trabaja en memoria.
#   -Modelo   carpeta definition del modelo semantico (si falta, usa el que ya este cargado)
#   -Entrada  JSON [{ "id": "...", "query": "EVALUATE ..." }]     -Salida  JSON [{ id, ms, rows, error }]
param([int]$Puerto = 52901, [string]$Modelo, [string]$Entrada, [string]$Salida, [string]$Base = 'Prueba')
$ErrorActionPreference = 'Stop'
$bin = 'C:\Program Files\Microsoft Power BI Desktop\bin'
[Threading.Thread]::CurrentThread.CurrentCulture = 'en-US'
function Error-Largo($e) { $x = $e; $l = @(); while ($x) { $l += $x.Message; $x = $x.InnerException }; ($l | Select-Object -Unique) -join ' <- ' }
if ($Modelo) {
    [void][Reflection.Assembly]::LoadFrom("$bin\Microsoft.PowerBI.Tabular.dll")
    $r = [Diagnostics.Stopwatch]::StartNew()
    try { $db = [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::DeserializeDatabaseFromFolder($Modelo) } catch { Write-Output ('TMDL no valido: ' + (Error-Largo $_.Exception)); exit 3 }
    $db.Name = $Base; $db.ID = $Base
    $s = New-Object Microsoft.AnalysisServices.Tabular.Server
    $s.Connect("Data Source=localhost:$Puerto")
    $viejo = $s.Databases.FindByName($Base); if ($viejo) { $viejo.Drop() }
    [void]$s.Databases.Add($db)
    try { $db.Update([Microsoft.AnalysisServices.UpdateOptions]::ExpandFull) } catch { Write-Output ('El motor no acepta el modelo: ' + (Error-Largo $_.Exception)); exit 4 }
    try { $db.Model.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Full); [void]$db.Model.SaveChanges() } catch { Write-Output ('No se puede refrescar: ' + (Error-Largo $_.Exception)); exit 5 }
    $mal = 0; foreach ($t in $db.Model.Tables) { foreach ($m in $t.Measures) { if ($m.ErrorMessage) { $mal++; Write-Output ("MEDIDA MAL [" + $m.Name + "]: " + $m.ErrorMessage) } }; foreach ($p in $t.Partitions) { if ($p.ErrorMessage) { $mal++; Write-Output ("TABLA MAL " + $t.Name + ": " + $p.ErrorMessage) } }; foreach ($c in $t.Columns) { if ($c.ErrorMessage) { $mal++; Write-Output ("COLUMNA MAL " + $t.Name + "[" + $c.Name + "]: " + $c.ErrorMessage) } } }
    $nm = 0; foreach ($t in $db.Model.Tables) { $nm += $t.Measures.Count }
    Write-Output ("modelo cargado en {0} ms: {1} tablas, {2} medidas, {3} con error" -f $r.ElapsedMilliseconds, $db.Model.Tables.Count, $nm, $mal)
    $s.Disconnect()
}
if ($Entrada) {
    [void][Reflection.Assembly]::LoadFrom("$bin\Microsoft.PowerBI.AdomdClient.dll")
    $c = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$Puerto;Initial Catalog=$Base"); $c.Open()
    $res = New-Object System.Collections.ArrayList
    foreach ($q in @((Get-Content -Raw -Encoding UTF8 $Entrada | ConvertFrom-Json) | ForEach-Object { $_ })) {
        $w = [Diagnostics.Stopwatch]::StartNew(); $filas = New-Object System.Collections.ArrayList; $fallo = $null
        try { $cmd = $c.CreateCommand(); $cmd.CommandText = $q.query; $cmd.CommandTimeout = 120; $l = $cmd.ExecuteReader()
            while ($l.Read()) { $f = [ordered]@{}; for ($i = 0; $i -lt $l.FieldCount; $i++) { $v = $l.GetValue($i); if ($v -is [DBNull]) { $v = $null } elseif ($v -is [decimal]) { $v = [double]$v } elseif ($v -is [datetime]) { $v = $v.ToString('yyyy-MM-dd') }; $f[$l.GetName($i)] = $v }; [void]$filas.Add($f) }
            $l.Close() } catch { $fallo = Error-Largo $_.Exception }
        [void]$res.Add([ordered]@{ id = $q.id; ms = $w.ElapsedMilliseconds; rows = $filas; error = $fallo })
    }
    $c.Close(); [IO.File]::WriteAllText($Salida, (ConvertTo-Json -InputObject $res -Depth 6 -Compress), (New-Object Text.UTF8Encoding($false)))
    Write-Output ("consultas: " + $res.Count + ", con error: " + @($res | Where-Object { $_.error }).Count)
}
