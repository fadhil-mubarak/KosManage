
from collections import namedtuple, Counter, defaultdict
from abc import ABC, abstractmethod


# =====================================
# 1. IMMUTABLE DATA STRUCTURE
# =====================================

LogEntry = namedtuple(
    "LogEntry",
    ["ip_address", "endpoint", "status_code"]
)


# =====================================
# 2. INTERFACE LOG TRACKER
# =====================================

class ILogTracker(ABC):

    @abstractmethod
    def record_log(self, entry: LogEntry):
        pass

    @abstractmethod
    def get_frequency_by_status(self):
        pass


# =====================================
# 3. IMPLEMENTASI MEMORY LOG TRACKER
# =====================================

class MemoryLogTracker(ILogTracker):

    def __init__(self):
        # Menghitung jumlah setiap status code
        self.status_counter = Counter()

        # Menyimpan endpoint berdasarkan status code
        self.endpoint_by_status = defaultdict(list)

        # Menyimpan alamat IP unik
        self.unique_ips = set()

        # Menyimpan seluruh riwayat log
        self.logs = []

    def record_log(self, entry: LogEntry):
        if not isinstance(entry, LogEntry):
            raise TypeError("Data harus berupa LogEntry")

        if not isinstance(entry.status_code, int):
            raise TypeError("Status code harus berupa integer")

        self.status_counter[entry.status_code] += 1
        self.endpoint_by_status[entry.status_code].append(
            entry.endpoint
        )
        self.unique_ips.add(entry.ip_address)
        self.logs.append(entry)

    def get_frequency_by_status(self):
        return dict(self.status_counter)

    # =================================
    # 4. TOTAL REQUEST
    # =================================

    def get_total_requests(self):
        return len(self.logs)

    # =================================
    # 5. DAFTAR ENDPOINT PER STATUS
    # =================================

    def get_endpoints_by_status(self):
        return dict(self.endpoint_by_status)

    # =================================
    # 6. JUMLAH IP UNIK
    # =================================

    def get_unique_ip_count(self):
        return len(self.unique_ips)

    # =================================
    # 7. LAPORAN AUDIT LOG
    # =================================

    def get_report(self):
        return {
            "total_requests": self.get_total_requests(),
            "frequency_by_status": self.get_frequency_by_status(),
            "endpoints_by_status": self.get_endpoints_by_status(),
            "unique_ip_count": self.get_unique_ip_count(),
            "unique_ips": sorted(self.unique_ips)
        }


# =====================================
# 8. INSTANCE TRACKER
# =====================================

audit_tracker = MemoryLogTracker()


# =====================================
# 9. PENGUJIAN MANDIRI
# =====================================

if __name__ == "__main__":

    data_pengujian = [
        LogEntry("192.168.1.10", "/dashboard", 200),
        LogEntry("192.168.1.11", "/kamar", 200),
        LogEntry("192.168.1.10", "/keluhan", 200),
        LogEntry("192.168.1.12", "/data-tidak-ada", 404),
        LogEntry("192.168.1.13", "/error", 500),
        LogEntry("192.168.1.11", "/pembayaran", 200)
    ]

    for data in data_pengujian:
        audit_tracker.record_log(data)

    print("=" * 50)
    print("PENGUJIAN AUDIT LOG KOSMANAGE")
    print("=" * 50)

    laporan = audit_tracker.get_report()

    print("Total Request:", laporan["total_requests"])

    print("\nFrekuensi Status Code:")
    for status, jumlah in laporan["frequency_by_status"].items():
        print(f"HTTP {status}: {jumlah} request")

    print("\nEndpoint Berdasarkan Status Code:")
    for status, endpoints in laporan["endpoints_by_status"].items():
        print(f"HTTP {status}:")
        for endpoint in endpoints:
            print(f"  - {endpoint}")

    print("\nJumlah IP Unik:", laporan["unique_ip_count"])
    print("Daftar IP Unik:", laporan["unique_ips"])

    print("=" * 50)
