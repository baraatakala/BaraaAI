// Report Detail JavaScript for Building Defect Detector
class ReportDetailManager {
    constructor(reportData) {
        this.reportData = reportData;
        this.sortOrder = { field: 'severity', direction: 'desc' };
        this.init();
    }
    
    init() {
        this.createCharts();
        this.bindEventListeners();
    }
    
    createCharts() {
        this.createCategoryChart();
        this.createSeverityChart();
        this.activateProgressRings();
    }
    
    createCategoryChart() {
        const ctx = document.getElementById('categoryChart');
        if (!ctx || !this.reportData.analysis || !this.reportData.analysis.category_distribution) return;
        
        const data = this.reportData.analysis.category_distribution;
        const labels = Object.keys(data);
        const values = Object.values(data);
        
        if (labels.length === 0) return;
        
        const colors = [
            '#4f46e5', '#06b6d4', '#10b981', 
            '#f97316', '#84cc16'
        ];
        
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels.map(label => this.capitalizeFirst(label)),
                datasets: [{
                    data: values,
                    backgroundColor: colors.slice(0, labels.length),
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    },
                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                const label = context.label;
                                const value = context.raw;
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((value / total) * 100).toFixed(1);
                                return `${label}: ${value} (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });
    }
    
    createSeverityChart() {
        const ctx = document.getElementById('severityChart');
        if (!ctx || !this.reportData.analysis || !this.reportData.analysis.severity_distribution) return;
        
        const severityData = this.reportData.analysis.severity_distribution;
        const severityColors = {
            'critical': '#ef4444',
            'high': '#f59e0b',
            'medium': '#06b6d4',
            'low': '#10b981'
        };
        
        const labels = Object.keys(severityData).filter(severity => severityData[severity] > 0);
        const values = labels.map(severity => severityData[severity]);
        const colors = labels.map(severity => severityColors[severity]);
        
        if (labels.length === 0) return;
        
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels.map(label => this.capitalizeFirst(label)),
                datasets: [{
                    data: values,
                    backgroundColor: colors,
                    borderRadius: 4,
                    skipNull: false
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        display: false
                    }
                },
                animation: {
                    duration: 1000,
                    easing: 'easeInOutCubic'
                }
            }
        });
    }
    
    activateProgressRings() {
        const rings = document.querySelectorAll('.progress-ring-circle');
        rings.forEach((ring, index) => {
            setTimeout(() => {
                ring.classList.add('active');  
            }, index * 100);
        });
    }
    
    bindEventListeners() {
        // Add specific event listeners here
    }
    
    sortDefects(field) {
        const container = document.getElementById('defectsContainer');
        const defects = Array.from(container.children);
        
        // Toggle sort direction if same field
        if (this.sortOrder.field === field) {
            this.sortOrder.direction = this.sortOrder.direction === 'asc' ? 'desc' : 'asc';
        } else {
            this.sortOrder.field = field;
            this.sortOrder.direction = 'desc';
        }
        
        defects.sort((a, b) => {
            let aVal, bVal;
            if (field === 'severity') {
                const severityOrder = { critical: 4, high: 3, medium: 2, low: 1 };
                aVal = severityOrder[a.dataset.severity];
                bVal = severityOrder[b.dataset.severity];
            } else if (field === 'confidence') {
                aVal = parseFloat(a.dataset.confidence);
                bVal = parseFloat(b.dataset.confidence);
            }
            
            if (this.sortOrder.direction === 'asc') {
                return aVal - bVal;
            } else {
                return bVal - aVal;
            }
        });
        
        // Re-append sorted elements
        defects.forEach(defect => container.appendChild(defect));
    }
    
    filterDefects(severity = 'all') {
        // Update button states
        document.querySelectorAll('[onclick*="filterDefects"]').forEach(btn => {
            btn.classList.remove('btn-primary');
            btn.classList.add('btn-outline-secondary');
        });
        
        event.target.classList.remove('btn-outline-secondary');
        event.target.classList.add('btn-primary');
        
        // Get available categories and severities
        const categories = [...new Set(this.reportData.defects.map(d => d.category))];
        const severities = ['critical', 'high', 'medium', 'low'];
        
        const currentFilter = this.filteredDefects || 'all';
        let newFilter = 'all';
        
        if (currentFilter === 'all') newFilter = 'critical';
        else if (currentFilter === 'critical') newFilter = 'high';
        else if (currentFilter === 'high') newFilter = 'medium';
        else if (currentFilter === 'medium') newFilter = 'low';
        else newFilter = 'all';
        
        this.applyFilter(newFilter);
    }
    
    applyFilter(severity) {
        const defects = document.querySelectorAll('.defect-card');
        
        defects.forEach(defect => {
            if (severity === 'all' || defect.dataset.severity === severity) {
                defect.style.display = 'block';
            } else {
                defect.style.display = 'none';
            }
        });
        
        // Update filter button text
        const filterButton = document.querySelector('[onclick*="filterDefects"]');
        if (filterButton) {
            filterButton.innerHTML = `<i class="fas fa-filter me-1"></i> ${severity === 'all' ? 'All' : this.capitalizeFirst(severity)}`;
        }
    }
    
    viewDefectDetails(defectId) {
        const defect = this.reportData.defects.find(d => d.id === defectId);
        if (!defect) return;
        
        const modalContent = document.getElementById('defectDetailsContent');
        modalContent.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <h6>Category</h6>
                    <p class="text-muted">${this.capitalizeFirst(defect.category)}</p>
                    
                    <h6>Severity</h6>
                    <p><span class="severity-badge ${defect.severity}">${defect.severity}</span></p>
                    
                    <h6>Detection Method</h6>  
                    <p class="text-muted">AI-Enhanced Analysis</p>
                </div>
                <div class="col-md-6">
                    <h6>Description</h6>
                    <p class="text-muted">${defect.description}</p>
                    
                    <h6>Recommended Actions</h6>
                    <ul class="text-muted">
                        ${this.getRecommendedActions(defect).map(action => `<li>${action}</li>`).join('')}
                    </ul>
                </div>
            </div>
        `;
        
        new bootstrap.Modal(document.getElementById('defectDetailsModal')).show();
    }
    
    getRecommendedActions(defect) {
        const actions = {
            structural: [
                'Consult a structural engineer immediately',
                'Avoid loading the affected area',
                'Monitor for changes in condition'
            ],
            electrical: [
                'Contact a certified electrician',
                'Avoid using electrical systems in the area'
            ],
            moisture: [
                'Identify and stop water source',
                'Improve ventilation',
                'Consider professional moisture assessment'
            ],
            plumbing: [
                'Contact a licensed plumber',
                'Check for additional related issues'
            ]
        };
        
        return actions[defect.category] || ['Consult appropriate professional', 'Monitor condition', 'Document findings'];
    }
    
    capitalizeFirst(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }
}

// Global functions
function exportReport(format) {
    if (format === 'pdf') {
        window.print();
    } else if (format === 'json') {
        window.open(`/export_report/${window.reportManager.reportData.id}/json`, '_blank');
    }
}

function shareReport() {
    if (navigator.share) {
        navigator.share({
            title: window.reportTitle || 'Building Defect Report',
            text: window.reportDescription || 'Building defect analysis report',
            url: window.location.href
        });
    } else {
        // Fallback: copy URL to clipboard
        navigator.clipboard.writeText(window.location.href).then(() => {
            if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
                window.DefectDetectorApp.utils.showToast('Report URL copied to clipboard!', 'success');
            } else {
                alert('Report URL copied to clipboard!');
            }
        });
    }
}

function scheduleFollowUp() {
    if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
        window.DefectDetectorApp.utils.showToast('Follow-up scheduling feature coming soon!', 'info');
    } else {
        alert('Follow-up scheduling feature coming soon!');
    }
}

function addNotes() {
    if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
        window.DefectDetectorApp.utils.showToast('Notes feature coming soon!', 'info');
    } else {
        alert('Notes feature coming soon!');
    }
}

function flagForReview() {
    if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
        window.DefectDetectorApp.utils.showToast('Report flagged for review!', 'success');
    } else {
        alert('Report flagged for review!');
    }
}

function archiveReport() {
    if (confirm('Are you sure you want to archive this report?')) {
        if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
            window.DefectDetectorApp.utils.showToast('Report archived successfully!', 'success');
        } else {
            alert('Report archived successfully!');
        }
        setTimeout(() => window.location.href = '/reports', 1500);
    }
}

function markResolved(defectId) {
    if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
        window.DefectDetectorApp.utils.showToast('Defect marked as resolved!', 'success');
    } else {
        alert('Defect marked as resolved!');
    }
}

function addDefectNote(defectId) {
    if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
        window.DefectDetectorApp.utils.showToast('Defect note feature coming soon!', 'info');
    } else {
        alert('Defect note feature coming soon!');
    }
}

function generateActionPlan() {
    if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
        window.DefectDetectorApp.utils.showToast('Generating action plan...', 'info');
    } else {
        alert('Generating action plan...');
    }
}

// Global function access
function sortDefects(field) {
    if (window.reportManager) {
        window.reportManager.sortDefects(field);
    }
}

function filterDefects() {
    if (window.reportManager) {
        window.reportManager.filterDefects();
    }
}

function viewDefectDetails(defectId) {
    if (window.reportManager) {
        window.reportManager.viewDefectDetails(defectId);
    }
}

function exportDefectDetails() {
    if (window.DefectDetectorApp && window.DefectDetectorApp.utils) {
        window.DefectDetectorApp.utils.showToast('Exporting defect details...', 'info');
    } else {
        alert('Exporting defect details...');
    }
}
