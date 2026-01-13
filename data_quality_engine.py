"""
IIR Data Quality Review System - Core Engine
Flexible rule engine for validating industrial project data
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Any
import re

class DataQualityRuleEngine:
    """Flexible rule engine for IIR data quality validation"""
    
    def __init__(self):
        self.regional_rules = self._load_regional_rules()
        self.industry_rules = self._load_industry_rules()
    
    def _load_regional_rules(self) -> Dict:
        """Load region-specific validation rules"""
        return {
            'China': {
                'petrochemicals_min_duration_months': 10,
                'food_beverage_min_duration_months': 6
            },
            'United Kingdom': {
                'petrochemicals_min_duration_months': 18,
                'food_beverage_min_duration_months': 9
            },
            'Europe': {
                'petrochemicals_min_duration_months': 15,
                'food_beverage_min_duration_months': 8
            },
            'United States': {
                'petrochemicals_min_duration_months': 12,
                'food_beverage_min_duration_months': 7
            }
        }
    
    def _load_industry_rules(self) -> Dict:
        """Load industry-specific validation rules"""
        return {
            'Petroleum Refining': {'min_investment_millions': 100},
            'Food & Beverage': {'min_investment_millions': 20},
            'Petrochemicals': {'min_investment_millions': 150},
            'Pharmaceuticals': {'min_investment_millions': 50},
            'Metals & Minerals': {'min_investment_millions': 75},
            'Power & Utilities': {'min_investment_millions': 200},
            'Electronics': {'min_investment_millions': 100}
        }
    
    def validate_basic_data_integrity(self, df: pd.DataFrame) -> List[Dict]:
        """Perform basic data integrity checks"""
        issues = []
        
        for idx, row in df.iterrows():
            project_id = row.get('project_id', f'Row_{idx}')
            
            # Missing capacity
            if pd.isna(row.get('capacity')):
                issues.append({
                    'project_id': project_id,
                    'issue_type': 'Missing Data',
                    'severity': 'High',
                    'field': 'capacity',
                    'description': 'Missing capacity value',
                    'current_value': 'NULL'
                })
            
            # Negative investment
            investment = row.get('investment_usd_millions')
            if pd.notna(investment) and investment < 0:
                issues.append({
                    'project_id': project_id,
                    'issue_type': 'Data Error',
                    'severity': 'Critical',
                    'field': 'investment_usd_millions',
                    'description': 'Negative investment value',
                    'current_value': investment
                })
            
            # Date validation
            if not self._validate_date_logic(row):
                issues.append({
                    'project_id': project_id,
                    'issue_type': 'Date Logic Error',
                    'severity': 'High',
                    'field': 'dates',
                    'description': 'Invalid date logic or format',
                    'current_value': f"Start: {row.get('start_date')}, End: {row.get('completion_date')}"
                })
        
        return issues
    
    def _validate_date_logic(self, row) -> bool:
        """Validate date logic for a project"""
        try:
            start_date = pd.to_datetime(row.get('start_date'))
            completion_date = pd.to_datetime(row.get('completion_date'))
            return start_date < completion_date
        except:
            return False
    
    def validate_regional_rules(self, df: pd.DataFrame) -> List[Dict]:
        """Apply region-specific validation rules"""
        issues = []
        
        for idx, row in df.iterrows():
            project_id = row.get('project_id', f'Row_{idx}')
            country = row.get('country')
            region = row.get('region')
            industry = row.get('industry')
            duration = row.get('duration_months')

            # Convert duration safely to numeric
            duration = pd.to_numeric(duration, errors='coerce')
            
            # Use country-specific rules if available, otherwise region rules
            rule_key = country if country in self.regional_rules else region
            
            if rule_key in self.regional_rules and pd.notna(duration):
                rules = self.regional_rules[rule_key]
                
                # Check petrochemicals duration
                if industry == 'Petrochemicals' and 'petrochemicals_min_duration_months' in rules:
                    min_duration = rules['petrochemicals_min_duration_months']
                    if duration < min_duration:
                        issues.append({
                            'project_id': project_id,
                            'issue_type': 'Regional Rule Violation',
                            'severity': 'Medium',
                            'field': 'duration_months',
                            'description': f'Petrochemical duration ({duration}m) below {rule_key} minimum ({min_duration}m)',
                            'current_value': duration
                        })
                
                # Check food & beverage duration
                if industry == 'Food & Beverage' and 'food_beverage_min_duration_months' in rules:
                    min_duration = rules['food_beverage_min_duration_months']
                    if duration < min_duration:
                        issues.append({
                            'project_id': project_id,
                            'issue_type': 'Regional Rule Violation',
                            'severity': 'Medium',
                            'field': 'duration_months',
                            'description': f'Food & Beverage duration ({duration}m) below {rule_key} minimum ({min_duration}m)',
                            'current_value': duration
                        })
        
        return issues
    
    def validate_industry_rules(self, df: pd.DataFrame) -> List[Dict]:
        """Apply industry-specific validation rules"""
        issues = []
        
        for idx, row in df.iterrows():
            project_id = row.get('project_id', f'Row_{idx}')
            industry = row.get('industry')
            investment = row.get('investment_usd_millions')
            
            if industry in self.industry_rules and pd.notna(investment) and investment > 0:
                min_investment = self.industry_rules[industry]['min_investment_millions']
                
                if investment < min_investment:
                    issues.append({
                        'project_id': project_id,
                        'issue_type': 'Industry Rule Violation',
                        'severity': 'Medium',
                        'field': 'investment_usd_millions',
                        'description': f'{industry} investment (${investment}M) below minimum (${min_investment}M)',
                        'current_value': investment
                    })
        
        return issues
    
    def run_full_validation(self, df: pd.DataFrame) -> Dict:
        """Execute complete validation pipeline"""
        all_issues = []
        
        # Run all validation stages
        basic_issues = self.validate_basic_data_integrity(df)
        regional_issues = self.validate_regional_rules(df)
        industry_issues = self.validate_industry_rules(df)
        
        all_issues.extend(basic_issues)
        all_issues.extend(regional_issues)
        all_issues.extend(industry_issues)
        
        # Generate summary statistics
        summary = self._generate_validation_summary(all_issues, len(df))
        
        return {
            'issues': all_issues,
            'summary': summary
        }
    
    def _generate_validation_summary(self, issues: List[Dict], total_projects: int) -> Dict:
        """Generate validation summary statistics"""
        if not issues:
            return {
                'total_projects': total_projects,
                'total_issues': 0,
                'projects_with_issues': 0,
                'issue_severity_breakdown': {},
                'issue_type_breakdown': {}
            }
        
        issues_df = pd.DataFrame(issues)
        
        return {
            'total_projects': total_projects,
            'total_issues': len(issues),
            'projects_with_issues': issues_df['project_id'].nunique(),
            'issue_severity_breakdown': issues_df['severity'].value_counts().to_dict(),
            'issue_type_breakdown': issues_df['issue_type'].value_counts().to_dict()
        }