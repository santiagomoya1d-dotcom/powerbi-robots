param([int]$Puerto = 52901, [string]$Carpeta)
# Arranca el motor de cálculo de Power BI Desktop suelto, solo en local, con la misma configuración que usa Desktop.
$datos = Join-Path $Carpeta 'Data'
New-Item -ItemType Directory -Force $datos | Out-Null
$ini = @"
<ConfigurationSettings>
  <DataDir>$datos</DataDir><TempDir>$datos</TempDir><LogDir>$datos</LogDir><BackupDir>$datos</BackupDir>
  <DeploymentMode>1</DeploymentMode><RecoveryModel>1</RecoveryModel><DisklessModeRequested>1</DisklessModeRequested>
  <CleanDataFolderOnStartup>1</CleanDataFolderOnStartup><AutoSetDefaultInitialCatalog>1</AutoSetDefaultInitialCatalog>
  <Network><Requests><EnableBinaryXML>1</EnableBinaryXML><EnableCompression>1</EnableCompression></Requests>
    <Responses><EnableBinaryXML>1</EnableBinaryXML><EnableCompression>1</EnableCompression><CompressionLevel>9</CompressionLevel></Responses>
    <ListenOnlyOnLocalConnections>1</ListenOnlyOnLocalConnections></Network>
  <Port>$Puerto</Port><PrivateProcess>$PID</PrivateProcess><InstanceVisible>0</InstanceVisible><Language>3082</Language>
  <Debug><CallStackInError>0</CallStackInError></Debug>
  <Log><Exception><CrashReportsFolder>$datos</CrashReportsFolder></Exception><FlightRecorder><Enabled>0</Enabled></FlightRecorder></Log>
  <AllowedBrowsingFolders>$datos</AllowedBrowsingFolders>
  <ResourceGovernance><GovernIMBIScheduler>0</GovernIMBIScheduler></ResourceGovernance>
  <Feature><DynamicFormatStringDefinitionEnabled>1</DynamicFormatStringDefinitionEnabled><ManagedCodeEnabled>1</ManagedCodeEnabled><MetadataAccessPolicyEnabled>1</MetadataAccessPolicyEnabled><EnableDaxEvaluateAndLog>1</EnableDaxEvaluateAndLog><HybridTables>-1</HybridTables><DataSourceReferenceEnabled>2</DataSourceReferenceEnabled><EnableMDQV3>1</EnableMDQV3><VisualCalculations>1</VisualCalculations><DefaultExpressions>3</DefaultExpressions><UnicodeCharacterBehaviorEnabled>1</UnicodeCharacterBehaviorEnabled><UseXPress9Compression>1</UseXPress9Compression><SkipXPress9CompressionSizeMB>0</SkipXPress9CompressionSizeMB></Feature><VertiPaq><EnableDisklessTMImageSave>1</EnableDisklessTMImageSave></VertiPaq><DAX><EnableVariationNotation>1</EnableVariationNotation><VirtualColumnOnVirtualTable>1</VirtualColumnOnVirtualTable><VariantMinxMaxx>1</VariantMinxMaxx><UnrestrictedSummarizeColumns>1</UnrestrictedSummarizeColumns><SummarizeColumnsSelfValue>1</SummarizeColumnsSelfValue><TransferBlankRowConstraint>1</TransferBlankRowConstraint></DAX>
</ConfigurationSettings>
"@
[IO.File]::WriteAllText((Join-Path $datos 'msmdsrv.ini'), $ini, (New-Object Text.UTF8Encoding($false)))
"motor en localhost:$Puerto (proceso $PID)"
& 'C:\Program Files\Microsoft Power BI Desktop\bin\msmdsrv.exe' -c -n AnalysisServicesWorkspace_robots -s $datos
"termina con $LASTEXITCODE"
