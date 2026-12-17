import os
import subprocess

if os.name == "nt":
    import ctypes
    from ctypes import wintypes

    class _Compteurs(ctypes.Structure):
        _fields_ = [(nom, wintypes.LARGE_INTEGER) for nom in
                    ("TotalUserTime", "TotalKernelTime", "ThisPeriodTotalUserTime", "ThisPeriodTotalKernelTime")]
        _fields_ += [(nom, wintypes.DWORD) for nom in
                     ("TotalPageFaultCount", "TotalProcesses", "ActiveProcesses", "TotalTerminatedProcesses")]

    _noyau = ctypes.WinDLL("kernel32", use_last_error=True)
    _noyau.CreateJobObjectW.restype = wintypes.HANDLE
    _noyau.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    _noyau.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    _noyau.QueryInformationJobObject.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p]
    _noyau.CloseHandle.argtypes = [wintypes.HANDLE]


class Groupe:
    """Suit un processus et ses descendants, sans jamais les arreter."""

    def __init__(self, processus: subprocess.Popen):
        self.processus = processus
        self.objet = None
        if os.name == "nt":
            objet = _noyau.CreateJobObjectW(None, None)
            if objet and _noyau.AssignProcessToJobObject(objet, int(processus._handle)):
                self.objet = objet
            elif objet:
                _noyau.CloseHandle(objet)

    def actif(self) -> bool:
        principal = self.processus.poll() is None
        if self.objet is None:
            return principal
        compteurs = _Compteurs()
        if not _noyau.QueryInformationJobObject(self.objet, 1, ctypes.byref(compteurs), ctypes.sizeof(compteurs), None):
            return principal
        return principal or compteurs.ActiveProcesses > 0
