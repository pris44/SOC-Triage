from app.ingestion.linux_ingest import ingest_linux_logs

file_path = "data/samples/linux_auth.log"

count = ingest_linux_logs(file_path)

print("===== LINUX INGESTION RESULT =====")
print("Events successfully imported:", count)