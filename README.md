# Data Quality Review System for Industrial Info Resources (IIR)

## Project Overview

This project implements a comprehensive data quality review system to assist Industrial Info Resources (IIR) in automating and streamlining their project data validation process. The system handles regional and industry-specific validation rules for industrial project data across multiple sectors and geographical regions.

## Background

IIR processes thousands of industrial project records daily, each requiring comprehensive data quality checks before client release. The current manual review process involves:
- **Technical Review**: 100+ distinct checks per project by industry-specific managers globally
- **Editorial Review**: Grammar, style, and formatting validation
- **Regional Variations**: Different validation rules based on geography
- **Industry Variations**: Sector-specific validation requirements

## Project Structure

```
├── data_quality_analysis.ipynb    # Main Jupyter notebook with analysis and implementation
├── data_quality_engine.py          # Core validation engine (Python module)
├── streamlit_app.py                # Web interface for file upload and validation
├── validate_data.py                # Command-line interface for batch processing
├── iir_sample_projects.csv         # Sample project data with embedded quality issues
├── requirements.txt                # Python dependencies with detailed comments
└── README.md                       # This documentation file
```

## Key Features

### 1. **Flexible Rule Engine**
- Configuration-driven validation rules by region and industry
- Support for complex business logic validation
- Extensible rule framework for new requirements

### 2. **Multi-Level Validation**
- **Data Type Validation**: Ensures correct data formats
- **Business Logic Validation**: Checks industry-specific constraints
- **Cross-Field Validation**: Validates relationships between fields
- **Regional Rule Application**: Applies location-specific rules

### 3. **Scalable Architecture**
- Handles thousands of projects per reviewer
- Supports 12+ industries across multiple regions
- Batch processing capabilities

## Installation and Setup

1. **Clone or download the project files**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch Jupyter Notebook:**
   ```bash
   jupyter notebook
   ```

4. **Open `data_quality_analysis.ipynb`** to explore the implementation

## Sample Data

The `iir_sample_projects.csv` file contains ~30 sample project records with various embedded data quality issues including:
- Missing capacity values
- Invalid date ranges
- Negative investment amounts
- Inconsistent status and timeline combinations
- Below-threshold investment values requiring review

## Implementation Approach

### Core Components

1. **Data Loader**: Handles CSV import and basic data type conversion
2. **Rule Engine**: Configurable validation framework supporting:
   - Regional rule variations (e.g., China vs UK duration thresholds)
   - Industry-specific rules (e.g., Petrochemicals vs Food & Beverage investment thresholds)
3. **Validation Pipeline**: Orchestrates multiple validation stages
4. **Report Generator**: Produces detailed validation reports with issue categorization

### Key Design Decisions

- **Rule-based approach**: Enables easy modification and extension of validation logic
- **Pandas-based processing**: Efficient handling of large datasets
- **Modular architecture**: Separates concerns for maintainability
- **Configuration-driven**: Rules stored separately from code for business user modification

## Usage Options

### 1. **Web Interface (Streamlit)**
```bash
streamlit run streamlit_app.py
```
- Upload CSV/Excel files through web browser
- Interactive dashboards and visualizations
- Download validation reports
- Real-time validation results

### 2. **Command Line Interface**
```bash
python validate_data.py input_file.csv
python validate_data.py input_file.xlsx -o results.csv
```
- Batch processing for large datasets
- Automated validation in CI/CD pipelines
- Scriptable for integration with other systems

### 3. **Jupyter Notebook**
```bash
jupyter notebook
```
- Open `data_quality_analysis.ipynb` for interactive analysis
- Explore validation logic and customize rules
- Prototype new validation requirements

## Usage Examples

The system demonstrates:
- Loading and exploring industrial project data
- Implementing regional and industry-specific validation rules
- Handling file uploads (CSV/Excel) through web interface
- Generating comprehensive validation reports
- Identifying common data quality patterns across industries

## Technical Requirements

- **Python 3.8+**
- **Pandas 2.0+** for data manipulation
- **Streamlit 1.28+** for web interface
- **Plotly 5.15+** for interactive visualizations
- **Jupyter** for interactive analysis
- See `requirements.txt` for complete dependency list

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch web interface:**
   ```bash
   streamlit run streamlit_app.py
   ```

3. **Upload your data file** (CSV or Excel) and run validation

4. **View results** with interactive charts and download reports

## Future Enhancements

- Integration with IIR's proprietary system APIs
- Machine learning-based anomaly detection
- Real-time validation dashboard
- Automated reviewer assignment based on expertise
- Historical trend analysis for data quality metrics

## Notes

- This implementation uses sample data only
- Real IIR data contains additional complexity not represented in samples
- Regional/industry rules are simplified for demonstration purposes
- Production implementation would require integration with existing IIR systems

## Getting Started

1. Review the sample data in `iir_sample_projects.csv`
2. Open and run `data_quality_analysis.ipynb`
3. Explore the validation results and modify rules as needed
4. Extend the framework for additional validation requirements# Data-Quality-Review-System
