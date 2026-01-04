import sys
import argparse
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from risk_assessor import RiskAssessmentEngine
from report_generator import ReportGenerator
from interactive_assessment import InteractiveAssessment

def print_banner():
    print("=" * 70)
    print("  AUTOMATED VENDOR CONTRACT RISK ASSESSMENT TOOL")
    print("  Phase 2: Framework Implementation")
    print("=" * 70)
    print()

def main():

    parser = argparse.ArgumentParser(
        description='Automated Vendor Contract Risk Assessment',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 assess_contract.py --file vendor_contract.html

  python3 assess_contract.py --interactive

  python3 assess_contract.py --directory contracts_folder/

  python3 assess_contract.py --file contract.html --output my_report.html

For more information, see README.md or docs/USER_GUIDE.md
"""
    )