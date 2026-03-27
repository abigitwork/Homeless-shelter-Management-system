import sys
import os
from PyQt6.QtWidgets import QApplication
from core.logs import Logs
from core.donations import Donations
from core.inventory import Inventory
from core.distribution import Distribution
from core.shelters import Shelters
from core.volunteers import Volunteers
from core.needs import Needs
from core.auth import Auth
from ui_main import MainWindow
from ui.login_ui import LoginUI



def main():
    if not os.path.exists("data"):
        os.makedirs("data")

    logger = Logs("data/logs.txt")
    

    inventory = Inventory("data/inventory.json", logger)

    donations = Donations(
        "data/donations.json",
        logger,
        inventory=inventory
    )

    distribution = Distribution(inventory, "data/distribution.json", logger)
    shelters = Shelters("data/shelters.json", logger)
    volunteers = Volunteers("data/volunteers.json", logger)
    needs = Needs(inventory, "data/needs.json")
    auth = Auth("data/users.json", logger)

    core_managers = {
        "auth": auth,
        "logs": logger,
        "donations": donations,
        "inventory": inventory,
        "distribution": distribution,
        "shelters": shelters,
        "volunteers": volunteers,
        "needs": needs
    }

    app = QApplication(sys.argv)
    
    login_dialog = LoginUI(auth)
    if login_dialog.exec() == LoginUI.DialogCode.Accepted:
        window = MainWindow(core_managers)
        window.show()
        sys.exit(app.exec())
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
