import abc


class VNPayGateway:

    def execute_pay(self, account, amount):
        print(
            f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}..."
        )
        if account.withdraw(amount):
            return True
        return False


class ViettelMoneyGateway:

    def execute_pay(self, account, amount):
        print(
            f"[Hệ thống Viettel Money]: Đang xử lý giao dịch cho số tài khoản {account.account_number}..."
        )
        if account.withdraw(amount):
            return True
        return False


class BaseAccount(abc.ABC):
    bank_name = "Vietcombank"

    def __init__(
        self,
        account_number: str,
        account_holder: str,
        initial_balance: float = 0.0,
    ):
        if not self.validate_account_number(account_number):
            raise ValueError(
                "Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số."
            )

        self.account_number = account_number
        self.account_holder = account_holder
        self.__balance = float(initial_balance)

    @property
    def account_holder(self):
        return self._account_holder

    @account_holder.setter
    def account_holder(self, value: str):
        self._account_holder = " ".join(value.strip().split()).upper()

    @property
    def balance(self) -> float:
        return self.__balance

    def _update_balance(self, amount: float):
        self.__balance += amount

    @abc.abstractmethod
    def deposit(self, amount: float) -> bool:
        pass

    @abc.abstractmethod
    def withdraw(self, amount: float) -> bool:
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return (
            isinstance(account_number, str)
            and account_number.isdigit()
            and len(account_number) == 10
        )

    @classmethod
    def update_bank_name(cls, new_name: str):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):

    def __init__(
        self,
        account_number: str,
        account_holder: str,
        interest_rate: float,
        initial_balance: float = 0.0,
    ):
        super().__init__(account_number, account_holder, initial_balance)
        self.interest_rate = float(interest_rate)

    def deposit(self, amount: float) -> bool:
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0.")
            return False
        self._update_balance(amount)
        return True

    def withdraw(self, amount: float) -> bool:
        if amount <= 0:
            print("Số tiền rút phải lớn hơn 0.")
            return False

        penalty = amount * 0.02
        total_deduction = amount + penalty

        if self.balance >= total_deduction:
            self._update_balance(-total_deduction)
            print(f"Rút tiền thành công!")
            print(f"Số tiền rút: {amount:,.0f} VND")
            print(f"Phí phạt rút trước hạn (2%): {penalty:,.0f} VND")
            print(f"Số dư còn lại: {self.balance:,.0f} VND")
            return True
        else:
            print(
                f"Giao dịch thất bại! Không đủ số dư để thanh toán tiền rút và phí phạt ({total_deduction:,.0f} VND)."
            )
            return False

    def apply_interest(self):
        interest_earned = self.balance * self.interest_rate
        print(f"--- TÍNH LÃI ĐỊNH KỲ ---")
        print(f"Số dư trước tính lãi: {self.balance:,.0f} VND")
        print(f"Lãi suất năm: {self.interest_rate * 100:.1f}%")
        self._update_balance(interest_earned)
        print(f"Tiền lãi nhận được: +{interest_earned:,.0f} VND")
        print(f"Số dư mới sau khi cộng lãi: {self.balance:,.0f} VND")


class CreditAccount(BaseAccount):

    def __init__(
        self,
        account_number: str,
        account_holder: str,
        credit_limit: float,
        initial_balance: float = 0.0,
    ):
        super().__init__(account_number, account_holder, initial_balance)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount: float) -> bool:
        if_amount = amount <= 0
        if if_amount:
            print("Số tiền nạp phải lớn hơn 0.")
            return False
        self._update_balance(amount)
        return True

    def withdraw(self, amount: float) -> bool:
        if amount <= 0:
            print("Số tiền chi tiêu phải lớn hơn 0.")
            return False

        if self.balance - amount >= -self.credit_limit:
            self._update_balance(-amount)
            if self.balance < 0:
                print(f"Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
            else:
                print(f"Rút tiền thành công!")
            print(f"Số tiền rút: {amount:,.0f} VND")
            print(f"Số dư hiện tại: {self.balance:,.0f} VND")
            return True
        else:
            print(
                f"Giao dịch bị từ chối: Vượt quá hạn mức thấu chi cho phép! (Hạn mức tối đa: {self.credit_limit:,.0f} VND)"
            )
            return False


class DigitalPremiumMixin:

    def cashback_reward(self, amount: float) -> float:
        if amount > 5000000:
            cashback = amount * 0.01
            return cashback
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):

    def __init__(
        self,
        account_number: str,
        account_holder: str,
        interest_rate: float,
        initial_balance: float = 0.0,
    ):
        super().__init__(account_number, account_holder, interest_rate, initial_balance)

    def deposit(self, amount: float) -> bool:
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0.")
            return False

        self._update_balance(amount)

        bonus = self.cashback_reward(amount)
        if bonus > 0:
            self._update_balance(bonus)
            print(
                f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({bonus:,.0f} VND) vào tài khoản!"
            )

        return True


def process_payment(payment_gateway, account, amount):
    if not hasattr(payment_gateway, "execute_pay") or not callable(
        getattr(payment_gateway, "execute_pay", None)
    ):
        print(
            "Lỗi hệ thống: Cổng thanh toán không hợp lệ hoặc chưa được tích hợp (Thiếu phương thức execute_pay)!"
        )
        return False

    print("Xác thực thanh toán bằng Duck Typing thành công!")
    if payment_gateway.execute_pay(account, amount):
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
        print(f"Số dư mới: {account.balance:,.0f} VND.")
        return True
    else:
        print("Thanh toán thất bại do tài khoản xử lý lỗi.")
        return False


def display_menu():
    print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    print("1. Mở tài khoản mới (Chọn loại tài khoản)")
    print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
    print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
    print("4. Tích lũy / Áp dụng lãi suất định kỳ")
    print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
    print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
    print("7. Thoát chương trình")
    print("==============================================")


def main():
    accounts = []
    current_account = None

    try:
        seed_acc = SavingsAccount("0987654321", "TRAN THI BINH", 0.05, 15000000)
        accounts.append(seed_acc)
    except Exception:
        pass

    while True:
        display_menu()
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            type_choice = input("Chọn loại tài khoản (1-3): ").strip()

            acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()

            if not BaseAccount.validate_account_number(acc_num):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue

            name = input("Nhập tên chủ tài khoản: ")

            try:
                if type_choice == "1":
                    rate = float(
                        input("Nhập lãi suất năm (ví dụ 0.05): ").strip()
                    )
                    init_bal = float(
                        input("Nhập số dư ban đầu khởi tạo: ").strip()
                    )
                    current_account = SavingsAccount(
                        acc_num, name, rate, init_bal
                    )
                    print(
                        f"\nMở tài khoản Tiết kiệm thành công!\nChủ tài khoản: {current_account.account_holder}"
                    )

                elif type_choice == "2":
                    limit = float(
                        input("Nhập hạn mức tín dụng (ví dụ 20000000): ").strip()
                    )
                    current_account = CreditAccount(acc_num, name, limit, 0.0)
                    print(
                        f"\nMở tài khoản Tín dụng thành công!\nChủ tài khoản: {current_account.account_holder}"
                    )

                elif type_choice == "3":
                    rate = float(
                        input("Nhập lãi suất năm (ví dụ 0.06): ").strip()
                    )
                    init_bal = float(
                        input("Nhập số dư ban đầu khởi tạo: ").strip()
                    )
                    current_account = HybridAccount(
                        acc_num, name, rate, init_bal
                    )
                    print(
                        f"\nMở tài khoản Đa năng Hybrid thành công!\nChủ tài khoản: {current_account.account_holder}"
                    )
                else:
                    print("Lựa chọn loại tài khoản sai!")
                    continue

                accounts.append(current_account)

            except ValueError as e:
                print(f"Lỗi nhập dữ liệu: {e}")

        elif choice == "2":
            if not current_account:
                print(
                    "Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước."
                )
                continue

            print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {type(current_account).__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.account_holder}")
            print(f"Số dư: {current_account.balance:,.0f} VND")

            if hasattr(current_account, "interest_rate"):
                print(f"Lãi suất: {current_account.interest_rate * 100:.1f}% / năm")
            if hasattr(current_account, "credit_limit"):
                print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")

            print("\n--- KIỂM TRA THỨ TỰ KẾ THỪA (MRO) ---")
            mro_list = [cls.__name__ for cls in type(current_account).__mro__]
            print(" -> ".join(mro_list))

        elif choice == "3":
            if not current_account:
                print("Vui lòng mở hoặc chọn tài khoản trước khi thực hiện giao dịch.")
                continue

            print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            tx_choice = input("Chọn giao dịch (1-2): ").strip()

            try:
                amount = float(input("Nhập số tiền giao dịch: ").strip())
                if tx_choice == "1":
                    if current_account.deposit(amount):
                        print(
                            f"Nạp tiền thành công! Số dư mới: {current_account.balance:,.0f} VND"
                        )
                elif tx_choice == "2":
                    current_account.withdraw(amount)
                else:
                    print("Lựa chọn không hợp lệ.")
            except ValueError:
                print("Vui lòng nhập số tiền hợp lệ.")

        elif choice == "4":
            if not current_account:
                print("Vui lòng mở tài khoản trước.")
                continue

            if hasattr(current_account, "apply_interest"):
                current_account.apply_interest()
            else:
                print(
                    f"Tính năng không hỗ trợ: Loại tài khoản {type(current_account).__name__} không được hưởng lãi suất định kỳ."
                )

        elif choice == "5":
            if not current_account:
                print("Vui lòng mở tài khoản hiện tại (A) trước.")
                continue

            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(
                f"Tài khoản hiện tại (A): {current_account.account_holder} (Số dư: {current_account.balance:,.0f} VND)"
            )

            print("\nDanh sách tài khoản khả dụng trong hệ thống:")
            for idx, acc in enumerate(accounts):
                print(
                    f"[{idx}] Số TK: {acc.account_number} | Chủ TK: {acc.account_holder} | Số dư: {acc.balance:,.0f} VND"
                )

            try:
                target_idx = int(input("Chọn chỉ số tài khoản đối ứng (B): ").strip())
                if target_idx < 0 or target_idx >= len(accounts):
                    print("Chỉ số nằm ngoài danh sách.")
                    continue

                account_b = accounts[target_idx]

                is_less = current_account < account_b
                if is_less:
                    print(
                        f"[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B."
                    )
                else:
                    print(
                        f"[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN HOẶC BẰNG số dư tài khoản B."
                    )

                total_combined = current_account + account_b
                print(
                    f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_combined:,.0f} VND."
                )

                print("\n[Kiểm tra Bẫy dữ liệu 3]: Thử cộng tài khoản với chuỗi văn bản...")
                bad_add = current_account + "Chuỗi văn bản sai kiểu dữ liệu"
            except TypeError:
                print(
                    ">> Hệ thống đã bắt ngoại lệ TypeError thành công: Không thể cộng gộp tài khoản với một kiểu dữ liệu khác hệ thống BaseAccount."
                )
            except ValueError:
                print("Chỉ số nhập vào không hợp lệ.")

        elif choice == "6":
            if not current_account:
                print("Vui lòng khởi tạo tài khoản trước.")
                continue

            print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")
            print("3. Kiểm thử Cổng lỗi (Không có hàm execute_pay)")

            gt_choice = input("Chọn cổng thanh toán (1-3): ").strip()
            try:
                bill_amount = float(input("Nhập số tiền hóa đơn: ").strip())

                if gt_choice == "1":
                    gateway = VNPayGateway()
                elif gt_choice == "2":
                    gateway = ViettelMoneyGateway()
                elif gt_choice == "3":

                    class BrokenGateway:
                        pass

                    gateway = BrokenGateway()
                else:
                    print("Lựa chọn cổng sai.")
                    continue

                process_payment(gateway, current_account, bill_amount)

            except ValueError:
                print("Dữ liệu nhập vào phải là số thực.")

        elif choice == "7":
            print(
                "\nCảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!"
            )
            break

        else:
            print("Chức năng không hợp lệ, vui lòng chọn lại từ 1 đến 7.")


if __name__ == "__main__":
    print("[Kiểm tra Bẫy dữ liệu 1]: Khởi tạo lớp trừu tượng trực tiếp...")
    try:
        abstract_instance = BaseAccount("0123456789", "User loi")
    except TypeError as e:
        print(f">> Hệ thống bảo vệ nghiêm ngặt thành công! Lỗi ném ra: {e}")

    main()