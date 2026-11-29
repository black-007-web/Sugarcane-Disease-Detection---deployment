const backendStatus = document.querySelector('[data-backend-status]');

if (backendStatus) {
    const statusLabel = backendStatus.querySelector('.backend-status-label');
    let checkInProgress = false;

    async function checkBackendStatus() {
        if (checkInProgress) return;
        checkInProgress = true;

        const controller = new AbortController();
        const timeoutId = window.setTimeout(() => controller.abort(), 8000);

        try {
            const response = await fetch(window.apiUrl('/api/health'), {
                cache: 'no-store',
                signal: controller.signal,
            });
            if (!response.ok) throw new Error(`Backend returned ${response.status}.`);

            const health = await response.json();
            if (health.status !== 'ok' || !Array.isArray(health.loaded_models) || health.loaded_models.length === 0) {
                throw new Error('Backend health check failed.');
            }

            backendStatus.dataset.state = 'online';
            statusLabel.textContent = 'Backend online';
            backendStatus.title = `Connected · ${health.loaded_models.length} models ready`;
        } catch (error) {
            backendStatus.dataset.state = 'offline';
            statusLabel.textContent = 'Backend offline';
            backendStatus.title = error.message || 'Could not reach the prediction API.';
        } finally {
            window.clearTimeout(timeoutId);
            checkInProgress = false;
        }
    }

    checkBackendStatus();
    window.setInterval(checkBackendStatus, 30000);
}
