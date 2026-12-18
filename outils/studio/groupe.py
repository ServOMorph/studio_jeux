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
    _noyau.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]

    class _Limites(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", wintypes.LARGE_INTEGER), ("PerJobUserTimeLimit", wintypes.LARGE_INTEGER),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD)]

    class _LimitesEtendues(ctypes.Structure):
        _fields_ = [("Base", _Limites), ("Io", ctypes.c_ulonglong * 6), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]

    ARRET_A_LA_FERMETURE = 0x2000


class Groupe:
    """Suit un processus et ses descendants. Avec tuer, Windows les arrete quand le studio se ferme."""

    def __init__(self, processus: subprocess.Popen, tuer: bool = False):
        self.processus = processus
        self.objet = None
        if os.name == "nt":
            objet = _noyau.CreateJobObjectW(None, None)
            if objet and _noyau.AssignProcessToJobObject(objet, int(processus._handle)):
                self.objet = objet
                if tuer:
                    limites = _LimitesEtendues()
                    limites.Base.LimitFlags = ARRET_A_LA_FERMETURE
                    _noyau.SetInformationJobObject(objet, 9, ctypes.byref(limites), ctypes.sizeof(limites))
            elif objet:
                _noyau.CloseHandle(objet)

    def fermer(self) -> None:
        if self.objet is not None:
            _noyau.CloseHandle(self.objet)
            self.objet = None

    def pids(self) -> list[int]:
        """Identifiants des processus vivants du groupe."""
        if self.objet is None:
            return [self.processus.pid] if self.processus.poll() is None else []

        class Liste(ctypes.Structure):
            _fields_ = [("assignes", wintypes.DWORD), ("presents", wintypes.DWORD), ("pids", ctypes.c_size_t * 512)]

        liste = Liste()
        if not _noyau.QueryInformationJobObject(self.objet, 3, ctypes.byref(liste), ctypes.sizeof(liste), None):
            return [self.processus.pid] if self.processus.poll() is None else []
        return list(liste.pids[:liste.presents])

    def actif(self) -> bool:
        principal = self.processus.poll() is None
        if self.objet is None:
            return principal
        compteurs = _Compteurs()
        if not _noyau.QueryInformationJobObject(self.objet, 1, ctypes.byref(compteurs), ctypes.sizeof(compteurs), None):
            return principal
        return principal or compteurs.ActiveProcesses > 0
