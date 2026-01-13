#!/usr/bin/env python3
"""
IIR Data Quality Review System - Command Line Interface
Standalone Python script for validating industrial project data
"""

import pandas as pd
import argparse
import sys
from pathlib import Path
from data_quality_engine import DataQualityRuleEngine

def load_data(file_path: str) -> pd.DataFrame:
    """Load data from CSV or Excel file"""
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    if file_path.suffix.lower() == '.csv':
        return pd.read_csv(file_path)
    elif file_path.suffix.lower() in ['.xlsx', '.xls']:
        return pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format. Use CSV or Excel files.")

def print_validation_report(results: dict):
    """Print formatted validation report to console"""
    summary = results['summary']
    issues = results['issues']
    
    print("\n" + "="*60)
    print("IIR DATA QUALITY VALIDATION REPORT")
    print("="*60)
    
    print(f"\n📊 SUMMARY:")
    print(f"   Total Projects: {summary['total_projects']}")
    print(f"   Total Issues: {summary['total_issues']}")
    print(f"   Projects with Issues: {summary['projects_with_issues']}")
    print(f"   Clean Projects: {summary['total_projects'] - summary['projects_with_issues']}")
    
    if summary['total_projects'] > 0:
        quality_score = ((summary['total_projects'] - summary['projects_with_issues']) / summary['total_projects']) * 100
        print(f"   Quality Score: {quality_score:.1f}%")
    
    if summary['issue_severity_breakdown']:
        print(f"\n⚠️  ISSUES BY SEVERITY:")
        for severity, count in summary['issue_severity_breakdown'].items():
            print(f"   {severity}: {count}")
    
    if summary['issue_type_breakdown']:
        print(f"\n📋 ISSUES BY TYPE:")
        for issue_type, count in summary['issue_type_breakdown'].items():
            print(f"   {issue_type}: {count}")
    
    if issues:
        print(f"\n🔍 DETAILED ISSUES:")
        print("-" * 60)
        
        # Group by severity
        issues_df = pd.DataFrame(issues)
        for severity in ['Critical', 'High', 'Medium', 'Low']:
            severity_issues = issues_df[issues_df['severity'] == severity]
            if not severity_issues.empty:
                print(f"\n{severity.upper()} SEVERITY ({len(severity_issues)} issues):")
                for _, issue in severity_issues.iterrows():
                    print(f"  • {issue['project_id']}: {issue['description']}")
                    print(f"    Field: {issue['field']}, Value: {issue['current_value']}")
    else:
        print(f"\n🎉 NO ISSUES FOUND! All projects passed validation.")

def save_results(results: dict, output_file: str):
    """Save validation results to CSV file"""
    if results['issues']:
        issues_df = pd.DataFrame(results['issues'])
        issues_df.to_csv(output_file, index=False)
        print(f"\n💾 Results saved to: {output_file}")
    else:
        print(f"\n💾 No issues to save.")

def main():
    parser = argparse.ArgumentParser(
        description="IIR Data Quality Review System - Validate industrial project data"
    )
    parser.add_argument(
        "input_file",
        help="Path to input CSV or Excel file"
    )
    parser.add_argument(
        "-o", "--output",
        help="Output CSV file for validation results",
        default=None
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress detailed output, show only summary"
    )
    
    args = parser.parse_args()
    
    try:
        # Load data
        print(f"Loading data from: {args.input_file}")
        df = load_data(args.input_file)
        print(f"Loaded {len(df)} projects with {len(df.columns)} columns")
        
        # Run validation
        print("Running validation checks...")
        engine = DataQualityRuleEngine()
        results = engine.run_full_validation(df)
        
        # Print report
        if not args.quiet:
            print_validation_report(results)
        else:
            summary = results['summary']
            print(f"Validation complete: {summary['total_issues']} issues found in {summary['total_projects']} projects")
        
        # Save results if requested
        if args.output:
            save_results(results, args.output)
        
        # Exit with appropriate code
        sys.exit(0 if results['summary']['total_issues'] == 0 else 1)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}", file=sys.stderr)
        sys.exit(2)

if __name__ == "__main__":
    main()