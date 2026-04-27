import re
import pandas as pd
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class LogEntry:
    method: str
    path: str
    status_code: int
    timestamp: datetime


class LogParser:
    """
    Parses Nginx/Apache Combined Log Format files.

    Standard log format:
    IP - - [timestamp] "METHOD /path HTTP/version" status_code bytes
    """

    # Regex pattern to match standard access log lines
    LOG_PATTERN = re.compile(
        r'(?P<ip>\S+)\s+'  # IP address
        r'\S+\s+\S+\s+'  # ident and auth (usually - -)
        r'\[(?P<time>[^\]]+)\]\s+'  # [timestamp]
        r'"(?P<method>\w+)\s+'  # "GET
        r'(?P<path>[^\s"]+)\s+'  # /api/users
        r'[^"]+"\s+'  # HTTP/1.1"
        r'(?P<status>\d{3})\s+'  # 200
        r'(?P<bytes>\S+)'  # bytes sent
    )

    TIMESTAMP_FORMAT = "%d/%b/%Y:%H:%M:%S %z"

    def __init__(self, log_file_path: str):
        self.log_file_path = log_file_path
        self.entries: list[LogEntry] = []

    def parse(self) -> pd.DataFrame:
        """
        Parse the log file and return a DataFrame with:
        - path: the endpoint
        - method: GET/POST/etc
        - call_count: how many times it was called
        - last_called: when it was last called
        """
        self._read_log_file()
        return self._aggregate()

    def _read_log_file(self):
        """Read the log file line by line"""
        try:
            with open(self.log_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    entry = self._parse_line(line.strip())
                    if entry:
                        self.entries.append(entry)
        except FileNotFoundError:
            print(f"Log file not found: {self.log_file_path}")
            print("Using empty dataset — run with a real log file for results.")

    def _parse_line(self, line: str) -> Optional[LogEntry]:
        """Parse a single log line using regex"""
        match = self.LOG_PATTERN.match(line)
        if not match:
            return None

        try:
            # Remove query parameters from path (e.g. /api/users?page=1 → /api/users)
            raw_path = match.group("path")
            clean_path = raw_path.split("?")[0]

            # Parse timestamp
            raw_time = match.group("time")
            timestamp = datetime.strptime(raw_time, self.TIMESTAMP_FORMAT)

            return LogEntry(
                method=match.group("method"),
                path=clean_path,
                status_code=int(match.group("status")),
                timestamp=timestamp
            )
        except (ValueError, KeyError):
            return None

    def _aggregate(self) -> pd.DataFrame:
        """
        Turn raw log entries into a summary.
        Groups by path+method and counts occurrences.
        """
        if not self.entries:
            # Return empty DataFrame with correct columns
            return pd.DataFrame(columns=["path", "method", "call_count", "last_called"])

        # Convert to DataFrame
        df = pd.DataFrame([
            {
                "path": e.path,
                "method": e.method,
                "timestamp": e.timestamp
            }
            for e in self.entries
        ])

        # Group by path+method and aggregate
        aggregated = df.groupby(["path", "method"]).agg(
            call_count=("timestamp", "count"),
            last_called=("timestamp", "max")
        ).reset_index()

        return aggregated