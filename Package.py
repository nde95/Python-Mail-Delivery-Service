class Package:
    def __init__(self, package_ID, delivery_address, delivery_city, delivery_state, delivery_zip, delivery_deadline, package_weight, delivery_status, package_notes):
        self.package_ID = package_ID
        self.delivery_address = delivery_address
        self.delivery_city = delivery_city
        self.delivery_state = delivery_state
        self.delivery_zip = delivery_zip
        self.delivery_deadline = delivery_deadline
        self.package_weight = package_weight
        self.delivery_status = delivery_status
        self.status_report = "At Hub"
        self.package_notes = package_notes
        self.departure_time = None
        self.delivery_time = None

    # Overloaded print method for package info
    def __str__(self):
        return "Package ID: %s, Address: %s, %s %s %s, Deadline: %s, Weight: %s" % (self.package_ID, self.delivery_address, self.delivery_city, self.delivery_state, self.delivery_zip, self.delivery_deadline, self.package_weight)

    # Old function used for helping with sorting and loading for the trucks to keep constrained packages separated from general packages
    def set_delivery_status(self, status):
        self.delivery_status = status

    # Function to maintain a rolling status depending on the time given to the user program
    def get_status_report(self, query_time):
        if query_time < self.departure_time:
            return "At hub."
        elif self.delivery_time is None or query_time < self.delivery_time:
            return "En route"
        else:
            return f"Delivered at {self.delivery_time}"