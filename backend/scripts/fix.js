const fs = require('fs');

try {
    const path = 'C:/Users/Alisha/Desktop/disater_management_quantum/backend/dataset/earthquake_alert_balanced_dataset.csv';
    const outPath = 'C:/Users/Alisha/Desktop/disater_management_quantum/backend/dataset/earthquake_fixed.csv';
    
    let content = fs.readFileSync(path, 'utf8');
    
    // Remove existing newlines to be safe
    content = content.replace(/\r?\n|\r/g, '');
    
    // Fix headers and data
    content = content.replace(/alert(?=\d)/g, 'alert\n');
    content = content.replace(/(green|yellow|orange|red)(?=\d)/g, '$1\n');
    
    fs.writeFileSync(outPath, content, 'utf8');
    console.log("SUCCESS NODE. Wrote bytes:", Buffer.byteLength(content, 'utf8'));
} catch (e) {
    console.error("ERROR NODE:", e);
}
