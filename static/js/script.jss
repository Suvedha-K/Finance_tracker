// This listens for Ctrl+Z globally on the page
window.addEventListener('keydown', function(event) {
    const isZ = event.key.toLowerCase() === 'z';
    const isCtrl = event.ctrlKey || event.metaKey;

    if (isCtrl && isZ) {
        event.preventDefault(); // Stop default browser undo
        console.log("Restore triggered!");
        
        // Jump to the undo route in Python
        window.location.href = '/undo';
    }
});

// Auto-fill date on page load
document.addEventListener('DOMContentLoaded', () => {
    const dateInput = document.getElementById('datePicker');
    if (dateInput) {
        dateInput.value = new Date().toISOString().split('T')[0];
    }
});