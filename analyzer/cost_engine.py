import pandas as pd
from config import config


class CostEngine:
    """
    Estimates the monthly cost of maintaining dead/zombie endpoints.

    Cost model (simplified but defensible in interviews):
    - Each endpoint = compute time to serve requests + RAM footprint
    - Dead endpoints still cost: routing overhead, documentation debt,
      security scanning, and developer confusion tax
    - We assign a flat rate per endpoint per month
    """

    def __init__(self):
        self.cost_per_endpoint = config.COST_PER_ENDPOINT_PER_MONTH

    def calculate(self, merged_df: pd.DataFrame) -> pd.DataFrame:
        """Add a cost column to each endpoint"""
        df = merged_df.copy()

        df["monthly_cost"] = df["status"].apply(self._assign_cost)

        return df

    def _assign_cost(self, status: str) -> float:
        """
        Dead endpoints cost full price (wasted resources).
        Zombie endpoints cost half (some tiny usage).
        Alive endpoints cost nothing — they're earning their keep.
        """
        if status == "dead":
            return self.cost_per_endpoint
        elif status == "zombie":
            return self.cost_per_endpoint * 0.5
        else:
            return 0.0

    def get_total_waste(self, df: pd.DataFrame) -> float:
        """Total monthly dollars being wasted on graveyard endpoints"""
        return df[df["status"].isin(["dead", "zombie"])]["monthly_cost"].sum()

    def get_burial_list(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Returns the prioritized list of endpoints to delete,
        sorted by cost (most expensive waste first).
        """
        graveyard = df[df["status"].isin(["dead", "zombie"])].copy()
        return graveyard.sort_values("monthly_cost", ascending=False)