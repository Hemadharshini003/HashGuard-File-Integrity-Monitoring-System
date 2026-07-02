import os
import hashlib
import json
import time


class Auth:
    def __init__(self):
        self.users_file = "users.json"

    def login(self):
        if not os.path.exists(self.users_file):
            print("Users file missing!")
            return False

        with open(self.users_file, "r") as f:
            users = json.load(f)

        username = input("Username: ")
        password = input("Password: ")

        if username in users and users[username] == password:
            print("Authentication Successful")
            return True
        else:
            print("Access Denied")
            return False


class HashGuard:
    def __init__(self, folder_path):
        self.folder_path = folder_path
        self.hash_file = "hash_store.json"
        self.status = "INACTIVE"

    def generate_hash(self, filepath):
        sha256 = hashlib.sha256()

        try:
            with open(filepath, "rb") as f:
                while chunk := f.read(4096):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except:
            return None

    def scan_folder(self):
        hashes = {}

        for file in os.listdir(self.folder_path):
            full_path = os.path.join(self.folder_path, file)

            if os.path.isfile(full_path):
                file_hash = self.generate_hash(full_path)
                if file_hash:
                    hashes[file] = file_hash

        return hashes

    def save_hashes(self, hashes):
        with open(self.hash_file, "w") as f:
            json.dump(hashes, f, indent=4)

    def log_alert(self, message):
        with open("logs.txt", "a") as f:
            f.write(message + "\n")

    def show_status(self):
        print("\n========== STATUS ==========")
        print("Monitoring Status:", self.status)
        print("Folder:", self.folder_path)
        print("============================")

    def monitor(self):
        print("\nInitializing HashGuard...")

        old_hashes = self.scan_folder()
        self.save_hashes(old_hashes)

        self.status = "ACTIVE"
        self.show_status()

        print("\nMonitoring Started...")
        print("-" * 50)

        while True:
            time.sleep(5)
            new_hashes = self.scan_folder()

            for file in old_hashes:
                if file not in new_hashes:
                    alert = f"[ALERT] File Deleted: {file}"
                    print(alert)
                    self.log_alert(alert)

                elif old_hashes[file] != new_hashes[file]:
                    alert = f"[ALERT] File Modified: {file}"
                    print(alert)
                    self.log_alert(alert)

            for file in new_hashes:
                if file not in old_hashes:
                    alert = f"[ALERT] New File Added: {file}"
                    print(alert)
                    self.log_alert(alert)

            old_hashes = new_hashes
            self.save_hashes(old_hashes)


def main():
    print("""
==========================
       HASHGUARD
File Integrity Monitoring
==========================
    """)

    auth = Auth()

    if auth.login():
        folder = input("Enter folder path to monitor: ")

        if os.path.exists(folder):
            hg = HashGuard(folder)
            hg.monitor()
        else:
            print("Invalid Folder Path")


if __name__ == "__main__":
    main()