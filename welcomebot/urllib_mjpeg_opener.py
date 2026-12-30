"""urllib adapter that opens the MaixCam MJPEG HTTP stream."""

import urllib.request

from welcomebot.i_mjpeg_stream import IMjpegStream

_HTTP_GET = "GET"


class UrllibMjpegOpener:
    """Open a GET stream with the process HTTP stack."""

    def open(self, url: str, timeout_sec: float) -> IMjpegStream:
        """Return the live HTTP body. Callers close it after a drop."""
        request = urllib.request.Request(url, method=_HTTP_GET)
        return urllib.request.urlopen(request, timeout=timeout_sec)
