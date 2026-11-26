// Extracted query; only the local source path has been parameterized in this reference copy.
let
    SourceCsvPath = "C:\LaDe\data\processed\pickup_jl_powerbi_ready.csv",
    Source = Csv.Document(File.Contents(SourceCsvPath),[Delimiter=",", Columns=29, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"order_id", Int64.Type}, {"region_id", Int64.Type}, {"city", type text}, {"courier_id", Int64.Type}, {"accept_time", type text}, {"time_window_start", type text}, {"time_window_end", type text}, {"lng", type number}, {"lat", type number}, {"aoi_id", Int64.Type}, {"aoi_type", Int64.Type}, {"pickup_time", type text}, {"pickup_gps_time", type text}, {"pickup_gps_lng", type number}, {"pickup_gps_lat", type number}, {"accept_gps_time", type text}, {"accept_gps_lng", type number}, {"accept_gps_lat", type number}, {"ds", Int64.Type}, {"AcceptDateTime_Analysis", type datetime}, {"WindowStartDateTime_Analysis", type datetime}, {"WindowEndDateTime_Analysis", type datetime}, {"PickupDateTime_Analysis", type datetime}, {"PickupDate_Analysis", type date}, {"PickupMonthNumber", Int64.Type}, {"LatePickupFlag", Int64.Type}, {"LateDelayMinutes", type text}, {"WindowDurationMinutes", Int64.Type}, {"RegionAOIKey", type text}}),
    #"Changed Type1" = Table.TransformColumnTypes(#"Changed Type",{{"LateDelayMinutes", type number}})
in
    #"Changed Type1"