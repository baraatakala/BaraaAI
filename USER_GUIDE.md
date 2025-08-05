# DDS Academy Building Defect Detector - User Guide

## Overview

The Building Defect Detector is an AI-powered web application designed for the Decoding Data Science (DDS) Academy AI Application Building Challenge. It automatically analyzes building survey reports to detect and classify construction defects, providing valuable insights for civil engineers, building inspectors, and property professionals.

## Getting Started

### Quick Start
1. Navigate to the application homepage
2. Upload a building survey report (PDF, DOCX, or TXT format)
3. Click "Analyze Report" to process the document
4. Review the detailed analysis results

### Test Mode
Click "Test with Sample" to analyze a pre-loaded building survey report and see the system in action.

## Features

### 1. File Upload & Processing
- **Supported Formats**: PDF, DOCX, DOC, TXT
- **File Size Limit**: 16MB maximum
- **Processing**: Automatic text extraction and preprocessing

### 2. AI-Powered Defect Detection
- **10 Defect Categories**: Structural, Moisture, Electrical, Plumbing, Roofing, HVAC, Insulation, Pest, Safety, Cosmetic
- **4 Severity Levels**: Critical, High, Medium, Low
- **Confidence Scoring**: Each detection includes a confidence percentage
- **Location Detection**: Identifies where defects are located within the building

### 3. Visual Analytics
- **Interactive Charts**: Category distribution, severity levels, timeline trends
- **Dashboard**: Comprehensive overview of all analyzed reports
- **Export Options**: JSON data export for further analysis

### 4. Navigation Features
- **Reports History**: Browse all previously analyzed reports
- **Search & Filter**: Find specific reports or defect types
- **Pagination**: Easy navigation through large datasets
- **Breadcrumb Navigation**: Always know where you are in the application

## User Interface

### Home Page
- Hero section with application overview
- File upload area with drag-and-drop support  
- Recent reports quick access
- Feature highlights and process flow

### Reports Page
- Complete history of analyzed reports
- Search functionality
- Pagination for large datasets
- Quick access to detailed reports

### Analytics Dashboard
- Key performance metrics
- Visual charts and graphs
- Data insights and recommendations
- Printable reports

### Report Detail Page
- Comprehensive defect analysis
- Priority defect highlighting
- Interactive charts
- Filtering and sorting options
- Export capabilities

## API Usage

### Analyze Report Endpoint
```http
POST /api/analyze
Content-Type: multipart/form-data
file: [building_survey_file]
```

### Get Report Data
```http
GET /api/defects/{report_id}
```

### Health Check
```http
GET /health
```

## Defect Categories Explained

### Structural
- Foundation issues, cracks, settlement
- Load-bearing elements, beams, columns
- Structural integrity concerns

### Moisture
- Water damage, leaks, dampness
- Mold growth, condensation
- Humidity-related issues

### Electrical
- Wiring problems, safety hazards
- Power distribution issues
- Electrical system faults

### Plumbing
- Pipe issues, blockages, leaks
- Water pressure problems
- Drainage system faults

### Roofing
- Roof damage, tile issues
- Guttering problems, flashing
- Weather protection failures

### HVAC
- Heating, ventilation, air conditioning
- System efficiency issues
- Temperature control problems

### Insulation
- Thermal performance issues
- Energy efficiency problems
- Heat loss, drafts

### Pest
- Infestations, termites, rodents
- Insect problems
- Biological damage

### Safety
- Fire safety issues, emergency systems
- Hazardous materials (asbestos)
- Safety code violations

### Cosmetic
- Paint, decoration issues
- Appearance problems
- Minor aesthetic concerns

## Severity Levels

### Critical
- Immediate safety risks
- Structural failures
- Emergency situations requiring urgent action

### High
- Significant problems needing professional assessment
- Major system failures
- Issues affecting building integrity

### Medium
- Noticeable problems requiring scheduled maintenance
- System inefficiencies
- Issues affecting comfort or functionality

### Low
- Minor maintenance items
- Cosmetic issues
- Preventive maintenance needs

## Best Practices

### For Optimal Results
1. Use high-quality, detailed survey reports
2. Ensure text is readable (avoid poor scans)
3. Include location information in descriptions
4. Use standard building terminology

### Report Writing Tips
- Be specific about defect locations
- Include severity indicators (urgent, critical, minor)
- Describe defects in detail
- Use consistent terminology

## Troubleshooting

### Common Issues
- **File Won't Upload**: Check file format and size limits
- **No Defects Detected**: Ensure report contains defect descriptions
- **Low Confidence Scores**: May indicate unclear or ambiguous text

### Getting Help
- Check the sample report for format examples
- Review defect categories to understand detection criteria
- Contact support for technical issues

## Technical Details

### System Requirements
- Modern web browser with JavaScript enabled
- Internet connection for initial loading
- File upload capability

### Data Privacy
- Files are processed temporarily and then deleted
- Analysis results stored in local database
- No data transmitted to external services

### Performance
- Processing time varies with document size
- Typical analysis completes in 5-15 seconds
- Results cached for quick re-access

## Project Information

This application was developed as part of the Decoding Data Science Academy AI Application Building Challenge. It demonstrates practical application of AI and machine learning techniques in the construction and building inspection industry.

### Academic Context
- Course: AI Application Building Challenge
- Institution: DDS Academy
- Focus: Real-world AI implementation
- Target: Professional building inspection workflow

For questions or support, please refer to your course materials or contact academy instructors.
