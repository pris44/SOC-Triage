# Changelog

## Version 1.0.0 – December 11, 2026

### Added
- Linux authentication log parsing with timestamp extraction.
- Windows security event JSON parsing with timestamp extraction.
- Brute-force detection using a rolling 10-minute time window.
- Duplicate failed-login event handling.
- Security alert dashboard and alert details.
- Case management and analyst verdicts.
- AI-assisted investigation using Ollama and Qwen 2.5 1.5B.
- Investigation history and tool execution traces.
- Daily SOC report generation.
- SQLite database integration.
- Docker Compose deployment and Windows setup script.
- Automated tests for parsers, detection, and agent tools.
- Controlled detection accuracy report in `tests/ACCURACY.md`.

### Fixed and Improved
- Local AI model connectivity.
- Investigation execution and result handling.
- Alert detail page handling.
- Docker application dependencies and deployment configuration.
- Detection logic to avoid counting duplicate raw log entries.
- Detection logic to avoid triggering brute-force alerts for attempts spread beyond 10 minutes.

### Known Limitations
- Evaluation uses a small synthetic test dataset.
- Controlled test results do not establish production-level accuracy.
- AI verdicts require human analyst verification.
- Production authentication and authorization have not been established.
- Additional detection rules and larger, more diverse security datasets are needed.