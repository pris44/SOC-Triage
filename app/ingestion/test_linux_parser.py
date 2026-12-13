from app.ingestion.linux_parser import parse_linux_auth_log

sample_log = (
    "Dec 6 10:30:15 server sshd[1234]: "
    "Failed password for admin from 192.168.1.50 port 22 ssh2"
)

result = parse_linux_auth_log(sample_log)

print("===== LINUX LOG PARSER TEST =====")
print(result)