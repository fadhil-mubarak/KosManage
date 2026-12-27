
class KosManageError(Exception):
    """Exception dasar untuk kesalahan pada sistem KosManage."""
    pass


class InvalidRoomError(KosManageError):
    """Terjadi ketika data kamar tidak valid."""
    pass


class InvalidStockError(KosManageError):
    """Terjadi ketika jumlah stok atau kapasitas tidak valid."""
    pass
