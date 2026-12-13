
from app.ingestion.windows_ingest import ingest_windows_logs

file_path = "data/samples/windows_events.json"

result = ingest_windows_logs(file_path)

print("===== WINDOWS INGESTION RESULT =====")
print("Events successfully imported:", result)
