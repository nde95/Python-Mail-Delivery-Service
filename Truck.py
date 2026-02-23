class Truck:
    def __init__(self, id, max_capacity, speed, assigned_packages, current_load, depart_time, hub_address, current_address, mileage):
        self.id = id
        self.max_capacity = max_capacity
        self.speed = speed
        self.assigned_packages = assigned_packages
        self.current_load = current_load
        self.depart_time = depart_time
        self.hub_address = hub_address
        self.current_address = current_address
        self.mileage = mileage
        self.current_time = depart_time

    def is_truck_full(self, packages):
        if len(packages) < self.max_capacity:
            return False
        return True

    def __str__(self):
        return "Truck number: %s, Packages loaded: %s, Mileage: %s" % (self.id, self.current_load, self.mileage)