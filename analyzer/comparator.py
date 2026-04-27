import pandas as pd
from typing import List
from scanner.ast_scanner import EndpointFound


class EndpointComparator:
    """
    Compares code-defined endpoints vs log-observed endpoints.

    Three outcomes:
    - DEAD: In code, never appears in logs at all
    - ZOMBIE: In code, appears in logs but called < 10 times in 90 days
    - ALIVE: In code, regularly appears in logs
    """

    ZOMBIE_THRESHOLD = 10  # calls in the log period

    def __init__(self, scanned_endpoints: List[EndpointFound], log_df: pd.DataFrame):
        self.scanned = scanned_endpoints
        self.log_df = log_df

    def compare(self) -> pd.DataFrame:
        """
        Returns a merged DataFrame with all code endpoints,
        their log usage, and a status label.
        """
        # Convert scanned endpoints to DataFrame
        code_df = pd.DataFrame([
            {
                "path": ep.path,
                "method": ep.method,
                "source_file": ep.source_file,
                "line_number": ep.line_number
            }
            for ep in self.scanned
        ])

        if code_df.empty:
            print("No endpoints found in code. Check your repo path.")
            return pd.DataFrame()

        # Left join: keep all code endpoints, match with log data where available
        merged = code_df.merge(
            self.log_df,
            on=["path", "method"],
            how="left"  # Keep endpoints that have zero log matches too
        )

        # Fill NaN call counts with 0 (these are the dead ones)
        merged["call_count"] = merged["call_count"].fillna(0).astype(int)

        # Apply classification
        merged["status"] = merged["call_count"].apply(self._classify)

        return merged

    def _classify(self, call_count: int) -> str:
        """
        Dead   = 0 calls in logs
        Zombie = > 0 but fewer than threshold
        Alive  = above threshold
        """
        if call_count == 0:
            return "dead"
        elif call_count < self.ZOMBIE_THRESHOLD:
            return "zombie"
        else:
            return "alive"

    def get_summary(self, merged_df: pd.DataFrame) -> dict:
        """Return a high-level count summary"""
        counts = merged_df["status"].value_counts()
        total = len(merged_df)
        dead = counts.get("dead", 0)

        return {
            "total": total,
            "dead": dead,
            "zombie": counts.get("zombie", 0),
            "alive": counts.get("alive", 0),
            "dead_percentage": round((dead / total * 100), 1) if total > 0 else 0
        }