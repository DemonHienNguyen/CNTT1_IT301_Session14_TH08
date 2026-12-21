"""Sổ tồn kho theo mã SKU của Coolmate, hai giải pháp cùng giao diện."""
import timeit
import re


class StockV1:
    """Giải pháp 1. Lỗi: "Không có mã <SKU>", "Không đủ hàng <SKU> (còn <k>)"."""

    def __init__(self):
        self._rows = []                        # list các cặp [sku, số lượng]

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới."""
        # raise NotImplementedError
        sku = sku.upper()
        for row in self._rows:
            if row[0].upper() == sku:
                row[1] += qty
                return row[1]
        self._rows.append([sku, qty])
        return qty

    def _find_row(self, sku):
        sku = sku.upper()
        for row in self._rows:
            if row[0].upper() == sku:
                return row
        raise ValueError(f"Không có mã {sku}")
    
    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại."""
        # raise NotImplementedError
        sku = sku.upper()
        row = self._find_row(sku)
        if row[1] < qty:
            raise ValueError(f"Không đủ hàng {sku} (còn {row[1]})")
        row[1] -= qty
        return row[1]
    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi."""
        # raise NotImplementedError
        sku = sku.upper()
        return self._find_row(sku)[1]

    def size(self):
        """Số mã SKU khác nhau."""
        # raise NotImplementedError
        return len(self._rows)

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        # raise NotImplementedError
        return [(sku, qty) for sku, qty in self._rows]


class StockV2:
    """Giải pháp 2: bảng băm chaining tự cài (không dùng dict, set), giữ hệ số tải không quá 0,75."""

    def __init__(self):
        self._capacity = 8
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

    def _index(self, key):
        index = 0
        for ch in key:
            index = index * 31 +  ord(ch)
        return index % self._capacity
    
    def _resize(self):
        old_buckets  = self._buckets
        self._capacity = self._capacity * 2
        self._buckets = [[] for _ in range (self._capacity)]
        for bucket in old_buckets:
            for pair in bucket:
                self._buckets[self._index(pair[0])].append(pair)
    
    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới."""
        # raise NotImplementedError
        sku = sku.upper()
        bucket = self._buckets[self._index(sku)]
        for skus in bucket:
            if skus[0] == sku:
                skus[1] += qty 
                return skus[1]
        if (self._size + 1) / self._capacity > 0.75:
            self._resize()
            bucket = self._buckets[self._index(sku)]
        bucket.append([sku, qty])
        self._size +=1 
        return qty
        

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại."""
        # raise NotImplementedError
        sku = sku.upper()
        bucket = self._buckets[self._index(sku)]
        for skus in bucket:
            if skus[0] == sku:
                if skus[1] < qty:
                    raise ValueError(f"Không đủ hàng {sku} (còn {skus[1]})")
                skus[1] -= qty 
                return skus[1]
        raise ValueError(f"Không có mã {sku}")

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi."""
        # raise NotImplementedError
        sku = sku.upper()
        bucket = self._buckets[self._index(sku)]
        for skus in bucket:
            if skus[0] == sku:
                return skus[1]
        raise ValueError(f"Không có mã {sku}")

    def size(self):
        """Số mã SKU khác nhau."""
        # raise NotImplementedError
        return self._size

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        # raise NotImplementedError
        result = []
        for item in self._buckets:
            result += [(sk[0], sk[1]) for sk in item]
        return result


class Store:
    """Có sẵn. Kho: sổ tồn đang dùng."""

    def __init__(self, stock):
        self.stock = stock


def make_store(cls=StockV1):
    """Có sẵn. Kho mẫu: 6 mã."""
    stock = cls()
    for sku, qty in (("AT-BASIC-M", 120), ("AT-BASIC-L", 80), ("QJ-SHORT-M", 45), ("TAT-COTTON", 300), ("AK-GIO-XL", 12), ("QL-JOG-L", 0)):
        stock.add(sku, qty)
    return Store(stock)


def parse(text: str):
    """(SKU in hoa, số lượng) từ "SKU xSỐ"; SKU 3 đến 15 ký tự chữ, số, gạch ngang; số lượng 1 đến 10000."""
    stripped = text.strip()
    match = re.fullmatch(r"([A-Za-z0-9-]+)\s*x\s*(\d+)", stripped, re.IGNORECASE)
    if match is None:
        raise ValueError(f"Dòng hàng sai dạng: {stripped}")

    sku, qty_text = match.groups()
    qty = int(qty_text)
    if not 3 <= len(sku) <= 15 or not 1 <= qty <= 10000:
        raise ValueError(f"Dòng hàng sai dạng: {stripped}")
    return sku.upper(), qty


def switch(store, cls):
    """Đổi giải pháp, giữ nguyên mọi mã và tồn."""
    new_stock = cls()
    for sku, qty in store.stock.pairs():
        new_stock.add(sku, qty)
    store.stock = new_stock


def workload(cls, n):
    """Có sẵn. Nhập n mã, rồi n lần xuất kho và n lần tra."""
    s = cls()
    for i in range(n):
        s.add("SKU%06d" % i, 5)
    for i in range(n):
        s.take("SKU%06d" % ((i * 7919) % n), 1)
        s.qty("SKU%06d" % ((i * 104729) % n))


def benchmark(sizes):
    """Mỗi n: (n, ms giải pháp 1, ms giải pháp 2) của workload."""
    rows = []
    for n in sizes:
        list_ms = timeit.timeit(lambda: workload(StockV1, n), number=1) * 1000
        set_ms = timeit.timeit(lambda: workload(StockV2, n), number=1) * 1000
        rows.append((n, round(list_ms, 2), round(set_ms, 2)))
    return rows
