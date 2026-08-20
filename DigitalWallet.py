import datetime

class DigitalWallet:
    def __init__(self, owner, balance=0.0, daily_limit=5000.0):
        self.owner = owner
        self.balance = balance
        self.daily_limit = daily_limit
        self.transactions = []  # List of dicts: {'type', 'amount', 'timestamp', 'flagged'}
        self.failed_pin_attempts = 0

    def get_balance(self):
        # Balance verification
        return self.balance

    def get_recent_transactions_count(self, minutes=10):
        now = datetime.datetime.now()
        ten_mins_ago = now - datetime.timedelta(minutes=minutes)
        return sum(1 for tx in self.transactions if tx['timestamp'] > ten_mins_ago)

    def get_daily_total(self):
        now = datetime.datetime.now()
        today_start = datetime.datetime(now.year, now.month, now.day)
        return sum(tx['amount'] for tx in self.transactions if tx['timestamp'] >= today_start and tx['type'] in ['Withdrawal', 'Transfer'])

    def record_transaction(self, tx_type, amount):
        # Fraud Detection Mechanisms
        flagged = False
        reasons = []

        # 1. More than 5 transactions in 10 minutes
        if self.get_recent_transactions_count(10) >= 5:
            flagged = True
            reasons.append("High transaction frequency (>5 in 10 mins)")

        # 2. Large transaction or unusual transaction amount
        if amount > 10000.0:
            flagged = True
            reasons.append("Large/Unusual transaction amount")

        # 3. Multiple failed PIN attempts carried forward flag logic
        if self.failed_pin_attempts >= 3:
            flagged = True
            reasons.append("Multiple failed PIN attempts detected")

        # Negative amount detection (Security safeguard)
        if amount <= 0:
            flagged = True
            reasons.append("Invalid negative or zero amount")

        tx_record = {
            'type': tx_type,
            'amount': amount,
            'timestamp': datetime.datetime.now(),
            'flagged': flagged,
            'reasons': reasons
        }
        self.transactions.append(tx_record)
        return tx_record

    def create_account(self):
        return f"Account created for {self.owner} with initial balance {self.balance}"

    def deposit(self, amount):
        tx = self.record_transaction('Deposit', amount)
        if tx['flagged']:
            return "Transaction Flagged: Suspicious activity detected."
        self.balance += amount
        return f"Deposited {amount}. New Balance: {self.balance}"

    def withdraw(self, amount):
        # Check daily transaction limit
        if self.get_daily_total() + amount > self.daily_limit:
            return "Transaction Denied: Daily transaction limit exceeded."
            
        if amount > self.balance:
            return "Transaction Denied: Insufficient balance."

        tx = self.record_transaction('Withdrawal', amount)
        if tx['flagged']:
            return "Transaction Flagged: Suspicious activity detected."
            
        self.balance -= amount
        return f"Withdrew {amount}. New Balance: {self.balance}"

    def transfer(self, target_wallet, amount):
        if self.get_daily_total() + amount > self.daily_limit:
            return "Transaction Denied: Daily transaction limit exceeded."

        if amount > self.balance:
            return "Transaction Denied: Insufficient balance."

        tx = self.record_transaction('Transfer', amount)
        if tx['flagged']:
            return "Transaction Flagged: Suspicious activity detected."

        self.balance -= amount
        target_wallet.balance += amount
        return f"Transferred {amount} to {target_wallet.owner}."

    def register_failed_pin(self):
        self.failed_pin_attempts += 1
        if self.failed_pin_attempts >= 3:
            return "Account Flagged: Multiple failed PIN attempts."
        return f"Failed PIN attempt recorded ({self.failed_pin_attempts}/3)"

    def view_history(self):
        # Transaction history view
        return self.transactions
