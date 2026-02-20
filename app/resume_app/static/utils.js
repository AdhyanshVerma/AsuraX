/**
 * AsuraX Resume Builder - Utils
 * Handles Toast Notifications and Custom Modals
 */

// Toast Notification
function showToast(message, type = 'info') {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container); // Append to body, fixed position
    }

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;

    // Add close button
    const closeBtn = document.createElement('span');
    closeBtn.innerHTML = '&times;';
    closeBtn.className = 'toast-close';
    closeBtn.onclick = () => {
        toast.classList.add('hide');
        setTimeout(() => toast.remove(), 300);
    };
    toast.appendChild(closeBtn);

    container.appendChild(toast);

    // Auto remove
    setTimeout(() => {
        if (toast.parentNode) {
            toast.classList.add('hide');
            setTimeout(() => toast.remove(), 300);
        }
    }, 4000);
}

// Custom Confirm Modal
function showConfirm(message) {
    return new Promise((resolve) => {
        // Create Modal Overlay
        const overlay = document.createElement('div');
        overlay.className = 'modal-overlay';

        // Create Modal Box
        const modal = document.createElement('div');
        modal.className = 'custom-modal glass-card';

        const text = document.createElement('p');
        text.textContent = message;
        text.style.marginBottom = '1.5rem';
        text.style.fontSize = '1.1rem';

        const btnContainer = document.createElement('div');
        btnContainer.style.display = 'flex';
        btnContainer.style.justifyContent = 'flex-end';
        btnContainer.style.gap = '1rem';

        const cancelBtn = document.createElement('button');
        cancelBtn.textContent = 'Cancel';
        cancelBtn.className = 'btn-glass';
        cancelBtn.style.background = 'rgba(255, 255, 255, 0.1)';
        cancelBtn.onclick = () => {
            closeModal(false);
        };

        const okBtn = document.createElement('button');
        okBtn.textContent = 'Confirm';
        okBtn.className = 'btn-glass btn-primary';
        okBtn.onclick = () => {
            closeModal(true);
        };

        btnContainer.appendChild(cancelBtn);
        btnContainer.appendChild(okBtn);

        modal.appendChild(text);
        modal.appendChild(btnContainer);
        overlay.appendChild(modal);
        document.body.appendChild(overlay);

        function closeModal(result) {
            overlay.classList.add('hide');
            setTimeout(() => overlay.remove(), 300);
            resolve(result);
        }
    });
}

// Export functions to global scope (simple script include)
window.showToast = showToast;
window.showConfirm = showConfirm;
