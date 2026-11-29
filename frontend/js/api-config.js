const isLocalDevelopment = ['localhost', '127.0.0.1'].includes(window.location.hostname);

window.API_BASE_URL = 'https://sugarcane-disease-detection-deployment-production.up.railway.app';
if (isLocalDevelopment) window.API_BASE_URL = 'http://127.0.0.1:5000';
window.MODEL_REGISTRY = {
    efficientnet: {
        display_name: 'EfficientNetB0',
        short_name: 'EfficientNet',
        color: '#66bb6a',
        preprocess: 'efficientnet'
    },
    densenet201: {
        display_name: 'DenseNet201',
        short_name: 'DenseNet',
        color: '#42a5f5',
        preprocess: 'densenet'
    },
    mobilenetv3: {
        display_name: 'MobileNetV3Large',
        short_name: 'MobileNet',
        color: '#ffa726',
        preprocess: 'mobilenet_v3'
    }
};
window.MODEL_ORDER = ['efficientnet', 'densenet201', 'mobilenetv3'];
window.apiUrl = function (path) {
    if (!window.API_BASE_URL || window.API_BASE_URL.includes('YOUR-RAILWAY-SERVICE')) {
        throw new Error('Replace the Railway URL placeholder in js/api-config.js with your backend URL.');
    }
    return new URL(path, window.API_BASE_URL).toString();
};
