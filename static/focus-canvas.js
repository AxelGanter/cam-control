// focus-canvas.js: Zeigt den mittleren Ausschnitt des MJPEG-Streams im Canvas an
window.addEventListener('DOMContentLoaded', () => {
    const video = document.getElementById('webrtc-video');
    const canvas = document.getElementById('focus-canvas');
    if (!video || !canvas) return;
    const ctx = canvas.getContext('2d');
    function drawCenter() {
        if (video.readyState < 2) return requestAnimationFrame(drawCenter);
        const w = video.videoWidth;
        const h = video.videoHeight;
        if (!w || !h) return requestAnimationFrame(drawCenter);
        const cw = canvas.width;
        const ch = canvas.height;
        const sx = Math.max(0, Math.floor(w/2 - cw/2));
        const sy = Math.max(0, Math.floor(h/2 - ch/2));
        ctx.clearRect(0,0,cw,ch);
        ctx.drawImage(video, sx, sy, cw, ch, 0, 0, cw, ch);
        requestAnimationFrame(drawCenter);
    }
    video.addEventListener('play', drawCenter);
});
