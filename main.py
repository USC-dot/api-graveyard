from scanner.ast_scanner import ASTScanner
from scanner.log_parser import LogParser
from analyzer.comparator import EndpointComparator
from analyzer.cost_engine import CostEngine
from database.db import init_db, SessionLocal
from database.models import Endpoint
from config import config
import pandas as pd


def run_full_scan() -> dict:
    """
    Full pipeline:
    1. Scan codebase for endpoints (AST)
    2. Parse server logs for usage (Log Parser)
    3. Compare the two lists
    4. Score costs
    5. Save to database
    6. Return results dict
    """
    print("🔍 Step 1: Scanning codebase for endpoints...")
    scanner = ASTScanner(repo_path=config.REPO_PATH)
    code_endpoints = scanner.scan()
    print(f"   Found {len(code_endpoints)} endpoints in code")

    print("📋 Step 2: Parsing server logs...")
    parser = LogParser(log_file_path=config.LOG_FILE_PATH)
    log_df = parser.parse()
    print(f"   Found {len(log_df)} unique endpoints in logs")

    print("⚖️  Step 3: Comparing code vs logs...")
    comparator = EndpointComparator(code_endpoints, log_df)
    merged_df = comparator.compare()
    summary = comparator.get_summary(merged_df)

    print("💸 Step 4: Calculating costs...")
    cost_engine = CostEngine()
    final_df = cost_engine.calculate(merged_df)
    total_waste = cost_engine.get_total_waste(final_df)

    print("💾 Step 5: Saving to database...")
    _save_to_db(final_df)

    print("\n" + "=" * 50)
    print("📊 GRAVEYARD SUMMARY")
    print("=" * 50)
    print(f"  Total endpoints scanned : {summary['total']}")
    print(f"  💀 Dead (never called)  : {summary['dead']}")
    print(f"  🧟 Zombie (barely used) : {summary['zombie']}")
    print(f"  ✅ Alive (active)       : {summary['alive']}")
    print(f"  🗑️  Dead percentage      : {summary['dead_percentage']}%")
    print(f"  💸 Monthly waste        : ${total_waste:.2f}")
    print("=" * 50)

    return {
        "data": final_df,
        "summary": {**summary, "monthly_waste": round(total_waste, 2)}
    }


def _save_to_db(df: pd.DataFrame):
    """Save scan results to PostgreSQL"""
    init_db()
    db = SessionLocal()

    try:
        # Clear old results
        db.query(Endpoint).delete()

        for _, row in df.iterrows():
            endpoint = Endpoint(
                path=row["path"],
                method=row["method"],
                source_file=row.get("source_file", ""),
                call_count=int(row.get("call_count", 0)),
                last_called=row.get("last_called") if pd.notna(row.get("last_called")) else None,
                status=row.get("status", "unknown"),
                estimated_cost=float(row.get("monthly_cost", 0.0))
            )
            db.add(endpoint)

        db.commit()
        print(f"   Saved {len(df)} endpoints to database")
    except Exception as e:
        db.rollback()
        print(f"   DB save failed: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    run_full_scan()