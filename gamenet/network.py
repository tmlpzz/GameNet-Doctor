"""Windows native ICMP echo; no shell invocation or locale-dependent parsing."""
import ctypes as C
import socket
import sys
from .core import Sample, now

class IPOption(C.Structure):
    _fields_ = [("Ttl", C.c_ubyte), ("Tos", C.c_ubyte), ("Flags", C.c_ubyte),
                ("OptionsSize", C.c_ubyte), ("OptionsData", C.c_void_p)]

class EchoReply(C.Structure):
    _fields_ = [("Address", C.c_uint32), ("Status", C.c_uint32),
                ("RoundTripTime", C.c_uint32), ("DataSize", C.c_uint16),
                ("Reserved", C.c_uint16), ("Data", C.c_void_p),
                ("Options", IPOption)]

# IP_STATUS values from ipstatus.h
UNREACHABLE = {11002, 11003, 11004, 11005, 11009, 11012, 11013, 11014, 11018, 11040}

def resolve(target):
    if not target or len(target) > 253 or any(c.isspace() for c in target):
        raise ValueError("Invalid IPv4 address or hostname")
    return socket.getaddrinfo(target, None, socket.AF_INET, socket.SOCK_STREAM)[0][4][0]

class IcmpProbe:
    def __init__(self):
        if sys.platform != "win32":
            raise OSError("Windows only")
        self.dll = C.WinDLL("iphlpapi", use_last_error=True)
        self.dll.IcmpCreateFile.argtypes = []
        self.dll.IcmpCreateFile.restype = C.c_void_p
        self.dll.IcmpCloseHandle.argtypes = [C.c_void_p]
        self.dll.IcmpCloseHandle.restype = C.c_int
        self.dll.IcmpSendEcho.argtypes = [C.c_void_p, C.c_uint32, C.c_void_p,
            C.c_uint16, C.c_void_p, C.c_void_p, C.c_uint32, C.c_uint32]
        self.dll.IcmpSendEcho.restype = C.c_uint32
        self.handle = self.dll.IcmpCreateFile()
        if not self.handle or self.handle == C.c_void_p(-1).value:
            raise C.WinError(C.get_last_error())

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.dll.IcmpCloseHandle(self.handle)

    def ping(self, ip, timeout=1000):
        addr = int.from_bytes(socket.inet_aton(ip), sys.byteorder)
        payload = C.create_string_buffer(b"GameNet Doctor")
        reply = C.create_string_buffer(C.sizeof(EchoReply) + len(payload) + 32)
        C.set_last_error(0)
        count = self.dll.IcmpSendEcho(self.handle, addr, payload, len(payload), None,
                                    reply, len(reply), timeout)
        if count:
            result = EchoReply.from_buffer(reply)
            if result.Status == 0:
                return Sample(now(), "ok", float(result.RoundTripTime))
            code = result.Status
        else:
            code = C.get_last_error()
        status = "timeout" if code == 11010 else "unreachable" if code in UNREACHABLE else "error"
        return Sample(now(), status, detail=str(code))
