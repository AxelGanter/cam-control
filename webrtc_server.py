import asyncio
import cv2
import numpy as np
from aiortc import MediaStreamTrack, RTCPeerConnection, RTCSessionDescription
from aiortc.contrib.media import MediaBlackhole
from aiohttp import web
from aiohttp.web_middlewares import middleware
import av

VIDEO_DEVICE = '/dev/video6'

class DummyVideoStreamTrack(MediaStreamTrack):
    kind = "video"
    def __init__(self):
        super().__init__()
        self.counter = 0
    async def recv(self):
        pts, time_base = await self.next_timestamp()
        import numpy as np
        # Standardgröße und Farbraum für Browser-Kompatibilität
        width, height = 640, 480
        img = np.zeros((height, width, 3), dtype=np.uint8)
        # Testbild: Farbverlauf + animierter Balken
        img[:, :, 0] = np.linspace(0, 255, width, dtype=np.uint8)  # Blauverlauf
        img[:, :, 1] = 128
        img[:, :, 2] = 255 - np.linspace(0, 255, width, dtype=np.uint8)
        # Animierter Balken
        y = (self.counter * 10) % height
        img[y:y+20, :, :] = [0, 255, 0]
        self.counter += 1
        av_frame = av.VideoFrame.from_ndarray(img, format="rgb24")
        av_frame.pts = pts
        av_frame.time_base = time_base
        import time
        print(f"[RECV] Dummy frame {self.counter} sent (shape={img.shape}), pts={av_frame.pts}, time={time.time()}")
        return av_frame

async def offer(request):
    params = await request.json()
    print("[OFFER] Incoming SDP offer:")
    print(params.get("sdp", "<no sdp>"))
    offer = RTCSessionDescription(sdp=params["sdp"], type=params["type"])
    pc = RTCPeerConnection()
    print("[OFFER] RTCPeerConnection created")
    # TEST: MediaPlayer als Quelle (statt DummyVideoStreamTrack)
    from aiortc.contrib.media import MediaPlayer
    player = MediaPlayer("/dev/video6", format="v4l2")  # Direkt von Kamera
    video_track = player.video
    sender = pc.addTrack(video_track)
    print("[OFFER] addTrack(MediaPlayer(video6_test.mp4)) verwendet")
    # Codec Preferences VOR setRemoteDescription setzen!
    from aiortc.rtcrtpsender import RTCRtpSender
    capabilities = RTCRtpSender.getCapabilities("video")
    vp8 = next((c for c in capabilities.codecs if c.name == "VP8"), None)
    h264 = next((c for c in capabilities.codecs if c.name == "H264"), None)
    transceivers = pc.getTransceivers()
    if vp8:
        print("[OFFER] Setting preferred codec: VP8")
        for transceiver in transceivers:
            transceiver.setCodecPreferences([vp8])
    elif h264:
        print("[OFFER] Setting preferred codec: H264")
        for transceiver in transceivers:
            transceiver.setCodecPreferences([h264])
    else:
        print("[OFFER] Neither VP8 nor H264 codec found in capabilities!")
    await pc.setRemoteDescription(offer)
    print("[OFFER] Remote description set")
    # Debug: Transceiver/Sender-Status
    for sender in pc.getSenders():
        print(f"[OFFER] Sender: {sender}, track: {sender.track}")
    for idx, t in enumerate(pc.getTransceivers()):
        print(f"[OFFER] Transceiver {idx}: kind={t.kind}, direction={t.direction}, currentDirection={t.currentDirection}, sender={t.sender}, receiver={t.receiver}")
        print(f"[OFFER]   Sender track: {t.sender.track}")
        print(f"[OFFER]   Receiver track: {t.receiver.track}")
        print(f"[OFFER]   Sender readyState: {getattr(t.sender, 'readyState', 'n/a')}")
        print(f"[OFFER]   Receiver readyState: {getattr(t.receiver, 'readyState', 'n/a')}")
    for idx, t in enumerate(pc.getTransceivers()):
        print(f"[OFFER] Transceiver {idx}: kind={t.kind}, direction={t.direction}, currentDirection={t.currentDirection}, sender={t.sender}, receiver={t.receiver}")
        print(f"[OFFER]   Sender track: {t.sender.track}")
        print(f"[OFFER]   Receiver track: {t.receiver.track}")
        print(f"[OFFER]   Sender readyState: {getattr(t.sender, 'readyState', 'n/a')}")
        print(f"[OFFER]   Receiver readyState: {getattr(t.receiver, 'readyState', 'n/a')}")
    answer = await pc.createAnswer()
    print("[OFFER] Answer created")
    await pc.setLocalDescription(answer)
    print("[OFFER] Local description set, sending answer")
    print("[OFFER] SDP Answer:")
    print(pc.localDescription.sdp)
    return web.json_response({"sdp": pc.localDescription.sdp, "type": pc.localDescription.type})



# CORS Middleware (korrekt)
@web.middleware
async def cors_middleware(request, handler):
    if request.method == 'OPTIONS':
        return web.Response(headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
            "Access-Control-Allow-Headers": "*"
        })
    response = await handler(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

app = web.Application(middlewares=[cors_middleware])
app.router.add_post("/offer", offer)

if __name__ == "__main__":
    web.run_app(app, port=8080)
