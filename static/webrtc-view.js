// webrtc-view.js: Holt den WebRTC-Stream vom Python-Server und zeigt ihn im <video> an
async function startWebRTCVideo(videoEl) {
    try {
        const pc = new RTCPeerConnection();
        // Wichtig: explizit Video-Track anfordern (recvonly)
        pc.addTransceiver('video', { direction: 'recvonly' });
        pc.ontrack = (event) => {
            console.log('[WebRTC] Track received:', event);
            videoEl.srcObject = event.streams[0];
        };
        const offer = await pc.createOffer();
        await pc.setLocalDescription(offer);
        console.log('[WebRTC] Local SDP offer:', pc.localDescription.sdp);
        const resp = await fetch('http://localhost:8080/offer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sdp: pc.localDescription.sdp, type: pc.localDescription.type })
        });
        if (!resp.ok) {
            const text = await resp.text();
            console.error('[WebRTC] /offer failed:', resp.status, text);
            return;
        }
        const answer = await resp.json();
        console.log('[WebRTC] Remote SDP answer:', answer.sdp);
        await pc.setRemoteDescription(answer);
        console.log('[WebRTC] Connection established');
    } catch (e) {
        console.error('[WebRTC] Error:', e);
    }
}

window.addEventListener('DOMContentLoaded', () => {
    const video = document.getElementById('webrtc-video');
    if (video) startWebRTCVideo(video);
});

// Test-Script für die Browser-Konsole:
window.testWebRTCOffer = async function() {
    const pc = new RTCPeerConnection();
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);
    console.log('[Test] Sende Test-Offer an /offer...');
    const resp = await fetch('http://localhost:8080/offer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sdp: pc.localDescription.sdp, type: pc.localDescription.type })
    });
    if (!resp.ok) {
        const text = await resp.text();
        console.error('[Test] /offer failed:', resp.status, text);
        return;
    }
    const answer = await resp.json();
    console.log('[Test] Antwort:', answer);
}
