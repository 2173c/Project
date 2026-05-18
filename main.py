import sys
import os

# Fix Unicode encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from agents.router_agent import route
from multilingual.translator import to_english, from_english
from security.auth_service import verify_password, register_user
from services.account_service import create_account, get_account_details, get_account
from services.transaction_service import set_current_user, get_balance, get_account_details_formatted, get_receiver_account_details
from services.notification_service import send_balance_email, send_balance_sms


def is_exit_command(text):
    return text.strip().lower() == "exit"


# ---------------- AUTH MENU ----------------
def auth_menu():
    """Show login or registration menu"""
    print("\n🔐 Banking Chatbot")
    print("1. Login to existing account")
    print("2. Create new account")
    print("Type 'exit' to quit")
    
    choice = input("Enter choice (1 or 2): ").strip().lower()
    
    if choice == "1":
        return login()
    elif choice == "2":
        return create_new_account()
    elif is_exit_command(choice):
        print("👋 Exiting chatbot...")
        return None
    else:
        print("❌ Invalid choice. Please try again.")
        return auth_menu()

def login():
    """Login to existing account"""
    print("\n🔐 Banking Chatbot Security Login")
    
    for _ in range(3):
        username = input("Enter username: ").strip()
        pwd = input("Enter password: ").strip()
        
        if verify_password(username, pwd):
            print("✅ Access Granted\n")
            set_current_user(username)
            return username
        
        print("❌ Wrong username or password")
    
    print("🚫 Too many attempts. Exiting...")
    return None

def create_new_account():
    """Create a new bank account"""
    print("\n📋 Create New Account")
    
    username = input("Enter username : ").strip()
    if is_exit_command(username):
        print("👋 Exiting account creation...")
        return None
    if not username:
        print("❌ Username cannot be empty")
        return create_new_account()
    
    email = input("Enter email : ").strip()
    if is_exit_command(email):
        print("👋 Exiting account creation...")
        return None
    if not email or "@" not in email:
        print("❌ Please enter a valid email")
        return create_new_account()
    
    phone = input("Enter 10-digit phone number : ").strip()
    if is_exit_command(phone):
        print("👋 Exiting account creation...")
        return None
    if not phone.isdigit() or len(phone) != 10:
        print("❌ Please enter a valid 10-digit phone number")
        return create_new_account()
    
    password = input("Enter password (minimum 6 characters ): ").strip()
    if is_exit_command(password):
        print("👋 Exiting account creation...")
        return None
    if len(password) < 6:
        print("❌ Password must be at least 6 characters")
        return create_new_account()
    
    # Register user credentials
    success, message = register_user(username, password)
    if not success:
        print(f"❌ {message}")
        return create_new_account()
    
    # Create bank account
    account_result = create_account(username, email, phone_number=phone)
    if account_result["success"]:
        print(f"✅ {account_result['message']}")
        print(f"📋 Your Account Number: {account_result['account_number']}")
        print(f"💾 Initial Balance: ₹10000\n")
        set_current_user(username)
        return username
    else:
        print(f"❌ {account_result['message']}")
        return create_new_account()


# ---------------- LANGUAGE SELECT ----------------
def choose_language():
    print("\n🌍 Select your language:")
    print("1. English (en)")
    print("2. Hindi (hi)")
    print("3. Kannada (kn)")
    print("4. Tamil (ta)")
    print("5. Telugu (te)")
    print("6. Malayalam (ml)")

    choice = input("Enter choice (1-6): ").strip()

    mapping = {
        "1": "en",
        "2": "hi",
        "3": "kn",
        "4": "ta",
        "5": "te",
        "6": "ml"
    }

    return mapping.get(choice, "en")


# ---------------- MAIN ----------------
def main():
    print("🏦 Banking Chatbot Started")

    # 🔐 Authentication
    username = auth_menu()
    if not username:
        return

    # 🌍 Initial language selection
    lang = choose_language()
    print(f"✅ Language set to: {lang}\n")

    print("💡 Type 'help' or 'menu' anytime to see available commands")
    print("💡 Type 'lang' or 'change language' to switch languages\n")

    while True:
        mode = input("Voice(v) or Text(t): ").strip().lower()

        # ---------------- TEXT MODE ----------------
        if mode == "t":
            query = input("You: ").strip().lower()

            # 🔁 HELP MENU
            if query in ["help", "menu", "commands", "options", "?"]:
                print("\n📋 Available Commands:")
                print("• 'lang' or 'change language' - Change language")
                print("• 'balance' - Check your balance (SMS & Email sent)")
                print("• 'account' or 'account details' - View your account information")
                print("• 'transaction history' - View complete transaction history")
                print("• 'deposit' - Deposit money to your account")
                print("• 'receiver account' or 'check receiver' - Check receiver account details")
                print("• 'withdraw' - Withdraw money (OTP + SMS & Email receipt)")
                print("• 'transfer' - Transfer money (SMS & Email to both parties)")
                print("• 'help' or 'menu' - Show this help")
                print("• 'exit' - Exit the chatbot")
                print("• Or ask any banking question! The chatbot uses an LLM for natural answers.\n")
                continue

            # 🔁 ACCOUNT DETAILS
            if query in ["account", "account details", "account information", "account info", "my account"]:
                account_info = get_account_details_formatted()
                translated = from_english(account_info, lang)
                print("Bot:", translated)
                continue

            # 🔁 RECEIVER ACCOUNT DETAILS
            if query in ["receiver account", "receiver details", "check receiver", "verify receiver", "receiver info"]:
                receiver = input("Enter receiver username: ")
                receiver_info = get_receiver_account_details(receiver)
                translated = from_english(receiver_info, lang)
                print("Bot:", translated)
                continue

            # 🔁 TRANSACTION HISTORY
            if query in ["transaction history", "complete history", "all transactions", "my transactions", "account transactions", "transaction details"]:
                from services.transaction_service import get_current_user, get_transaction_history
                current_username = get_current_user()
                if current_username:
                    history = get_transaction_history(current_username)
                    # Preserve table formatting by printing history as-is
                    print("Bot:", history)
                    continue
                else:
                    print("Bot: ❌ No user logged in")
                    continue

            # 🔁 DEPOSIT
            if query in ["deposit", "credit", "add money"]:
                amount = int(input("Enter amount to deposit: ₹"))
                from services.transaction_service import deposit
                result = deposit(amount)
                translated = from_english(result, lang)
                print("Bot:", translated)
                continue

            # 🔁 CHECK BALANCE (with SMS & Email)
            if query in ["balance", "check balance", "my balance", "current balance"]:
                from services.transaction_service import get_current_user
                current_username = get_current_user()
                if current_username:
                    account = get_account(current_username)
                    if account:
                        balance = account['balance']
                        email = account.get('email', '')
                        phone = account.get('phone_number', '')
                        
                        # Send balance via email and SMS
                        if email:
                            send_balance_email(email, current_username, balance, account['account_number'])
                        if phone:
                            send_balance_sms(phone, balance)
                        
                        balance_info = f"💰 Your current balance is ₹{balance}"
                        translated = from_english(balance_info, lang)
                        print("Bot:", translated)
                        print("📧 Balance details sent to your registered email and SMS")
                        continue
                
                print("Bot: ❌ Unable to fetch balance")
                continue

            # 🔁 CHANGE LANGUAGE
            if query in ["lang", "change language", "language"]:
                print("\n🌍 Change Language:")
                lang = choose_language()
                print(f"✅ Language changed to: {lang}\n")
                continue

            # ❌ EXIT
            if query == "exit":
                print("👋 Exiting chatbot...")
                break

            if not query:
                print("⚠️ Empty input")
                continue

            # 🔁 translate
            query_en = to_english(query, lang)
            print(f"🌐 {lang} → {query_en}")

            # 🤖 route
            response_en = route(query_en)

            # 🔁 translate back
            final = from_english(response_en, lang)

            print("Bot:", final)

        # ---------------- VOICE MODE ----------------
        elif mode == "v":
            print("🎤 Voice mode temporarily disabled (Python 3.13 compatibility issue)")
            print("⚠️ Please use text mode ('t') instead")
            print("💡 Available commands: 'help', 'lang', 'exit'")
            continue

        # ---------------- INVALID ----------------
        else:
            print("❌ Invalid option. Use 'v', 't', or 'exit'")


# ---------------- RUN ----------------
if __name__ == "__main__":
    main()