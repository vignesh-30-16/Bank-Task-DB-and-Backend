import re

# from pymongo import MongoClient
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["DCKAP_Bank"]
users_collection = db["users"]


# Bank class
class Bank:

    # create a users function
    def create_account(self):

        # users imputs
        patternForEmail = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        patternForPassword = r"^(?=.*[0-9])(?=.*[!@#$%^&*])(?=.{8,})"
        name = input("Enter your name: ")
        password = input("Enter your Password: ")
        email = input("Enter your Email: ")

        if (
            re.match(patternForEmail, email)
            and re.match(patternForPassword, password)
            and name.isalpha()
        ):
            user = {
                "Name": name,
                "Password": password,
                "Email": email,
                "balance": 0,
                "transactions": [],
            }

            # Bank.userDetails.append(user)
            users_collection.insert_one(user)

            print("\nYou Create Account successfully\n")

        else:
            print("\nAccount creation failed due to Invalid Inputs\n")
            return

    # login function
    def login(self):

        # user input for login
        name = input("Enter your name: ")
        password = input("Enter your Password: ")

        user = users_collection.find_one({"Name": name, "Password": password})

        # user checking
        if user:
            print("\nLogin Successful!\n")
            account = Account(user)
            userMenuFunction(account)
            return
        print("\nInvalid username or password. Please try again.\n")

    def delete(self):
        usersdeleteInput = input("Enter the username that you need to delete: ")
        user = users_collection.find_one({"Name": usersdeleteInput})

        if user:

            users_collection.delete_one(user)
        else:
            print("\nUser not found!")
            return


# class Account and linked with Bank class
class Account(Bank):

    # variables
    def __init__(self, userDetails):
        super().__init__()
        self.userDetails = userDetails

    # deposit function
    def deposit(self, userDeposit):

        self.userDetails["balance"] += userDeposit
        self.userDetails["transactions"].append(f"Deposited {userDeposit}")

        print(f"A deposit of {userDeposit} rupees has been successfully credited to your account.")
        users_collection.update_one(
            {"Name": self.userDetails["Name"]}, {"$set": self.userDetails}
        )

    # Withdraw function
    def withdraw(self, amount):

        if amount <= self.userDetails["balance"]:

            self.userDetails["balance"] -= amount
            self.userDetails["transactions"].append(f"withdraw {amount}")

            print(f"\nWithdrawal successful New balance: {self.userDetails['balance']}")
            users_collection.update_one(
                {"Name": self.userDetails["Name"]}, {"$set": self.userDetails}
            )

        else:
            print("\nInsufficient balance")

    # transfer method
    def transfer(self, receiver):

        receiverDetails = users_collection.find_one({"Name": receiver})
        if receiverDetails["Name"] == receiver:
            try:
                userTransferAmount = int(
                    input("\nEnter the Amount you need to transfer")
                )
            except ValueError as v:
                print(f"Error Message: {v}")

            if userTransferAmount > self.userDetails["balance"]:
                print("\nInsufficient balance to transfer!")
                return
            elif userTransferAmount <= 0:
                print("Please enter a positive amount.")
                return
            elif self.userDetails["Name"] == receiver:
                print("\nYou cannot transfer money to yourself.")
                return

            else:
                self.userDetails["balance"] -= userTransferAmount
                self.userDetails["transactions"].append(
                    f"Transferred {userTransferAmount} to {receiver}"
                )
                users_collection.update_one(
                    {"Name": self.userDetails["Name"]}, {"$set": self.userDetails}
                )
                receiverDetails["balance"] += userTransferAmount
                receiverDetails["transactions"].append(
                    f"Received {userTransferAmount} from {self.userDetails['Name']}"
                )
                print(f"\nSuccessfully transferred {userTransferAmount} to {receiver}")
                users_collection.update_one(
                    {"Name": receiverDetails["Name"]}, {"$set": receiverDetails}
                )
                return

        else:
            print("\nReceiver not found!")
            return

    # Transaction History function
    def Transaction_History(self):

        if not self.userDetails["transactions"]:
            print("\nNo transactions yet.")

        print(f"\nTransaction Details:\n")

        for Transaction in self.userDetails["transactions"]:
            print(f"   {Transaction}")


# user menu function
def userMenuFunction(account):

    # user menu
    while True:

        try:
            UserInput = int(
                input(
                    f"\nWelcome {account.userDetails['Name']} to DCKAP Bank:\n1. Check Balance\n2. Deposit Money\n3. Withdraw Money\n4. Transfer Money\n5. View Transaction History\n6. Logout\nEnter the value: "
                )
            )
        except ValueError as v:
            print(f"Error Message: {v}")

        # check balance
        if UserInput == 1:
            print(f"\nCurrent Balance: {account.userDetails['balance']}")

        # Deposit
        elif UserInput == 2:
            try:
                userDeposit = int(input("\nEnter the Amount to Deposit: "))
            except ValueError as v:
                print(f"\nError Message: {v}")
            account.deposit(userDeposit)

        # withdraw
        elif UserInput == 3:
            try:
                amount = int(input("\nEnter the Amount to Withdraw: "))
            except ValueError as v:
                print(f"Error Message: {v}")

            account.withdraw(amount)

        # transfer
        elif UserInput == 4:
            try:
                receiver = input("\nEnter receiver Name: ")
            except ValueError as v:
                print(f"Error Message: {v}")

            account.transfer(receiver)

        # Transaction History
        elif UserInput == 5:
            account.Transaction_History()

        # Log out
        elif UserInput == 6:
            print("\nLog Out")
            break

        else:
            print("\nEnter the correct values from Main Menu")


dckap_bank = Bank()

# for login and create user
while 1:

    # input for chose
    try:
        userMenu = int(
            input(
                "===== Welcome to DCKAP Bank =====\n1. Create Account\n2. Login\n3. Delete\n4. Exit\nEnter the value: "
            )
        )

    except ValueError as v:
        print(f"Error Message: {v}")

    # create account
    if userMenu == 1:
        dckap_bank.create_account()
        

    # login
    elif userMenu == 2:
        dckap_bank.login()

    # Delete User
    elif userMenu == 3:
        dckap_bank.delete()

    # exting
    elif userMenu == 4:
        print("\nExitinng")
        break

    else:
        print("\nEnter the correct values from User Menu")
