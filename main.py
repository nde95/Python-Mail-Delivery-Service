# 012227902
# Nigel Dennison

import csv
import datetime
import Truck
from HashTable import HashTable
from Package import Package


# Read CSV for packages
with open("package.csv") as csvfile:
    csv_packages = csv.reader(csvfile)
    csv_packages = list(csv_packages)
    # print(csv_packages)


# Read CSV for addresses
with open("address.csv") as csvfile1:
    csv_address = csv.reader(csvfile1)
    csv_address = list(csv_address)
    # print(csv_address)

# Read CSV for distances
with open("distance.csv") as csvfile2:
    csv_distances = csv.reader(csvfile2)
    csv_distances = list(csv_distances)
    # print(csv_distances)

# Create hash table and fill with package info
package_hash_table = HashTable();

# Store packages in hash table
def load_package_data(hash_table):
    with open("package.csv") as package_csv:
        package_data = csv.reader(package_csv)
        for package in package_data:
            package_ID = int(package[0])
            delivery_address = package[1]
            delivery_city = package[2]
            delivery_state = package[3]
            delivery_zip = package[4]
            delivery_deadline = package[5]
            package_weight = package[6]
            package_notes = package[7]
            delivery_status = "At hub"

            package = Package(package_ID, delivery_address, delivery_city, delivery_state, delivery_zip, delivery_deadline, package_weight, delivery_status, package_notes)

            package_hash_table.table_insert(package_ID, package)

load_package_data(package_hash_table)

# Dictionary to keep address:house id pair for quick lookup to get distances
address_dict = {}
for house in csv_address:
    address_dict[house[2]] = int(house[0])

# Find distance between two addresses using address dict
def calculate_distance(house1, house2):
    a = address_dict.get(house1)
    b = address_dict.get(house2)

    distance = csv_distances[a][b] or csv_distances[b][a]

    return float(distance)

hub_address = "4001 South 700 East"

# Create trucks and load with packages according to specified constraints
truck1 = Truck.Truck(1, 16, 18, [], [], datetime.timedelta(hours=8), hub_address, hub_address, 0.0)
truck2 = Truck.Truck(2, 16, 18, [], [], datetime.timedelta(hours=9, minutes=10), hub_address, hub_address, 0.0)
truck3 = Truck.Truck(3, 16, 18, [], [], datetime.timedelta(hours=10, minutes=30), hub_address, hub_address, 0.0)

# Create groups based on constraints
delayed_packages = [6, 25, 28, 32]
truck2_only = [3, 18, 36, 38]
together_only = [13, 14, 15, 16, 19, 20]
wrong_address = [9]
constrained = [] + delayed_packages + truck2_only + wrong_address

# Mark packages based on constraint for loading
for package in constrained:
    pkg = package_hash_table.table_lookup(package)
    if package in delayed_packages:
        pkg.set_delivery_status("Delayed")
    if package in truck2_only:
        pkg.set_delivery_status("Reserved")
    if package in wrong_address:
        pkg.set_delivery_status("Wrong Address")

# Helper function to mitigate redundant code in loading packages
def load_into_truck(truck, package_id):
    if package_id in truck.current_load:
        return
    if len(truck.current_load) >= truck.max_capacity:
        return

    pkg = package_hash_table.table_lookup(package_id)
    if pkg is None:
        return

    truck.current_load.append(package_id)
    pkg.set_delivery_status("En Route")

# Load packages according to constraints per truck
def load_packages(truck):
    # Load truck 1 with anything that needs to be delivered on time and is not delayed
    if truck.id == 1:
        for bucket in package_hash_table.package_list:
            package_id = bucket[0]
            package = bucket[1]

            # Make sure packages required to be together stay together
            if package_id in together_only:
                for each in together_only:
                    if each not in truck.current_load:
                        load_into_truck(truck, each)

            # Load any package with a deadline that isnt marked for anything else
            if package.delivery_deadline != "EOD" and package.delivery_status == "At hub":
                if package_id not in truck.current_load:
                    load_into_truck(truck, package_id)

    # Make sure packages that are required to be on this truck make it to this truck
    if truck.id == 2:
        for package in truck2_only:
            load_into_truck(truck, package)
        # Load 9:05 delays and have it leave after 9:05 to still meet deadline
        for package in delayed_packages:
            load_into_truck(truck, package)

        # Fill capacity with remaining packages
        for bucket in package_hash_table.package_list:
            package_id = bucket[0]
            package = bucket[1]

            if package.delivery_status == "At hub":
                load_into_truck(truck, package_id)

    # Load truck 3 with late package since it'll stay at the hub until a driver is back
    if truck.id == 3:
        for package in wrong_address:
            load_into_truck(truck, package)

            # Fix address on package since this truck will not be leaving before correction
            fix_package = package_hash_table.table_lookup(package)
            fix_package.delivery_address = "410 S State St"
            fix_package.delivery_city = "Salt Lake City"
            fix_package.delivery_state = "UT"
            fix_package.delivery_zip = "84111"



        # Load the rest of the packages onto this truck, all deadlines should be taken by now
        for bucket in package_hash_table.package_list:
            package_id = bucket[0]
            package = bucket[1]

            if package.delivery_status == "At hub":
                load_into_truck(truck, package_id)


# Load them onto the truck for sorting and keep IDs in a separate list to track status of deliveries
load_packages(truck1)
truck1.assigned_packages = truck1.current_load

load_packages(truck2)
truck2.assigned_packages = truck2.current_load

load_packages(truck3)
truck3.assigned_packages = truck3.current_load

# Loop through assigned packages in truck to determine the nearest delivery address
def deliver_packages(truck):
    while len(truck.current_load) > 0:

        shortest_distance = float("inf")
        closest_address = None
        closest_address_id = None

        # Compare each address with the current address to determine the shortest path
        for delivery in truck.current_load:
            package = package_hash_table.table_lookup(delivery)
            distance = calculate_distance(truck.current_address, package.delivery_address)
            package.departure_time = truck.depart_time

            if distance < shortest_distance:
                shortest_distance = distance
                closest_address = package.delivery_address
                closest_address_id = package.package_ID

        package = package_hash_table.table_lookup(closest_address_id)

        # Update truck's mileage and current address
        truck.mileage += shortest_distance
        truck.current_address = closest_address
        truck.current_time += datetime.timedelta(hours=shortest_distance / truck.speed)

        # Set package to delivered and remove it from active deliveries
        package.delivery_time = truck.current_time
        truck.current_load.remove(closest_address_id)


    # Truck is empty, return to hub
    trip_home = calculate_distance(truck.current_address, truck.hub_address)
    truck.mileage += trip_home
    truck.current_time += datetime.timedelta(hours=trip_home / truck.speed)
    truck.current_address = truck.hub_address


# Deliver packages with first two drivers
deliver_packages(truck1)
deliver_packages(truck2)

# Truck 3 will depart at 10:20 when the wrong address package is fixed
deliver_packages(truck3)


print(package_hash_table.package_list[12][1])

# UI for delivery status and total mileage for trucks
class Main:
    print("=======================================================================")
    print("Western Governers University Parcel Service Daily Report")
    print("=======================================================================")
    print(" ")
    print("Truck 1 has driven ", truck1.mileage, " miles today.")
    print("Truck 2 has driven ", truck2.mileage, " miles today.")
    print("Truck 3 has driven ", truck3.mileage, " miles today.")
    print("For a total of ", truck1.mileage + truck2.mileage + truck3.mileage, " miles for the day \n \n")

    print("You may view a report from the day by entering the number next to the option. \n")
    time_selection = input("Would you like to see the\n1. Early morning report (9:00 AM) \n2. Late morning report (10:00 AM) \n3. Afternoon report (1:00 PM)\n \n ")

    if time_selection == "1":
        query_time = datetime.timedelta(hours=9)

        print("Here's our delivery progress at 9 AM: \n")

        for package_id in range(1, 41):
            package = package_hash_table.table_lookup(package_id)

            # We don't know this package's real address yet.
            if package_id == 9:
                package.delivery_address = "300 State St"
                package.delivery_city = "Salt Lake City"
                package.delivery_state = "UT"
                package.delivery_zip = "84103"

            status = package.get_status_report(query_time)
            print(package, ", Delivery status: ", status)

    elif time_selection == "2":
        query_time = datetime.timedelta(hours=10)

        print("Here's our delivery progress at 10 AM: \n")

        for package_id in range(1, 41):
            package = package_hash_table.table_lookup(package_id)

            # At the time of printing this report, we still don't know the real address
            if package_id == 9:
                package.delivery_address = "300 State St"
                package.delivery_city = "Salt Lake City"
                package.delivery_state = "UT"
                package.delivery_zip = "84103"

            status = package.get_status_report(datetime.timedelta(hours=10))
            print(package, ", Delivery status: ", status)

    elif time_selection == "3":
        query_time = datetime.timedelta(hours=13)

        print("Here's our delivery progress at 1 PM: \n")

        # Package is updated with the proper address now
        for package_id in range(1, 41):
            package = package_hash_table.table_lookup(package_id)
            status = package.get_status_report(datetime.timedelta(hours=13))
            print(package, ", Delivery status: ", status)
    else:
        print("Invalid input. Closing program")
        exit()


