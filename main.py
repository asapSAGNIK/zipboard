"""
zipBoard Help Article Audit System
Main entry point for the CLI
"""
import argparse
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from src.workflow import WorkflowOrchestrator


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="zipBoard Help Article Audit & Gap Detection System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py catalog                    # Scrape all articles and write to Google Sheets
  python main.py catalog --limit 20         # Scrape only 20 articles (for testing)
  python main.py catalog --no-analyze       # Skip AI analysis
  python main.py analyze-gaps               # Run gap detection on existing catalog
  python main.py full --report report.md    # Run full workflow and generate report
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Catalog command
    catalog_parser = subparsers.add_parser("catalog", help="Scrape and catalog articles")
    catalog_parser.add_argument("--limit", type=int, help="Limit number of articles to scrape")
    catalog_parser.add_argument("--no-analyze", action="store_true", help="Skip AI analysis of articles")
    catalog_parser.add_argument("--sheet-url", type=str, help="Google Sheet URL (optional)")
    
    # Gap analysis command
    gaps_parser = subparsers.add_parser("analyze-gaps", help="Run gap detection on existing catalog")
    gaps_parser.add_argument("--report", type=str, help="Output path for gap report markdown")
    gaps_parser.add_argument("--sheet-url", type=str, help="Google Sheet URL (optional)")
    
    # Full workflow command
    full_parser = subparsers.add_parser("full", help="Run complete workflow: scrape + analyze + report")
    full_parser.add_argument("--limit", type=int, help="Limit number of articles to scrape")
    full_parser.add_argument("--report", type=str, default="docs/gap_analysis_report.md", 
                            help="Output path for gap report")
    full_parser.add_argument("--sheet-url", type=str, help="Google Sheet URL (optional)")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Get sheet URL if provided
    sheet_url = getattr(args, "sheet_url", None)
    
    # Initialize orchestrator
    orchestrator = WorkflowOrchestrator(spreadsheet_url=sheet_url)
    
    if args.command == "catalog":
        # Run catalog workflow
        result = orchestrator.run_catalog_workflow(
            limit=args.limit,
            analyze_gaps=not args.no_analyze
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            sys.exit(1)
    
    elif args.command == "analyze-gaps":
        # Run gap detection
        result = orchestrator.run_gap_detection_workflow()
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            sys.exit(1)
        
        # Generate report if requested
        if args.report:
            os.makedirs(os.path.dirname(args.report) or ".", exist_ok=True)
            orchestrator.generate_gap_report(args.report)
    
    elif args.command == "full":
        # Run full workflow
        print("\n🚀 Running full workflow...")
        
        # Step 1: Catalog
        result = orchestrator.run_catalog_workflow(
            limit=args.limit,
            analyze_gaps=True
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            sys.exit(1)
        
        # Step 2: Gap detection
        gap_result = orchestrator.run_gap_detection_workflow()
        
        # Step 3: Generate report
        os.makedirs(os.path.dirname(args.report) or ".", exist_ok=True)
        orchestrator.generate_gap_report(args.report)
        
        print("\n" + "="*60)
        print("🎉 FULL WORKFLOW COMPLETE!")
        print("="*60)
        print(f"📊 Articles: {result['articles_written']}")
        print(f"🔍 Gaps found: {gap_result.get('gaps_detected', 0)}")
        print(f"📝 Report: {args.report}")
        print(f"🔗 Sheet: {result['spreadsheet_url']}")


if __name__ == "__main__":
    main()
