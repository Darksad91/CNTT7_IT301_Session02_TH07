"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import re
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = code_text.strip().upper()
    amount_text = amount_text.strip()
    if re.fullmatch(r"VP[0-9]{4,}", code) is None:
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    if any(code == tx[0] for tx in book):
        raise ValueError(f"Mã {code} đã có trong sổ")
    if not amount_text.isdigit() or int(amount_text) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    tx = [code, int(amount_text)]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    total = sum(tx[1] for tx in book)
    return len(book), total


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_in_system = []
    only_in_bank = []
    different_amounts = []

    # 1. Tìm mã chỉ có ở hệ thống
    for tx in system:
        found = False
        for tx2 in bank:
            if tx[0] == tx2[0]:
                found = True
                break
        if not found:
            only_in_system.append(tx[0])

    # 2. Tìm mã chỉ có ở ngân hàng
    for tx2 in bank:
        found = False
        for tx in system:
            if tx2[0] == tx[0]:
                found = True
                break
        if not found:
            only_in_bank.append(tx2[0])

    # 3. Tìm giao dịch khớp mã nhưng lệch tiền
    for tx in system:
        for tx2 in bank:
            if tx[0] == tx2[0] and tx[1] != tx2[1]:
                different_amounts.append((tx[0], tx[1], tx2[1]))

    only_in_system.sort()
    only_in_bank.sort()
    different_amounts.sort(key=lambda x: x[0])
    return only_in_system, only_in_bank, different_amounts

def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    # Từ điển cho phép tra số tiền theo mã giao dịch nhanh chóng.
    system_by_code = {tx[0]: tx[1] for tx in system}
    bank_by_code = {tx[0]: tx[1] for tx in bank}

    only_in_system = []
    only_in_bank = []
    different_amounts = []

    for code, system_amount in system_by_code.items():
        if code not in bank_by_code:
            only_in_system.append(code)
        elif system_amount != bank_by_code[code]:
            different_amounts.append(
                (code, system_amount, bank_by_code[code])
            )

    for code in bank_by_code:
        if code not in system_by_code:
            only_in_bank.append(code)

    only_in_system.sort()
    only_in_bank.sort()
    different_amounts.sort(key=lambda item: item[0])
    return only_in_system, only_in_bank, different_amounts


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for size in sizes:
        system, bank = make_big_books(size)
        v1_ms = timeit.timeit(
            lambda: reconcile_v1(system, bank),
            number=number,
        ) * 1000 / number
        v2_ms = timeit.timeit(
            lambda: reconcile_v2(system, bank),
            number=number,
        ) * 1000 / number
        rows.append((size, v1_ms, v2_ms))
    return rows
