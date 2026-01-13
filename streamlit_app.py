"""
IIR Data Quality Review System - Streamlit Frontend
Web interface for uploading and validating industrial project data
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_quality_engine import DataQualityRuleEngine
import io

# Page configuration
st.set_page_config(
    page_title="IIR Data Quality Review System",
    page_icon="🏭",
    layout="wide"
)

def main():
    st.title("🏭 IIR Data Quality Review System")
    st.markdown("**Industrial Info Resources - Automated Data Quality Validation**")
    
    # Sidebar for file upload
    with st.sidebar:
        st.header("📁 Upload Data")
        uploaded_file = st.file_uploader(
            "Choose CSV or Excel file",
            type=['csv', 'xlsx', 'xls'],
            help="Upload your industrial project data for validation"
        )
        
        st.markdown("---")
        st.markdown("### 📋 System Info")
        st.info("""
        **Validation Checks:**
        - Missing critical data
        - Negative investments
        - Date logic errors
        - Regional rule violations
        - Industry thresholds
        """)
    
    if uploaded_file is not None:
        # Load data
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            
            st.success(f"✅ File uploaded successfully: {uploaded_file.name}")
            
            # Display data overview
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Projects", len(df))
            with col2:
                st.metric("Columns", len(df.columns))
            with col3:
                st.metric("Industries", df['industry'].nunique() if 'industry' in df.columns else 'N/A')
            with col4:
                st.metric("Regions", df['region'].nunique() if 'region' in df.columns else 'N/A')
            
            # Data preview
            with st.expander("📊 Data Preview", expanded=False):
                st.dataframe(df.head(10), use_container_width=True)
            
            # Run validation
            st.markdown("---")
            st.header("🔍 Validation Results")
            
            if st.button("🚀 Run Data Quality Validation", type="primary"):
                with st.spinner("Running validation checks..."):
                    # Initialize validation engine
                    engine = DataQualityRuleEngine()
                    results = engine.run_full_validation(df)
                    
                    # Display summary
                    summary = results['summary']
                    issues = results['issues']
                    
                    # Summary metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Issues", summary['total_issues'])
                    with col2:
                        st.metric("Projects with Issues", summary['projects_with_issues'])
                    with col3:
                        clean_projects = summary['total_projects'] - summary['projects_with_issues']
                        st.metric("Clean Projects", clean_projects)
                    with col4:
                        if summary['total_projects'] > 0:
                            quality_score = (clean_projects / summary['total_projects']) * 100
                            st.metric("Quality Score", f"{quality_score:.1f}%")
                    
                    if issues:
                        # Severity breakdown chart
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            if summary['issue_severity_breakdown']:
                                fig_severity = px.pie(
                                    values=list(summary['issue_severity_breakdown'].values()),
                                    names=list(summary['issue_severity_breakdown'].keys()),
                                    title="Issues by Severity",
                                    color_discrete_map={
                                        'Critical': '#ff4444',
                                        'High': '#ff8800',
                                        'Medium': '#ffaa00',
                                        'Low': '#44aa44'
                                    }
                                )
                                st.plotly_chart(fig_severity, use_container_width=True)
                        
                        with col2:
                            if summary['issue_type_breakdown']:
                                fig_type = px.bar(
                                    x=list(summary['issue_type_breakdown'].keys()),
                                    y=list(summary['issue_type_breakdown'].values()),
                                    title="Issues by Type",
                                    color=list(summary['issue_type_breakdown'].values()),
                                    color_continuous_scale="Reds"
                                )
                                fig_type.update_layout(showlegend=False)
                                st.plotly_chart(fig_type, use_container_width=True)
                        
                        # Detailed issues table
                        st.subheader("📋 Detailed Issues")
                        
                        # Filter by severity
                        severity_filter = st.selectbox(
                            "Filter by Severity",
                            options=['All'] + list(summary['issue_severity_breakdown'].keys()),
                            index=0
                        )
                        
                        issues_df = pd.DataFrame(issues)
                        if severity_filter != 'All':
                            issues_df = issues_df[issues_df['severity'] == severity_filter]
                        
                        # Color code by severity
                        def highlight_severity(row):
                            if row['severity'] == 'Critical':
                                return ['background-color: #ffebee'] * len(row)
                            elif row['severity'] == 'High':
                                return ['background-color: #fff3e0'] * len(row)
                            elif row['severity'] == 'Medium':
                                return ['background-color: #fffde7'] * len(row)
                            else:
                                return [''] * len(row)
                        
                        styled_df = issues_df.style.apply(highlight_severity, axis=1)
                        st.dataframe(styled_df, use_container_width=True)
                        
                        # Download results
                        csv_buffer = io.StringIO()
                        issues_df.to_csv(csv_buffer, index=False)
                        
                        st.download_button(
                            label="📥 Download Issues Report (CSV)",
                            data=csv_buffer.getvalue(),
                            file_name=f"iir_validation_issues_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv"
                        )
                        
                        # Priority actions
                        st.subheader("⚠️ Priority Actions Required")
                        
                        critical_issues = issues_df[issues_df['severity'] == 'Critical']
                        if not critical_issues.empty:
                            st.error(f"🚨 **{len(critical_issues)} Critical Issues** require immediate attention:")
                            for _, issue in critical_issues.head(5).iterrows():
                                st.write(f"• **{issue['project_id']}**: {issue['description']}")
                        
                        high_issues = issues_df[issues_df['severity'] == 'High']
                        if not high_issues.empty:
                            st.warning(f"⚡ **{len(high_issues)} High Priority Issues** need review:")
                            for _, issue in high_issues.head(3).iterrows():
                                st.write(f"• **{issue['project_id']}**: {issue['description']}")
                    
                    else:
                        st.success("🎉 **No validation issues found!** All projects passed quality checks.")
                        st.balloons()
        
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
            st.info("Please ensure your file contains the required columns: project_id, industry, region, etc.")
    
    else:
        # Landing page content
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.header("🎯 System Overview")
            st.markdown("""
            **Industrial Info Resources (IIR)** processes thousands of industrial project records daily. 
            This system automates data quality validation with:
            
            - **100+ validation rules** per project
            - **Regional variations** (China, UK, US, Europe)
            - **Industry-specific thresholds** (12+ sectors)
            - **Scalable processing** for large datasets
            """)
        
        with col2:
            st.header("🔧 Key Features")
            st.markdown("""
            **Multi-Level Validation:**
            - ✅ Basic data integrity checks
            - ✅ Business logic validation
            - ✅ Regional rule compliance
            - ✅ Industry-specific thresholds
            
            **Smart Reporting:**
            - 📊 Interactive dashboards
            - 📋 Detailed issue tracking
            - 📥 Exportable reports
            - ⚡ Priority-based alerts
            """)
        
        st.markdown("---")
        st.header("📋 Sample Data Format")
        
        # Show expected columns
        sample_data = {
            'project_id': ['PRJ001', 'PRJ002'],
            'project_name': ['Chemical Plant Expansion', 'Food Processing Facility'],
            'country': ['China', 'United Kingdom'],
            'region': ['Asia', 'Europe'],
            'industry': ['Petrochemicals', 'Food & Beverage'],
            'investment_usd_millions': [850, 45],
            'duration_months': [30, 9],
            'capacity': [500000, 25000]
        }
        
        sample_df = pd.DataFrame(sample_data)
        st.dataframe(sample_df, use_container_width=True)
        
        st.info("💡 **Tip**: Your uploaded file should contain similar columns for optimal validation results.")

if __name__ == "__main__":
    main()